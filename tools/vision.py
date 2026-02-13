import os
import io
import base64
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.gridspec import GridSpec
from litellm import completion
from datetime import datetime
from typing import List, Optional

from config import VISION_MODEL, OPENROUTER_API_KEY
API_KEY = OPENROUTER_API_KEY

def generar_grafico_individual(ticker: str, period: str = "6mo") -> Optional[str]:
    """
    Genera un panel técnico profesional para un solo activo con:
    Velas, Medias Móviles (20/50), Bollinger, RSI y Volumen.
    Retorna la imagen en base64.
    """
    try:
        plt.style.use('dark_background')
        fig = plt.figure(figsize=(12, 10), dpi=100)
        gs = GridSpec(3, 1, height_ratios=[3, 1, 1], hspace=0.1)

        ax_price = fig.add_subplot(gs[0])
        ax_rsi = fig.add_subplot(gs[1], sharex=ax_price)
        ax_vol = fig.add_subplot(gs[2], sharex=ax_price)

        # Descarga de datos
        data = yf.download(ticker, period=period, progress=False, auto_adjust=False)
        if data.empty:
            return f"Error: No se encontraron datos para {ticker}"
        
        # Fix MultiIndex: yfinance puede devolver columnas como ('Close', 'GC=F')
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
        
        # Limpieza de datos
        data = data[['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
        
        # Indicadores
        close = data['Close'].squeeze()  # Asegurar que sea Series
        data['MA20'] = close.rolling(20).mean()
        data['MA50'] = close.rolling(50).mean()
        std = close.rolling(20).std()
        data['BB_up'] = data['MA20'] + 2 * std
        data['BB_low'] = data['MA20'] - 2 * std

        # RSI
        delta = data['Close'].diff()
        gain = delta.clip(lower=0).rolling(14).mean()
        loss = (-delta.clip(upper=0)).rolling(14).mean()
        data['RSI'] = 100 - (100 / (1 + (gain / loss)))

        # Fechas para matplotlib
        dates = mdates.date2num(data.index)
        
        # Período de ancho de velas
        width = 0.6
        
        # Dibujar Velas
        up = data['Close'] >= data['Open']
        ax_price.vlines(dates, data['Low'], data['High'], color='white', linewidth=0.7)
        ax_price.bar(dates[up], data['Close'][up]-data['Open'][up], bottom=data['Open'][up], color='#26a69a', width=width)
        ax_price.bar(dates[~up], data['Close'][~up]-data['Open'][~up], bottom=data['Open'][~up], color='#ef5350', width=width)
        
        # Indicadores
        ax_price.plot(dates, data['MA20'], color='#2196f3', label='MA20', alpha=0.9, linewidth=1.5)
        ax_price.plot(dates, data['MA50'], color='#ff9800', label='MA50', alpha=0.9, linewidth=1.5)
        ax_price.fill_between(dates, data['BB_up'], data['BB_low'], color='gray', alpha=0.15, label='Bollinger')
        
        ax_price.set_title(f"ANÁLISIS TÉCNICO VISUAL: {ticker.upper()}", fontweight='bold', color='gold', pad=20)
        ax_price.legend(loc='upper left', fontsize=9)
        ax_price.grid(alpha=0.15)

        # RSI subplot
        ax_rsi.plot(dates, data['RSI'], color='#9c27b0', linewidth=1.2)
        ax_rsi.axhline(70, color='#ef5350', linestyle='--', alpha=0.5)
        ax_rsi.axhline(30, color='#26a69a', linestyle='--', alpha=0.5)
        ax_rsi.set_ylim(0, 100)
        ax_rsi.set_ylabel('RSI (14)', fontsize=9)
        ax_rsi.grid(alpha=0.1)

        # Vol subplot
        ax_vol.bar(dates, data['Volume'], color='gray', alpha=0.4)
        ax_vol.set_ylabel('Volumen', fontsize=9)
        ax_vol.xaxis.set_major_formatter(mdates.DateFormatter('%d-%m-%Y'))
        ax_vol.grid(alpha=0.1)

        # Ajustes finales
        plt.setp(ax_price.get_xticklabels(), visible=False)
        plt.setp(ax_rsi.get_xticklabels(), visible=False)
        plt.xticks(rotation=45)

        # Buffer a Base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', dpi=120)
        plt.close()
        return base64.b64encode(buf.getvalue()).decode('utf-8')

    except Exception as e:
        return f"Error generando gráfico: {str(e)}"

def analizar_grafico_individual_ia(ticker: str, img_b64: str) -> str:
    """
    Realiza la llamada al modelo de visión para interpretar el gráfico del activo.
    """
    sys_prompt = f"""Eres un Analista Técnico Senior. Analiza el gráfico de velas de {ticker.upper()}. 
Identifica patrones de velas, niveles de soporte/resistencia visuales, y el estado del RSI/Bollinger.
Proporciona un diagnóstico claro y una recomendación (Alcista, Bajista o Neutral).
Sé directo, profesional y conciso."""

    try:
        response = completion(
            model=VISION_MODEL,
            api_key=API_KEY,
            messages=[
                {"role": "system", "content": sys_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Analiza técnicamente el gráfico de {ticker}"},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}}
                    ]
                }
            ],
            temperature=0.2
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error en visión IA: {str(e)}"

def vision_individual_analyst(ticker: str) -> str:
    """
    Función unificada para generar y analizar el gráfico de un solo activo.
    """
    img = generar_grafico_individual(ticker)
    if img.startswith("Error"):
        return img
    return analizar_grafico_individual_ia(ticker, img)

if __name__ == "__main__":
    # Prueba rápida
    print(vision_individual_analyst("AAPL"))