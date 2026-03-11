# 💎 Cornel-IA Tyxe: AI Financial Speculator

[English](README.md) | [Español](README.es.md) | [Português](README.pt.md) | [中文](README.zh.md)

**Tu Especuladora de Confianza.**

![Pantalla principal del sistema](assets/pantalla_inicio.png)

Cornel-IA Tyxe no es un simple chatbot; es una **inteligencia artificial financiera de élite** diseñada con una personalidad perspicaz, profesional y ligeramente cínica, al estilo de un gestor de fondos de cobertura (*hedge fund manager*). Su objetivo no es solo responder, sino **entender el mercado**, recordar tus tesis de inversión y desafiar tus ideas con datos.

---

## 🧠 Personalidad y Utilidad
Cornel-IA ha sido entrenada (vía *System Prompting*) para actuar como una analista senior.
- **Directa y al grano:** No pierde tiempo con saludos vacíos.
- **Data-Driven:** Si le pides un precio y no puede verificarlo con sus herramientas, te lo dirá. **No alucina precios.**
- **Memoria de Elefante:** Recuerda tus conversaciones pasadas, tus activos favoritos y cómo ha cambiado tu sentimiento sobre ellos a lo largo del tiempo.

![Demuestra el soporte multiusario](assets/soporte_multiusuario.png)

## 🚀 Características Principales

### 1. Sistema Multi-Usuario y Memoria Vectorial
- **Gestión de Sesiones:** Crea múltiples "terminales" (usuarios) y sesiones de chat independientes.
- **Memoria Semántica (RAG):** Utiliza **LanceDB** para almacenar y recuperar fragmentos de conversaciones pasadas. Cornel-IA puede decirte: *"Hace 3 semanas eras alcista en NVIDIA, ¿qué cambió?"*.
- **Continuidad:** Analiza la evolución de tus proyecciones y tesis de inversión a lo largo del tiempo.

### 2. Generador de Gráficos Avanzados
Cornel-IA genera visualizaciones interactivas directamente en el chat utilizando **Plotly**:
- **Proyecciones Macroeconómicas:** Gráficos de líneas que muestran el precio actual vs. lo que el mercado descuenta para los próximos 4 trimestres (Q1-Q4). Ejemplo: Commodities, Crecimiento Económico, Tasas de Interés, etc. 

![Muestra proyeciones económicas](assets/proyecciones_economicas.png)

- **Análisis Técnico en Tiempo Real:** Gráficos de velas (Candlestick) con indicadores integrados para análisis de acción de precio. Ejemplo: NVDA, GC=F, QQQ, etc.

![Plot de gráficos de velas en el mismo chat](assets/graficos_velas.png)

### 3. Herramientas de Mercado (Toolkit Especializado)
Cornel-IA no adivina; consulta un arsenal de herramientas técnicas para fundamentar sus reportes:
- **`check_market_data` & `query_market_db`**: Actúa como el cerebro de datos. Verifica la frescura de la información y ejecuta consultas SQL sobre una base de datos propia que consolida precios actuales, proyecciones trimestrales y señales de sentimiento calculadas algorítmicamente (Trading Economics).
- **`extraer_noticias_finance`**: Escaneo de alta velocidad de titulares financieros mediante Yahoo Finance. No solo lee noticias, sino que permite a la IA analizar el impacto narrativo en activos específicos.
- **`plot_technical_chart`**: Motor de graficación avanzada que genera velas japonesas (OHLC) integrando el historial de precios para identificar soportes, resistencias y tendencias visuales.
- **`obtener_upside_analistas`**: Extrae el consenso de analistas institucionales, proporcionando el "Precio Objetivo" (Target Price) y calculando el porcentaje de retorno esperado (*upside*) vs. el precio actual.
- **`obtener_analisis_tecnico`**: Recupera indicadores clave (RSI, Medias Móviles, MACD) para dar una lectura cuantitativa del momentum del mercado.
- **`vision_individual_analyst`**: Capacidad multimodal para que Cornel-IA "vea" y analice gráficos externos o capturas de terminales financieras, interpretando patrones visuales de forma experta.
- **`leer_expectativas_opciones`**: (Beta) Analiza el mercado de opciones (Put/Call ratios) para inferir dónde están colocando sus apuestas los grandes jugadores respecto a la volatilidad futura.

![Resumen completo de análisis de Cornel-IA](assets/analisis_completo.png)

---

## 🛠️ Tech Stack
Un sistema robusto construido con tecnología moderna y eficiente:
- **Frontend:** Streamlit (con inyección de CSS para UI "Glassmorphism" Premium).
- **LLM Orchestration:** LiteLLM (Interfaz unificada para cualquier modelo).
- **Base de Datos:** SQLite (Historial y Datos de Mercado) + LanceDB (Vectorial).
- **Visualización:** Plotly Interactive.
- **Backend Logic:** Python puro con gestión de estado personalizada.

---

## 💸 Uso 100% Gratuito con OpenRouter

Cornel-IA Tyxe está diseñada para ser accesible. Puedes ejecutarla utilizando modelos **gratuitos** de alto rendimiento a través de OpenRouter.

### Pasos para Configuración Gratuita:

1.  **Obtén tu API Key:**
    - Ve a [OpenRouter.ai](https://openrouter.ai/).
    - Regístrate y crea una nueva API Key en las opciones de tu cuenta.
    - Asegúrate de tener acceso a los modelos gratuitos (Free Tier).

2.  **Configura tus Modelos:**
    Crea o edita el archivo `.env` o modifica `config.py` para usar los siguientes modelos gratuitos y de bajo costo:

    ```bash
    # .env
    OPENROUTER_API_KEY="tu-api-key-aqui"

    # Modelo de Chat (Router gratuito que selecciona modelos aleatoriamente según la tarea asignada)
    DEFAULT_CHAT_MODEL="openrouter/openrouter/free"

    # Modelo de Visión (Gratuito y potente para análisis de imágenes/gráficos)
    DEFAULT_VISION_MODEL="openrouter/qwen/qwen3-vl-8b-instruct"

    # Embeddings (Costo extremadamente bajo con OpenAI o busca alternativas en HuggingFace)
    EMBEDDING_MODEL="openrouter/openai/text-embedding-3-small"
    ```

3.  **Ejecuta el Sistema:**
    ```bash
    pip install -r requirements.txt
    streamlit run app.py
    ```

---

## ⚠️ Disclaimer Financiero

> **IMPORTANTE:** Cornel-IA Tyxe es una herramienta de **investigación y educación**. Las proyecciones, gráficos y datos proporcionados por el sistema se basan en fuentes externas y modelos de lenguaje que pueden cometer errores o presentar información desactualizada.
>
> **NO UTILICES** este software como única base para tomar decisiones de inversión con dinero real. El trading y la inversión conllevan riesgos significativos de pérdida de capital. Verifica siempre los datos en fuentes oficiales (Bloomberg, Reuters, Brokers) antes de operar. El creador de este software no se hace responsable de pérdidas financieras derivadas de su uso.

---
*Desarrollado con 💎 por EconomiaUNMSM*
