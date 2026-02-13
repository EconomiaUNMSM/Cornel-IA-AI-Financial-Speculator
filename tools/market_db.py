import sqlite3
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
from datetime import datetime, timedelta
from config import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, "market_intelligence.db")


# Diccionario de traducción de activos (Español -> Inglés DB)
ASSET_TRANSLATIONS = {
    "oro": "Gold",
    "gold": "Gold",
    "plata": "Silver",
    "silver": "Silver",
    "cobre": "Copper",
    "copper": "Copper",
    "petróleo": "Crude Oil",
    "petroleo": "Crude Oil",
    "crude oil": "Crude Oil",
    "gas natural": "Natural Gas",
    "natural gas": "Natural Gas",
    "hrc steel": "HRC Steel",
    "acero": "HRC Steel",
    "iron ore": "Iron Ore",
    "hierro": "Iron Ore",
    "concreto": "Concrete", # Ejemplo
    "litio": "Lithium",
    "lithium": "Lithium",
    "bitcoin": "Bitcoin",
    "btc": "Bitcoin",
    "ether": "Ether",
    "ethereum": "Ether",
    "chile": "Chile",
    "colombia": "Colombia",
    "brasil": "Brazil",
    "brazil": "Brazil",
    "mexico": "Mexico",
    "méxico": "Mexico",
    "peru": "Peru",
    "perú": "Peru",
    "eeuu": "United States",
    "ee.uu.": "United States",
    "usa": "United States",
    "estados unidos": "United States",
    "united states": "United States",
    "españa": "Spain",
    "espana": "Spain",
    "alemania": "Germany",
    "china": "China",
    "reino unido": "United Kingdom",
    "uk": "United Kingdom"
}

def normalize_asset_name(name: str) -> str:
    """Normaliza el nombre del activo de español a inglés."""
    if not name: return name
    return ASSET_TRANSLATIONS.get(name.lower(), name)

def get_db_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_market_db():
    conn = get_db_connection()
    # Tabla Unificada de Forecasts
    conn.execute('''
        CREATE TABLE IF NOT EXISTS market_forecasts (
            asset_name TEXT,
            category TEXT,
            region TEXT,
            current_price REAL,
            q1_forecast REAL,
            q2_forecast REAL,
            q3_forecast REAL,
            q4_forecast REAL,
            sentiment_signal INTEGER, -- 1: Bullish, -1: Bearish
            last_updated TIMESTAMP,
            PRIMARY KEY (asset_name, category)
        )
    ''')
    conn.commit()
    conn.close()

