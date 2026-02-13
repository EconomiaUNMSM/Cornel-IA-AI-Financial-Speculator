import math
import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime
from scipy.stats import norm
from typing import List, Optional, Dict, Any, Tuple

class MarketExpectationAnalyzer:
    """
    Analizador avanzado de expectativas de mercado basado en opciones financieras.
    Calcula rangos esperados (1SD y 2SD), probabilidad ITM (Delta) y volatilidad.
    Optimizado para ser utilizado como herramienta en un Chatbot IA.
    """

    def __init__(self, risk_free_rate: Optional[float] = None):
        self._rf = risk_free_rate
        self._ticker_cache: Dict[str, yf.Ticker] = {}

    def _get_ticker(self, symbol: str) -> yf.Ticker:
        symbol = symbol.upper()
        if symbol not in self._ticker_cache:
            self._ticker_cache[symbol] = yf.Ticker(symbol)
        return self._ticker_cache[symbol]

    def _get_rf_rate(self) -> float:
        """Obtiene la tasa libre de riesgo (3-month T-bill) o usa 0.04 (4%) por defecto."""
        if self._rf is not None:
            return self._rf
        try:
            irx = yf.Ticker("^IRX").fast_info['last_price']
            self._rf = float(irx) / 100.0 if irx else 0.04
        except:
            self._rf = 0.04
        return self._rf

    def analyze_ticker(self, symbol: str, target_days: int = 30) -> str:
        """
        Realiza un análisis completo de lo que el mercado de opciones está descontando para un activo.
        """
        try:
            symbol = symbol.upper()
            tk = self._get_ticker(symbol)
            
            # Obtener precio spot de forma rápida
            spot = tk.fast_info['last_price']
            if not spot:
                return f"[ERROR] No se pudo obtener el precio actual de {symbol}."

            # Buscar la expiración más cercana al objetivo
            exps = tk.options
            if not exps:
                return f"[INFO] {symbol} no tiene mercado de opciones disponible."
            
            # Mapear días a expiraciones
            best_exp = None
            min_diff = 999
            actual_days = 0
            
            now = datetime.now()
            for exp in exps:
                exp_date = datetime.strptime(exp, "%Y-%m-%d")
                d_diff = (exp_date - now).days
                if abs(d_diff - target_days) < min_diff:
                    min_diff = abs(d_diff - target_days)
                    best_exp = exp
                    actual_days = max(1, d_diff)

            # Obtener cadena de opciones (ATM)
            chain = tk.option_chain(best_exp)
            calls = chain.calls
            
            # Estrategia de IV Robusta: Promedio de los 5 strikes más cercanos al precio spot
            # que tengan IV válido (> 0.001) y Open Interest > 0
            
            def get_robust_iv(options_df, spot_price):
                # Calcular distancia al spot
                options_df['dist'] = (options_df['strike'] - spot_price).abs()
                # Ordenar por cercanía
                candidates = options_df.sort_values('dist').head(5)
                # Filtrar basura
                valid = candidates[
                    (candidates['impliedVolatility'] > 0.001) & 
                    (candidates['impliedVolatility'] < 5.0)  # IV > 500% es error de data usualmente
                ]
                
                if not valid.empty:
                    # Retornar promedio ponderado por cercanía (inverso de distancia)
                    # O simple promedio si están muy cerca
                    return valid['impliedVolatility'].mean()
                return None

            iv = get_robust_iv(calls, spot)
            
            if iv is None:
                # Fallback: Intentar con Puts
                iv = get_robust_iv(chain.puts, spot)
            
            if iv is None:
                # Fallback 2: Intentar siguiente vencimiento si existe
                if len(exps) > 1:
                    next_exp = exps[1]
                    chain_next = tk.option_chain(next_exp)
                    iv = get_robust_iv(chain_next.calls, spot) or get_robust_iv(chain_next.puts, spot)

            if iv is None:
                return f"[INFO] No hay volatilidad implícita válida para {symbol}."
            
            # Strike referencial (el más cercano)
            idx_atm = (calls['strike'] - spot).abs().idxmin()
            strike = calls.loc[idx_atm, 'strike']

            # --- CÁLCULOS MATEMÁTICOS ---
            T = actual_days / 365.0
            sigma = iv
            r = self._get_rf_rate()
            
            # Expected Move (1 Desviación Estándar = 68% probabilidad)
            expected_move_pct = sigma * math.sqrt(T)
            expected_move_abs = spot * expected_move_pct
            
            # Niveles de Probabilidad (Standard Deviations)
            range_1sd_up = spot + expected_move_abs
            range_1sd_down = spot - expected_move_abs
            range_2sd_up = spot + (2 * expected_move_abs)
            range_2sd_down = spot - (2 * expected_move_abs)

            # Cálculo de Delta aproximado (Probabilidad de quedar ITM)
            d1 = (math.log(spot / strike) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
            prob_itm = norm.cdf(d1) * 100

            # --- CONSTRUCCIÓN DEL REPORTE PARA EL LLM ---
            reporte = (
                f"ANÁLISIS DE EXPECTATIVAS DE MERCADO: {symbol}\n"
                f"-------------------------------------------\n"
                f"Precio Actual: {spot:.2f} | Fecha Expiración: {best_exp} ({actual_days} días)\n"
                f"Volatilidad Implicada (IV): {iv*100:.2f}%\n"
                f"Probabilidad de ser Alcista (Delta ATM): {prob_itm:.1f}%\n\n"
                f"RANGOS DE PRECIO ESPERADOS (ESTADÍSTICA):\n"
                f"1. Rango 68% Probabilidad (1 SD):\n"
                f"   - Máximo: {range_1sd_up:.2f} (+{expected_move_pct*100:.1f}%)\n"
                f"   - Mínimo: {range_1sd_down:.2f} (-{expected_move_pct*100:.1f}%)\n\n"
                f"2. Rango 95% Probabilidad (2 SD - Extremos):\n"
                f"   - Techo: {range_2sd_up:.2f} (+{expected_move_pct*200:.1f}%)\n"
                f"   - Suelo: {range_2sd_down:.2f} (-{expected_move_pct*200:.1f}%)\n"
                f"-------------------------------------------\n"
                f"Interpretación: El mercado descuenta un movimiento promedio de +/- {expected_move_abs:.2f} puntos.\n"
            )
            
            return reporte

        except Exception as e:
            return f"[ERROR] Error analizando {symbol}: {str(e)}"

def leer_expectativas_opciones(ticker: str, dias: int = 30) -> str:
    """Función de entrada para el Chatbot."""
    analyzer = MarketExpectationAnalyzer()
    return analyzer.analyze_ticker(ticker, dias)

if __name__ == "__main__":
    # Prueba rápida
    print(leer_expectativas_opciones("NVDA", 30))