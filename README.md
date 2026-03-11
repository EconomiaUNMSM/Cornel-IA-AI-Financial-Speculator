# 💎 Cornel-IA Tyxe: AI Financial Speculator

[English](README.md) | [Español](README.es.md) | [Português](README.pt.md) | [中文](README.zh.md)

**Your Trusted Speculator.**

![System main screen](assets/pantalla_inicio.png)

Cornel-IA Tyxe is not a simple chatbot; she is an **elite financial artificial intelligence** designed with an insightful, professional, and slightly cynical personality, akin to a *hedge fund manager*. Her goal is not just to answer, but to **understand the market**, remember your investment thesis, and challenge your ideas with data.

---

## 🧠 Personality and Utility
Cornel-IA has been trained (via *System Prompting*) to act as a senior analyst.
- **Direct and to the point:** She doesn't waste time with empty greetings.
- **Data-Driven:** If you ask for a price and she can't verify it with her tools, she'll tell you. **She does not hallucinate prices.**
- **Elephant Memory:** Remembers your past conversations, your favorite assets, and how your sentiment about them has changed over time.

![Demonstrates multi-user support](assets/soporte_multiusuario.png)

## 🚀 Main Features

### 1. Multi-User System and Vector Memory
- **Session Management:** Create multiple independent "terminals" (users) and chat sessions.
- **Semantic Memory (RAG):** Uses **LanceDB** to store and retrieve past conversation snippets. Cornel-IA can tell you: *"3 weeks ago you were bullish on NVIDIA, what changed?"*.
- **Continuity:** Analyzes the evolution of your projections and investment thesis over time.

### 2. Advanced Chart Generator
Cornel-IA generates interactive visualizations directly in the chat using **Plotly**:
- **Macroeconomic Projections:** Line charts showing the current price vs. what the market is pricing in for the next 4 quarters (Q1-Q4). Example: Commodities, Economic Growth, Interest Rates, etc.

![Shows economic projections](assets/proyecciones_economicas.png)

- **Real-Time Technical Analysis:** Candlestick charts with built-in indicators for price action analysis. Example: NVDA, GC=F, QQQ, etc.

![In-chat candlestick charts](assets/graficos_velas.png)

### 3. Market Tools (Specialized Toolkit)
Cornel-IA doesn't guess; she queries an arsenal of technical tools to substantiate her reports:
- **`check_market_data` & `query_market_db`**: Acts as the data brain. Verifies data freshness and executes SQL queries on a proprietary database that consolidates current prices, quarterly projections, and sentiment signals calculated algorithmically (Trading Economics).
- **`extraer_noticias_finance`**: High-speed scanning of financial headlines using Yahoo Finance. Not only reads news but allows the AI to analyze the narrative impact on specific assets.
- **`plot_technical_chart`**: Advanced charting engine that generates Japanese candlesticks (OHLC) integrating price history to identify supports, resistances, and visual trends.
- **`obtener_upside_analistas`**: Extracts the consensus of institutional analysts, providing the "Target Price" and calculating the expected return percentage (*upside*) vs. the current price.
- **`obtener_analisis_tecnico`**: Retrieves key indicators (RSI, Moving Averages, MACD) to provide a quantitative reading of market momentum.
- **`vision_individual_analyst`**: Multimodal capability so Cornel-IA can "see" and analyze external charts or financial terminal screenshots, interpreting visual patterns expertly.
- **`leer_expectativas_opciones`**: (Beta) Analyzes the options market (Put/Call ratios) to infer where large players are placing their bets regarding future volatility.

![Complete Cornel-IA analysis summary](assets/analisis_completo.png)

---

## 🛠️ Tech Stack
A robust system built with modern and efficient technology:
- **Frontend:** Streamlit (with CSS injection for Premium "Glassmorphism" UI).
- **LLM Orchestration:** LiteLLM (Unified interface for any model).
- **Database:** SQLite (History and Market Data) + LanceDB (Vector).
- **Visualization:** Plotly Interactive.
- **Backend Logic:** Pure Python with custom state management.

---

## 💸 100% Free Usage with OpenRouter

Cornel-IA Tyxe is designed to be accessible. You can run her using **free** high-performance models via OpenRouter.

### Steps for Free Setup:

1.  **Get your API Key:**
    - Go to [OpenRouter.ai](https://openrouter.ai/).
    - Sign up and create a new API Key in your account settings.
    - Make sure you have access to the free models (Free Tier).

2.  **Configure your Models:**
    Create or edit the `.env` file, or modify `config.py` to use the following free and low-cost models:

    ```bash
    # .env
    OPENROUTER_API_KEY="your-api-key-here"

    # Chat Model (Free router that randomly selects models according to the assigned task)
    DEFAULT_CHAT_MODEL="openrouter/openrouter/free"

    # Vision Model (Free and powerful for image/chart analysis)
    DEFAULT_VISION_MODEL="openrouter/qwen/qwen3-vl-8b-instruct"

    # Embeddings (Extremely low cost with OpenAI or look for alternatives on HuggingFace)
    EMBEDDING_MODEL="openrouter/openai/text-embedding-3-small"
    ```

3.  **Run the System:**
    ```bash
    pip install -r requirements.txt
    streamlit run app.py
    ```

---

## ⚠️ Financial Disclaimer

> **IMPORTANT:** Cornel-IA Tyxe is a **research and educational** tool. The projections, charts, and data provided by the system are based on external sources and language models that may make mistakes or present outdated information.
>
> **DO NOT USE** this software as the sole basis for making real-money investment decisions. Trading and investing involve a significant risk of capital loss. Always verify data with official sources (Bloomberg, Reuters, Brokers) before trading. The creator of this software is not responsible for financial losses resulting from its use.

---
*Developed with 💎 by EconomiaUNMSM*