def save_forecast_to_db(df: pd.DataFrame, category: str, region: str):
    """Guarda dataframe de forecast en SQLite de forma segura."""
    init_market_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    
    # Limpieza previa de columnas para evitar errores
    # Buscamos columnas estándar Q1..Q4 y Price
    
    records = 0
    for _, row in df.iterrows():
        try:
            # Asumimos que la primera columna es siempre el Nombre del Activo
            asset_name = str(row.iloc[0])
            
            # Helper para limpiar valores numéricos
            def clean_float(val):
                try:
                    if pd.isna(val): return 0.0
                    clean_val = str(val).replace(',', '').replace('%', '').strip()
                    return float(clean_val)
                except:
                    return 0.0

            # Búsqueda flexible de precio actual (Price, Yield o Last)
            current_price = 0.0
            for col_name in ['Price', 'Yield', 'Last', 'Value', 'Yield %']:
                if col_name in row:
                    current_price = clean_float(row[col_name])
                    break
            
            # Si sigue en 0, intentamos con lo que haya en la segunda columna (iloc[1])
            if current_price == 0.0 and len(row) > 1:
                current_price = clean_float(row.iloc[1])

            # Búsqueda flexible de columnas Q1-Q4
            # Trading Economics usa nombres como "Q1/26", "Q1 2026", etc.
            def find_q_column(df_cols, q_label):
                """Busca columna que contenga Q1, Q2, Q3 o Q4 en el nombre."""
                for col in df_cols:
                    col_str = str(col).upper()
                    if q_label.upper() in col_str:
                        return col
                return None
            
            cols = list(row.index)
            q1_col = find_q_column(cols, 'Q1')
            q2_col = find_q_column(cols, 'Q2')
            q3_col = find_q_column(cols, 'Q3')
            q4_col = find_q_column(cols, 'Q4')
            
            q1 = clean_float(row[q1_col]) if q1_col else 0.0
            q2 = clean_float(row[q2_col]) if q2_col else 0.0
            q3 = clean_float(row[q3_col]) if q3_col else 0.0
            q4 = clean_float(row[q4_col]) if q4_col else 0.0
            
            # Fallback: si todos son 0, intentar con las últimas 4 columnas numéricas
            if q1 == 0.0 and q2 == 0.0 and q3 == 0.0 and q4 == 0.0:
                numeric_cols = [c for c in cols if c not in ['Signal'] and clean_float(row.get(c, 'x')) != 0.0]
                if len(numeric_cols) >= 5:  # name, price, + al menos 3 quarters
                    q1 = clean_float(row[numeric_cols[-4]]) if len(numeric_cols) >= 4 else 0.0
                    q2 = clean_float(row[numeric_cols[-3]]) if len(numeric_cols) >= 3 else 0.0
                    q3 = clean_float(row[numeric_cols[-2]]) if len(numeric_cols) >= 2 else 0.0
                    q4 = clean_float(row[numeric_cols[-1]]) if len(numeric_cols) >= 1 else 0.0
            # CÁLCULO DINÁMICO DE SENTIMIENTO
            # Si no viene signal explicito, lo calculamos basado en el forecast vs precio actual
            signal = 0
            
            # Recolectar variables válidas
            vals = [v for v in [q1, q2, q3, q4] if v != 0]
            
            if current_price > 0 and len(vals) > 0:
                last_forecast = vals[-1] # Usamos el último dato disponible para la tendencia a largo plazo
                
                # Calcular variación porcentual
                variation = (last_forecast - current_price) / current_price
                
                # Umbrales: > +2% es Bullish (1), < -2% es Bearish (-1), resto Neutral (0)
                if variation > 0.02:
                    signal = 1
                elif variation < -0.02:
                    signal = -1
                else:
                    signal = 0
            
            # Si venía una señal explícita en el DF, tiene prioridad (opcional, aquí preferimos el cálculo)
            # signal_raw = row.get('Signal', 0) ... (comentado para priorizar cálculo real)
            
            cursor.execute('''
                INSERT OR REPLACE INTO market_forecasts 
                (asset_name, category, region, current_price, q1_forecast, q2_forecast, q3_forecast, q4_forecast, sentiment_signal, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (asset_name, category, region, current_price, q1, q2, q3, q4, signal, timestamp))
            records += 1
            
        except Exception as e:
            print(f"Error procesando fila {asset_name}: {e}")
            continue
            
    conn.commit()
    conn.close()
    return f"STATUS: OK. {records} registros actualizados en BD para {category}/{region}."

def check_data_status(category: str, region: str) -> str:
    """Consulta el estado de los datos en BD para decidir si actualizar."""
    init_market_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT count(*), max(last_updated) 
        FROM market_forecasts 
        WHERE category = ? AND region = ?
    ''', (category, region))
    
    count, last_date_str = cursor.fetchone()
    conn.close()
    
    if count == 0:
        return "EMPTY"
    
    if last_date_str:
        try:
            last_date = datetime.fromisoformat(last_date_str)
            if datetime.now() - last_date > timedelta(minutes=45): # Más estricto: 45 min
                return "OUTDATED"
        except ValueError:
            return "OUTDATED" # Si no se puede leer la fecha, asumir viejo
    else:
        return "OUTDATED" # Si es Null, asumir viejo
            
    return "FRESH"

