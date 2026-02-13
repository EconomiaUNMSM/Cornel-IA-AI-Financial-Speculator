import yfinance as yf
import pandas as pd

def obtener_upside_analistas(simbolo: str) -> str:
    """
    Obtiene los objetivos de precio de analistas (target prices) y calcula
    el potencial de subida/bajada (upside) respecto al precio actual.
    
    Args:
        simbolo (str): Ticker de la acción (ej: 'AAPL', 'MSFT', 'NVIDIA').
        
    Returns:
        str: Resumen detallado para el LLM con precios objetivo y recomendaciones.
    """
    try:
        ticker = yf.Ticker(simbolo)
        info = ticker.info
        
        # Extraer datos clave de analistas
        precio_actual = info.get('currentPrice') or info.get('regularMarketPrice')
        target_bajo = info.get('targetLowPrice')
        target_medio = info.get('targetMeanPrice')
        target_alto = info.get('targetHighPrice')
        recomendacion = info.get('recommendationKey', 'N/A').upper()
        num_analistas = info.get('numberOfAnalystOpinions', 0)
        
        if not precio_actual or not target_medio:
            return f"[INFO] No hay datos de analistas suficientes para {simbolo}."
            
        # Calcular Upside (%)
        def calcular_upside(target, actual):
            return ((target / actual) - 1) * 100 if target and actual else 0

        upside_bajo = calcular_upside(target_bajo, precio_actual)
        upside_medio = calcular_upside(target_medio, precio_actual)
        upside_alto = calcular_upside(target_alto, precio_actual)
        
        resumen = (
            f"DATOS DE ANALISTAS PARA: {simbolo.upper()}\n"
            f"-------------------------------------------\n"
            f"Precio Actual: {precio_actual} {info.get('currency', 'USD')}\n"
            f"Consenso: {recomendacion} ({num_analistas} analistas)\n\n"
            f"PROYECCIONES (A 12 MESES):\n"
            f"- Optimista (Alto):  {target_alto} | Upside: {upside_alto:+.2f}%\n"
            f"- Promedio (Medio):  {target_medio} | Upside: {upside_medio:+.2f}%\n"
            f"- Pesimista (Bajo):  {target_bajo} | Upside: {upside_bajo:+.2f}%\n"
            f"-------------------------------------------\n"
        )
        
        return resumen

    except Exception as e:
        return f"[ERROR] Error al obtener upside de {simbolo}: {str(e)}"

if __name__ == "__main__":
    # Prueba con una acción popular
    print(obtener_upside_analistas("TSLA"))
