import yfinance as yf
import pandas as pd
import numpy as np

class TechnicalAnalyst:
    """
    Analista Técnico cuantitativo que genera reportes basados en 
    indicadores de estándar profesional.
    """

    def analyze_ticker(self, symbol: str, interval: str = "1d", period: str = "1y") -> str:
        try:
            symbol = symbol.upper()
            tk = yf.Ticker(symbol)
            df = tk.history(period=period, interval=interval)
            
            if df.empty or len(df) < 200:
                return f"[ERROR] Datos insuficientes para {symbol}. Se necesitan al menos 200 sesiones."

            # Fix MultiIndex (compatibilidad con yfinance reciente)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            # --- 1. INDICADORES DE TENDENCIA ---
            df['SMA_20'] = df['Close'].rolling(window=20).mean()
            df['SMA_50'] = df['Close'].rolling(window=50).mean()
            df['SMA_200'] = df['Close'].rolling(window=200).mean()
            
            last_price = df['Close'].iloc[-1]
            sma_20 = df['SMA_20'].iloc[-1]
            sma_50 = df['SMA_50'].iloc[-1]
            sma_200 = df['SMA_200'].iloc[-1]

            # --- 2. MOMENTUM (RSI) ---
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            rsi = df['RSI'].iloc[-1]

            # --- 3. VOLATILIDAD (Bandas de Bollinger) ---
            df['BB_mid'] = df['Close'].rolling(window=20).mean()
            df['BB_std'] = df['Close'].rolling(window=20).std()
            df['BB_up'] = df['BB_mid'] + (2 * df['BB_std'])
            df['BB_low'] = df['BB_mid'] - (2 * df['BB_std'])
            
            bb_up = df['BB_up'].iloc[-1]
            bb_low = df['BB_low'].iloc[-1]

            # --- 4. SOPORTES Y RESISTENCIAS (Pivots) ---
            high = df['High'].iloc[-2] # Usamos el día anterior completado
            low = df['Low'].iloc[-2]
            close = df['Close'].iloc[-2]
            
            pivot = (high + low + close) / 3
            res1 = (2 * pivot) - low
            sup1 = (2 * pivot) - high

            # --- VERDICTO LÓGICO ---
            score = 0
            if last_price > sma_200: score += 2 # Tendencia alcista largo plazo
            if last_price > sma_50: score += 1
            if rsi < 30: score += 2             # Sobrevendido (Oportunidad)
            if rsi > 70: score -= 2             # Sobrecomprado (Riesgo)
            if last_price < bb_low: score += 1  # Rebote probable

            veredicto = "NEUTRAL"
            if score >= 3: veredicto = "ALCISTA (BULLISH)"
            if score >= 5: veredicto = "FUERTE COMPRA (STRONG BUY)"
            if score <= -3: veredicto = "BAJISTA (BEARISH)"
            if score <= -5: veredicto = "FUERTE VENTA (STRONG SELL)"

            # --- REPORTE FINAL ---
            reporte = (
                f"REPORTE TÉCNICO PROFESIONAL: {symbol}\n"
                f"-------------------------------------------\n"
                f"Precio Actual: {last_price:.2f}\n"
                f"Veredicto Técnico: {veredicto}\n\n"
                f"TENDENCIA:\n"
                f"- Media 20 (Corto): {sma_20:.2f} ({'ARRIBA' if last_price > sma_20 else 'ABAJO'})\n"
                f"- Media 200 (Institucional): {sma_200:.2f} ({'SOPORTE' if last_price > sma_200 else 'RESISTENCIA'})\n\n"
                f"MOMENTUM:\n"
                f"- RSI (14 sesiones): {rsi:.2f} ({'Sobrecompra' if rsi > 70 else 'Sobreventa' if rsi < 30 else 'Neutral'})\n\n"
                f"VOLATILIDAD (Bollinger):\n"
                f"- Banda Superior: {bb_up:.2f}\n"
                f"- Banda Inferior: {bb_low:.2f}\n\n"
                f"NIVELES CLAVE (Pivots):\n"
                f"- Resistencia Inmediata: {res1:.2f}\n"
                f"- Soporte Inmediato: {sup1:.2f}\n"
                f"-------------------------------------------\n"
            )
            return reporte

        except Exception as e:
            return f"[ERROR] Error en análisis técnico de {symbol}: {str(e)}"

def obtener_analisis_tecnico(ticker: str) -> str:
    analyst = TechnicalAnalyst()
    return analyst.analyze_ticker(ticker)