def query_market_db(sql_query: str) -> str:
    """Ejecuta consultas SQL seguras (Solo Lectura) sobre datos de mercado."""
    # Filtro de Seguridad Estricto
    forbidden = ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'TRUNCATE', 'CREATE', 'REPLACE', 'GRANT', 'REVOKE']
    if any(cmd in sql_query.upper() for cmd in forbidden):
        return "ERROR DE SEGURIDAD: Solo se permiten consultas SELECT."
    
    # 🔴 INTERCEPTOR DE TRADUCCIÓN BÁSICO 🔴
    # Si la query busca por asset_name='Oro', lo cambiamos a 'Gold'
    import re
    
    def replacer(match):
        val = match.group(2) # el valor dentro de las comillas
        translated = ASSET_TRANSLATIONS.get(val.lower())
        if translated:
            return f"{match.group(1)}'{translated}'"
        return match.group(0)

    # Regex busca: (asset_name\s*=\s*)['"](.*?)['"]
    sql_query = re.sub(r"(asset_name\s*=\s*)['\"](.*?)['\"]", replacer, sql_query, flags=re.IGNORECASE)
    # También intentar capturar LIKE
    sql_query = re.sub(r"(asset_name\s+LIKE\s+)['\"](.*?)['\"]", replacer, sql_query, flags=re.IGNORECASE)

    try:
        init_market_db()
        conn = get_db_connection()
        df = pd.read_sql_query(sql_query, conn)
        conn.close()
        
        if df.empty:
            return "No se encontraron resultados."

        # 🟢 INYECCIÓN DE CONTEXTO TEMPORAL 🟢
        # Renombrar columnas qX_forecast para incluir el año estimado
        try:
            # Obtener fecha de referencia
            ref_date = datetime.now()
            if 'last_updated' in df.columns and not df.empty:
                val = df['last_updated'].iloc[0]
                if pd.notna(val) and str(val).strip():
                    try:
                        ref_date = datetime.fromisoformat(str(val))
                    except ValueError:
                        pass # Usar now() si falla el parseo
            
            # Lógica: El año del forecast depende de la fecha de referencia (ref_date)
            # Si el dato es de 2023-10: Q4 -> 2023, Q1 -> 2024.
            # Si el dato es de 2026-02: Q1 -> 2026 (si valid=True), si Q1 terminó -> 2027?
            # Asumimos que los forecasts en la BD son "forward checking" desde last_updated.
            
            ref_year = ref_date.year
            ref_month = ref_date.month
            
            # Mes final de cada trimestre
            q_ends = {1: 3, 2: 6, 3: 9, 4: 12}
            
            new_columns = {}
            for col in df.columns:
                if col in ['q1_forecast', 'q2_forecast', 'q3_forecast', 'q4_forecast']:
                    q_num = int(col[1]) # 'q1' -> 1
                    # Si el mes de referencia > fin del Q, ese Q pertenece al AÑO SIGUIENTE de la referencia
                    year = ref_year + 1 if ref_month > q_ends[q_num] else ref_year
                    new_columns[col] = f"{col.upper()} ({year})"
            
            if new_columns:
                df = df.rename(columns=new_columns)

        except Exception as e:
            print(f"Warning: Falló inyección de años: {e}")
            pass

        return df.to_string(index=False)
    except Exception as e:
        return f"Error SQL: {str(e)}"

