# 💎 Cornel-IA Tyxe: AI Financial Speculator

[English](README.md) | [Español](README.es.md) | [Português](README.pt.md) | [中文](README.zh.md)

**A Sua Especuladora de Confiança.**

![Tela principal do sistema](assets/pantalla_inicio.png)

A Cornel-IA Tyxe não é um simples chatbot; é uma **inteligência artificial financeira de elite** projetada com uma personalidade perspicaz, profissional e ligeiramente cínica, no estilo de um gestor de fundos de cobertura (*hedge fund manager*). Seu objetivo não é apenas responder, mas **entender o mercado**, lembrar de suas teses de investimento e desafiar suas ideias com dados.

---

## 🧠 Personalidade e Utilidade
A Cornel-IA foi treinada (via *System Prompting*) para atuar como uma analista sênior.
- **Direta e ao ponto:** Não perde tempo com saudações vazias.
- **Data-Driven:** Se você pedir um preço e ela não puder verificar com suas ferramentas, ela lhe dirá. **Ela não alucina preços.**
- **Memória de Elefante:** Lembra de suas conversas passadas, de seus ativos favoritos e de como seu sentimento sobre eles mudou ao longo do tempo.

![Demonstra o suporte multiusuário](assets/soporte_multiusuario.png)

## 🚀 Principais Características

### 1. Sistema Multiusuário e Memória Vetorial
- **Gerenciamento de Sessões:** Crie múltiplos "terminais" (usuários) e sessões de chat independentes.
- **Memória Semântica (RAG):** Utiliza o **LanceDB** para armazenar e recuperar trechos de conversas anteriores. A Cornel-IA pode lhe dizer: *"Há 3 semanas você estava otimista com a NVIDIA, o que mudou?"*.
- **Continuidade:** Analisa a evolução de suas projeções e teses de investimento ao longo do tempo.

### 2. Gerador de Gráficos Avançados
A Cornel-IA gera visualizações interativas diretamente no chat usando o **Plotly**:
- **Projeções Macroeconômicas:** Gráficos de linha mostrando o preço atual vs. o que o mercado precificou para os próximos 4 trimestres (Q1-Q4). Exemplo: Commodities, Crescimento Econômico, Taxas de Juros, etc.

![Mostra projeções econômicas](assets/proyecciones_economicas.png)

- **Análise Técnica em Tempo Real:** Gráficos de velas (Candlestick) com indicadores integrados para análise de ação de preço. Exemplo: NVDA, GC=F, QQQ, etc.

![Gráficos de velas no mesmo chat](assets/graficos_velas.png)

### 3. Ferramentas de Mercado (Toolkit Especializado)
A Cornel-IA não adivinha; ela consulta um arsenal de ferramentas técnicas para fundamentar seus relatórios:
- **`check_market_data` & `query_market_db`**: Atua como o cérebro de dados. Verifica o frescor das informações e executa consultas SQL em um banco de dados proprietário que consolida preços atuais, projeções trimestrais e sinais de sentimento calculados algoritmicamente (Trading Economics).
- **`extraer_noticias_finance`**: Escaneamento em alta velocidade de manchetes financeiras pelo Yahoo Finance. Não apenas lê notícias, mas permite que a IA analise o impacto da narrativa em ativos específicos.
- **`plot_technical_chart`**: Motor de gráficos avançados que gera velas japonesas (OHLC) integrando o histórico de preços para identificar suportes, resistências e tendências visuais.
- **`obtener_upside_analistas`**: Extrai o consenso dos analistas institucionais, fornecendo o "Preço Alvo" (Target Price) e calculando a porcentagem de retorno esperado (*upside*) vs. o preço atual.
- **`obtener_analisis_tecnico`**: Recupera os principais indicadores (RSI, Médias Móveis, MACD) para fornecer uma leitura quantitativa do momentum do mercado.
- **`vision_individual_analyst`**: Capacidade multimodal para que a Cornel-IA possa "ver" e analisar gráficos externos ou capturas de tela de terminais financeiros, interpretando padrões visuais de forma especializada.
- **`leer_expectativas_opciones`**: (Beta) Analisa o mercado de opções (Put/Call ratios) para inferir onde os grandes players estão fazendo suas apostas em relação à volatilidade futura.

![Resumo completo da análise da Cornel-IA](assets/analisis_completo.png)

---

## 🛠️ Tech Stack
Um sistema robusto construído com tecnologia moderna e eficiente:
- **Frontend:** Streamlit (com injeção de CSS para UI "Glassmorphism" Premium).
- **Orquestração LLM:** LiteLLM (Interface unificada para qualquer modelo).
- **Banco de Dados:** SQLite (Histórico e Dados de Mercado) + LanceDB (Vetorial).
- **Visualização:** Plotly Interactive.
- **Backend Logic:** Python puro com gerenciamento de estado personalizado.

---

## 💸 Uso 100% Gratuito com o OpenRouter

A Cornel-IA Tyxe foi projetada para ser acessível. Você pode executá-la usando modelos de alto desempenho **gratuitos** por meio do OpenRouter.

### Passos para Configuração Gratuita:

1.  **Obtenha sua Chave de API:**
    - Acesse [OpenRouter.ai](https://openrouter.ai/).
    - Inscreva-se e crie uma nova Chave de API nas configurações da sua conta.
    - Certifique-se de ter acesso aos modelos gratuitos (Free Tier).

2.  **Configure seus Modelos:**
    Crie ou edite o arquivo `.env` ou modifique o `config.py` para usar os seguintes modelos gratuitos e de baixo custo:

    ```bash
    # .env
    OPENROUTER_API_KEY="sua-api-key-aqui"

    # Modelo de Chat (Roteador gratuito que seleciona modelos aleatoriamente de acordo com a tarefa)
    DEFAULT_CHAT_MODEL="openrouter/openrouter/free"

    # Modelo de Visão (Gratuito e poderoso para análise de imagens/gráficos)
    DEFAULT_VISION_MODEL="openrouter/qwen/qwen3-vl-8b-instruct"

    # Embeddings (Custo extremamente baixo com a OpenAI ou procure alternativas no HuggingFace)
    EMBEDDING_MODEL="openrouter/openai/text-embedding-3-small"
    ```

3.  **Execute o Sistema:**
    ```bash
    pip install -r requirements.txt
    streamlit run app.py
    ```

---

## ⚠️ Isenção de Responsabilidade Financeira

> **IMPORTANTE:** A Cornel-IA Tyxe é uma ferramenta **educacional e de pesquisa**. As projeções, gráficos e dados fornecidos pelo sistema são baseados em fontes externas e modelos de linguagem que podem cometer erros ou apresentar informações desatualizadas.
>
> **NÃO USE** este software como a única base para tomar decisões de investimento com dinheiro real. Trading e investimentos envolvem um risco significativo de perda de capital. Sempre verifique os dados com fontes oficiais (Bloomberg, Reuters, Corretores) antes de operar. O criador deste software não se responsabiliza por perdas financeiras resultantes de seu uso.

---
*Desenvolvido com 💎 por EconomiaUNMSM*
