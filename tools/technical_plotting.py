import yfinance as yf
import plotly.graph_objects as go
import pandas as pd

from plotly.subplots import make_subplots

def generate_candlestick_chart(ticker: str, period: str = "1y"):
    """
    Genera un gráfico técnico avanzado (Velas + SMA + Bollinger + RSI + Volumen).
    """
    try:
        # 1. Descargar datos
        df = yf.download(ticker, period=period, interval="1d", progress=False)
        
        if df.empty:
            return None
        
        # Flatten MultiIndex columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)

        # 2. Calcular Indicadores
        # SMAs
        df['SMA20'] = df['Close'].rolling(window=20).mean()
        df['SMA50'] = df['Close'].rolling(window=50).mean()
        df['SMA200'] = df['Close'].rolling(window=200).mean()
        
        # Bollinger Bands (20, 2)
        std = df['Close'].rolling(window=20).std()
        df['UpperBB'] = df['SMA20'] + (std * 2)
        df['LowerBB'] = df['SMA20'] - (std * 2)

        # RSI (14)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        # 3. Crear Subplots (3 filas: Precio, Volumen, RSI)
        fig = make_subplots(
            rows=3, cols=1, 
            shared_xaxes=True, 
            vertical_spacing=0.05,
            row_heights=[0.6, 0.2, 0.2],
            subplot_titles=(f"{ticker} Price & Indicators", "Volume", "RSI (14)")
        )

        # --- Fila 1: Precio + SMAs + Bollinger ---
        # Velas
        fig.add_trace(go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
            name='Price', increasing_line_color='#00f2ff', decreasing_line_color='#ff0055'
        ), row=1, col=1)

        # SMAs
        fig.add_trace(go.Scatter(x=df.index, y=df['SMA20'], line=dict(color='yellow', width=1), name='SMA 20'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['SMA50'], line=dict(color='orange', width=1.5), name='SMA 50'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['SMA200'], line=dict(color='purple', width=2), name='SMA 200'), row=1, col=1)

        # Bollinger
        fig.add_trace(go.Scatter(
            x=df.index, y=df['UpperBB'], 
            line=dict(color='rgba(255, 255, 255, 0.3)', width=1), name='Upper BB', showlegend=False
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df['LowerBB'], 
            line=dict(color='rgba(255, 255, 255, 0.3)', width=1), 
            fill='tonexty', fillcolor='rgba(255, 255, 255, 0.05)', name='Bollinger Bands'
        ), row=1, col=1)

        # --- Fila 2: Volumen ---
        colors_vol = ['#00f2ff' if c >= o else '#ff0055' for c, o in zip(df['Close'], df['Open'])]
        fig.add_trace(go.Bar(
            x=df.index, y=df['Volume'], 
            marker_color=colors_vol, name='Volume', opacity=0.8
        ), row=2, col=1)

        # --- Fila 3: RSI ---
        fig.add_trace(go.Scatter(
            x=df.index, y=df['RSI'], 
            line=dict(color='#bd00ff', width=2), name='RSI'
        ), row=3, col=1)
        
        # Líneas de referencia RSI (70, 30)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1, annotation_text="Overbought")
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1, annotation_text="Oversold")

        # 4. Estilismo Global
        last_price = df['Close'].iloc[-1]
        fig.update_layout(
            title=dict(
                text=f"📊 Análisis Técnico Avanzado: {ticker.upper()} (${last_price:,.2f})",
                font=dict(size=16, color="white")
            ),
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=60, b=20),
            height=800,  # Más alto para acomodar subplots
            xaxis_rangeslider_visible=False,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    except Exception as e:
        print(f"Error generating chart for {ticker}: {e}")
        return None
