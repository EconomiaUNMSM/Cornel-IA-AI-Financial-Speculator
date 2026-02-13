# Importar Librerías
import requests
from fake_useragent import UserAgent
import pandas as pd
from warnings import filterwarnings
from tools.market_db import save_forecast_to_db

filterwarnings("ignore")

# Función para extraer las proyecciones de Pares de Divisas, Indices y Bonos
def forecast_currency_index_bonds(
    type: str = "currency",
    region: str = "Major"
) -> str:
    """
    Extrae tablas de proyecciones de Monedas, Índices Bursátiles o Bonos
    Gubernamentales a 10 años desde Trading Economics y actualiza la BASE DE DATOS local.

    PARÁMETROS (STRICT):
        type : str
            Tipo de activo a consultar.
            VALORES PERMITIDOS (case-sensitive):
                - "currency" -> Pares de Monedas.
                - "stock-market" -> Indices Bursátiles.
                - "government-bond-10y" -> Bonos Gubernamentales a 10 años.

        region : str
            Región geográfica del activo.
            VALORES PERMITIDOS (case-sensitive):
                - "Major" (para "currency" y "stock-market") -> Las Economías Principales
                - "Europe" -> Solo Europa
                - "America" -> Solo America
                - "Asia" -> Solo Asia
                - "Australia" -> Solo Australia
                - "Africa" -> Solo Africa

    RETORNO:
        str: Mensaje de status de la actualización en BD (OK/Error).
    """
    try:
        url = f"https://tradingeconomics.com/forecast/{type}"
        headers = {"User-Agent": UserAgent().chrome}

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        tablas = pd.read_html(response.text)
        # Diccionario flexible {NombreRegion: DataFrame}
        try:
            tablas_pronosticos = {t.columns[1]: t.iloc[:, 1:] for t in tablas}
        except:
            tablas_pronosticos = {}
            for t in tablas:
                if len(t.columns) > 1:
                    tablas_pronosticos[str(t.columns[1])] = t.iloc[:, 1:]

        df_target = None
        
        # Búsqueda flexible de región
        for key in tablas_pronosticos:
            if region.lower() in str(key).lower():
                df_target = tablas_pronosticos[key].copy()
                break
        
        if df_target is None:
            if region == "Major" and "Major" in tablas_pronosticos:
                 df_target = tablas_pronosticos["Major"].copy()
            else:
                return f"Región '{region}' no encontrada en la fuente. Disponibles: {list(tablas_pronosticos.keys())}"

        # Señal de tendencia
        if type == "government-bond-10y":
            try:
                 df_target["Signal"] = (df_target["Yield"] > df_target[df_target.columns[3]]).replace({True: 1, False: -1})
            except: pass
        else:
            try:
                df_target["Signal"] = (df_target["Price"] < df_target[df_target.columns[3]]).replace({True: 1, False: -1})
            except: pass

        # Guardar en BD
        return save_forecast_to_db(df_target, category=type, region=region)

    except Exception as e:
        return f"Error actualizando forecast {type}: {str(e)}"

# Función para Criptomonedas
def forecast_crypto(market: str = "Crypto") -> str:
    """
    Extrae tablas de pronósticos de Criptomonedas desde Trading Economics
    y actualiza la BASE DE DATOS local.

    PARÁMETROS:
        market (str): Nombre de la tabla a consultar.
                      VALORES PERMITIDOS: 
                      - "Crypto" (Criptomonedas frente al USD)
                      - "BTC" (Bitcoin frente a monedas Fiat)
                      - "ETH" (Etherium frente a monedas Fiat)

    RETORNO:
        str: Mensaje de status de la actualización en BD.
    """
    try:
        url = "https://tradingeconomics.com/forecast/crypto"
        headers = {"User-Agent": UserAgent().chrome}
        response = requests.get(url=url, headers=headers)
        
        if response.status_code != 200: return "Error conexión TE"

        tablas = pd.read_html(response.text)
        tablas_pronosticos = {}
        for tabla in tablas:
            if len(tabla.columns) > 1:
                key = str(tabla.columns[1])
                if key.strip():
                    tablas_pronosticos[key] = tabla.iloc[:, 1:]

        if market not in tablas_pronosticos:
            # Intento de mapeo flexible
            found = False
            for k in tablas_pronosticos:
                if market.lower() in k.lower():
                    market = k
                    found = True
                    break
            if not found:
                return f"Mercado '{market}' no encontrado."

        df = tablas_pronosticos[market]
        return save_forecast_to_db(df, category="crypto", region=market)
    
    except Exception as e:
        return f"Error en forecast_crypto: {e}"

