import yfinance as yf
import pandas as pd
from datetime import datetime
import time

def safe_parse_news_from_yf(news_results, max_count: int = 3) -> list:
    """
    Parsea de forma segura los resultados de yf.Search o ticker.news.
    Normaliza los campos a un formato estándar.
    """
    out = []
    if not news_results:
        return out
    
    # Manejar si es objeto SearchResult o lista directa
    news_list = news_results
    if hasattr(news_results, 'news'):
        news_list = news_results.news
    
    for item in news_list:
        try:
            title = item.get("title", "")
            publisher = item.get("publisher", item.get("providerName", "Desconocido"))
            link = item.get("link", "")
            
            # Timestamp handling
            ts = item.get("providerPublishTime", None)
            if ts:
                dt = datetime.fromtimestamp(int(ts))
                str_date = dt.strftime('%Y-%m-%d %H:%M')
            else:
                str_date = "N/A"
            
            # Related tickers
            related = ", ".join(item.get("relatedTickers", []))

            out.append({
                "title": title,
                "publisher": publisher,
                "date": str_date,
                "link": link,
                "related": related
            })
        except Exception:
            continue
            
    return out[:max_count]

def extraer_noticias_finance(
    simbolo: str = "^GSPC", 
    max_articulos: int = 3
) -> str:
    """
    Extrae noticias financieras usando yfinance.Search (método robusto).
    
    Args:
        simbolo (str): Ticker o término de búsqueda (ej: 'Gold', 'AAPL', 'USD/PEN').
        max_articulos (int): Cantidad de noticias.
        
    Returns:
        str: Resumen formateado de noticias.
    """
    try:
        # 1. Intentar búsqueda específica con yf.Search (Mejor para keywords como 'Gold')
        try:
            search_result = yf.Search(query=simbolo, news_count=max_articulos + 2) # Pedir un poco más por si acaso
            news_raw = getattr(search_result, 'news', [])
        except Exception as e:
            print(f"[WARN] Falló yf.Search para {simbolo}: {e}. Intentando fallback a Ticker...")
            news_raw = []

        # 2. Fallback: Si yf.Search falla o no trae nada, intentar con Ticker directo
        if not news_raw:
            try:
                # Intento asumir que es un Ticker válido
                t = yf.Ticker(simbolo)
                news_raw = t.news
            except Exception:
                pass
        
        # 3. Parsear resultados
        parsed_news = safe_parse_news_from_yf(news_raw, max_articulos)
        
        if not parsed_news:
             return f"[INFO] No se encontraron noticias recientes específicas para '{simbolo}'."

        # 4. Formatear salida
        output = [f"--- NOTICIAS RECIENTES: {simbolo} ---"]
        for i, item in enumerate(parsed_news, 1):
            block = (
                f"\n[{i}] {item['title']}\n"
                f"    Fuente: {item['publisher']} | Fecha: {item['date']}\n"
                f"    Link: {item['link']}"
            )
            output.append(block)
        
        return "\n".join(output)

    except Exception as e:
        return f"[ERROR] Error crítico al buscar noticias: {str(e)}"

if __name__ == "__main__":
    print(extraer_noticias_finance("Gold", 3))
    print(extraer_noticias_finance("AAPL", 3))