def generate_forecast_chart(category: str, region: str, specific_asset: str = None):
    """Genera un gráfico Plotly interactivo de variación % para una categoría y región, filtrando opcionalmente."""
    try:
        conn = get_db_connection()
        base_query = f"SELECT asset_name, current_price, q1_forecast, q2_forecast, q3_forecast, q4_forecast FROM market_forecasts WHERE category='{category}' AND region='{region}'"
        
        # Filtro opcional por activo específico
        if specific_asset:
            # Normalizar nombre (ej: 'Plata' -> 'Silver')
            norm_name = normalize_asset_name(specific_asset)
            base_query += f" AND asset_name = '{norm_name}'"
            
        df = pd.read_sql_query(base_query, conn)
        conn.close()

        if df.empty:
            return None

        # Filtrar filas sin datos de forecast (todos Q en 0)
        df = df[(df['q1_forecast'] != 0) | (df['q2_forecast'] != 0)]
        if df.empty:
            return None

        fig = go.Figure()

        # Paleta de colores vibrantes
        colors = px.colors.qualitative.Vivid
        
        # Detectar si es un indicador de tasa/porcentaje
        is_rate_indicator = category in [
            "gdp-growth-rate", "interest-rate", "inflation-rate", 
            "unemployment-rate", "government-bond-10y"
        ]

        for i, (_, row) in enumerate(df.iterrows()):
            base = row['current_price']
            # Para indicadores, permitimos base 0 (ej: inflación 0%)
            if base == 0 and not is_rate_indicator:
                continue
            
            quarters = ['Q1', 'Q2', 'Q3', 'Q4']
            forecasts = [row['q1_forecast'], row['q2_forecast'], row['q3_forecast'], row['q4_forecast']]
            
            if is_rate_indicator:
                # GRAFICAR VALOR ABSOLUTO
                # Si es tasa, usamos el valor directo
                values = [base] + forecasts
                
                # Texto etiqueta: valor directo con %
                text_labels = [f"{v:.2f}%" if v is not None else "" for v in values]
                y_title = "Tasa / Valor Proyectado (%)"
                hover_template = f"<b>{row['asset_name']}</b><br>Valor: %{{y:.2f}}%<extra></extra>"
            else:
                # GRAFICAR VARIACIÓN %
                # Calcular variación porcentual respecto al precio actual
                pct_changes = [((f - base) / base) * 100 if f != 0 else None for f in forecasts]
                values = [0.0] + pct_changes
                
                text_labels = [f"{v:+.1f}%" if v is not None and v != 0 else "" for v in values]
                y_title = "Variación vs Precio Actual (%)"
                hover_template = f"<b>{row['asset_name']}</b><br>Precio base: ${base:,.2f}<br>Variación: %{{y:+.2f}}%<extra></extra>"

            # Insertar punto de partida
            x = ['Actual'] + quarters
            
            # Filtrar None (trimestres sin datos)
            # forecasts puede tener 0 o None, en values se manejó. 
            # Si forecasts tiene 0 en DB, asumimos 0.
            
            x_clean = x
            y_clean = values

            color = colors[i % len(colors)]
            
            fig.add_trace(go.Scatter(
                x=x_clean, y=y_clean,
                mode='lines+markers+text',
                name=f"{row['asset_name']}",
                line=dict(width=3, color=color),
                marker=dict(size=9, symbol='diamond'),
                text=text_labels,
                textposition="top center",
                textfont=dict(size=10),
                hovertemplate=hover_template
            ))

        # Línea de referencia
        if not is_rate_indicator:
            fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.3)", 
                          annotation_text="Precio Actual", annotation_position="bottom right")

        fig.update_layout(
            title=dict(
                text=f"📊 Proyecciones: {category.replace('-', ' ').title()} ({region})",
                font=dict(size=16)
            ),
            yaxis_title=y_title,
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=60, b=20),
            hovermode="x unified",
            xaxis=dict(gridcolor='rgba(255,255,255,0.08)'),
            yaxis=dict(
                gridcolor='rgba(255,255,255,0.08)',
                zeroline=True,
                zerolinecolor='rgba(255,255,255,0.3)',
                ticksuffix="%" if is_rate_indicator else "%" # Ambos usan % en escala visual, pero significado distinto
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.3,
                xanchor="center",
                x=0.5,
                font=dict(size=10)
            ),
            height=500
        )
        return fig
    except Exception as e:
        print(f"Error generando gráfico: {e}")
        return None
    except:
        return None