# Función para Commodities
def forecast_commodities(market: str = "Energy") -> str:
    """
    Extrae tablas de pronósticos de Commodities desde Trading Economics
    y actualiza la BASE DE DATOS local.

    PARÁMETROS:
        market (str): Sector de commodities a consultar.
                      VALORES PERMITIDOS: 
                      - "Energy" (Energía: Petróleo, Gas)
                      - "Metals" (Metales: Oro, Plata, Cobre)
                      - "Agricultural" (Granos, Café, Azúcar)
                      - "Livestock" (Ganado)
                      - "Industrial" (Metales industriales)
                      - "Index" (Indices de Commodities)

    RETORNO:
        str: Mensaje de status de la actualización en BD.
    """
    try:
        url = "https://tradingeconomics.com/forecast/commodity"
        headers = {"User-Agent": UserAgent().chrome}
        response = requests.get(url=url, headers=headers)
        
        tablas = pd.read_html(response.text)
        tablas_pronosticos = {}
        for tabla in tablas:
            if len(tabla.columns) > 1:
                key = str(tabla.columns[1])
                tablas_pronosticos[key] = tabla.iloc[:, 1:]

        if market not in tablas_pronosticos:
             return f"Mercado '{market}' no encontrado. Disponibles: {list(tablas_pronosticos.keys())}"

        df = tablas_pronosticos[market]
        return save_forecast_to_db(df, category="commodity", region=market)
        
    except Exception as e:
         return f"Error en forecast_commodities: {e}"

# Función para Indicadores Económicos
def forecast_indicators(indicator: str = "gdp-growth-rate", region: str = "europe") -> str:
    """
    Extrae tablas de pronósticos de Indicadores Macroeconómicos
    y actualiza la BASE DE DATOS local.

    PARÁMETROS PERMITIDOS:
        indicator:
            - gdp-growth-rate
            - interest-rate
            - inflation-rate
            - unemployment-rate
            - government-debt-to-gdp
            - balance-of-trade
            - current-account-to-gdp

        region:
            - europe
            - america
            - asia
            - africa
            - australia
            - g20

    RETORNO:
        str: Mensaje de status de la actualización en BD.
    """
    try:
        url = f"https://tradingeconomics.com/forecast/{indicator}?continent={region}"
        headers = {"User-Agent": UserAgent().chrome}
        response = requests.get(url=url, headers=headers, timeout=10)
        
        tablas = pd.read_html(response.text)
        if not tablas: return "No se encontraron datos."

        tabla = tablas[0]
        # Limpieza de columnas 'Unnamed'
        tabla = tabla.loc[:, ~tabla.columns.astype(str).str.contains("Unnamed")]
        
        # Normalizar para que guarde en BD (Asumiendo col 0 es Pais)
        # La tabla suele ser: Country | Last | Q1 | Q2...
        # Renombramos 'Last' a 'Price' para compatibilidad con market_db
        tabla.rename(columns={'Last': 'Price'}, inplace=True)

        return save_forecast_to_db(tabla, category=indicator, region=region)
        
    except Exception as e:
        return f"Error en forecast_indicators: {e}"

if __name__ == "__main__":
    print(forecast_currency_index_bonds())