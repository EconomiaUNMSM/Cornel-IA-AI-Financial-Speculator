# 💎 Cornel-IA Tyxe: AI Financial Speculator

[English](README.md) | [Español](README.es.md) | [Português](README.pt.md) | [中文](README.zh.md)

**您值得信赖的投机者。**

![系统主界面](assets/pantalla_inicio.png)

Cornel-IA Tyxe 不是一个简单的聊天机器人；她是一个**精英级的金融人工智能**，设计有敏锐、专业且略带愤世嫉俗的个性，就像一个真正的对冲基金经理（*hedge fund manager*）。她的目标不仅是回答问题，而是**了解市场**，记住您的投资论点，并用数据挑战您的想法。

---

## 🧠 个性与效用
Cornel-IA 经过训练（通过 *System Prompting*）以高级分析师的身份行事。
- **直奔主题：** 她不会把时间浪费在空洞的问候上。
- **数据驱动：** 如果您询问价格而她无法使用其工具进行验证，她会告诉您。**她不会凭空捏造价格。**
- **非凡的记忆力：** 记住您过去的对话，您最喜欢的资产，以及您对它们的看法随时间发生的变化。

![演示多用户支持](assets/soporte_multiusuario.png)

## 🚀 主要特点

### 1. 多用户系统和向量记忆
- **会话管理：** 创建多个独立的“终端”（用户）和聊天会话。
- **语义记忆 (RAG)：** 使用 **LanceDB** 存储和检索过去对话的片段。Cornel-IA 可以告诉您：*“三周前您看好 NVIDIA，现在发生了什么变化？”*。
- **连续性：** 分析您的预测和投资论点随时间的演变。

### 2. 高级图表生成器
Cornel-IA 使用 **Plotly** 直接在聊天中生成交互式可视化：
- **宏观经济预测：** 显示当前价格与市场对未来 4 个季度 (Q1-Q4) 定价的折线图。示例：商品，经济增长，利率等。

![显示经济预测](assets/proyecciones_economicas.png)

- **实时技术分析：** 带有内置指标的蜡烛图 (Candlestick)，用于价格行为分析。示例：NVDA，GC=F，QQQ 等。

![聊天中的蜡烛图](assets/graficos_velas.png)

### 3. 市场工具（专业工具包）
Cornel-IA 不靠猜测；她查询一系列技术工具来证实她的报告：
- **`check_market_data` & `query_market_db`**：充当数据大脑。验证数据新鲜度，并在专有数据库上执行 SQL 查询，该数据库整合了当前价格、季度预测和根据算法（Trading Economics）计算的情绪信号。
- **`extraer_noticias_finance`**：使用 Yahoo Finance 高速扫描金融头条新闻。不仅阅读新闻，还使 AI 能够分析特定资产的叙事影响。
- **`plot_technical_chart`**：高级图表引擎，生成结合价格历史的日本蜡烛图（OHLC），以识别支撑位、阻力位和视觉趋势。
- **`obtener_upside_analistas`**：提取机构分析师的共识，提供“目标价”，并计算与当前价格相比的预期回报百分比（*upside*）。
- **`obtener_analisis_tecnico`**：检索关键指标（RSI、移动平均线、MACD），以提供市场动量的定量读取。
- **`vision_individual_analyst`**：多模态功能，使 Cornel-IA 可以“看懂”并分析外部图表或金融终端的屏幕截图，以专家方式解释视觉模式。
- **`leer_expectativas_opciones`**： (Beta版) 分析期权市场（看跌/看涨比率），以推断大玩家在未来波动性方面下注的位置。

![Cornel-IA 完整分析摘要](assets/analisis_completo.png)

---

## 🛠️ 技术栈
一个利用现代高效技术构建的强大系统：
- **前端：** Streamlit (带有高级 "Glassmorphism" UI CSS 注入)。
- **LLM 编排：** LiteLLM (适用于任何模型的统一接口)。
- **数据库：** SQLite (历史记录和市场数据) + LanceDB (向量)。
- **可视化：** Plotly Interactive。
- **后端逻辑：** 带有自定义状态管理的纯 Python。

---

## 💸 通过 OpenRouter 100% 免费使用

Cornel-IA Tyxe 旨在让人人都能使用。您可以通过 OpenRouter 使用**免费**的高性能模型来运行她。

### 免费设置步骤：

1.  **获取您的 API Key：**
    - 访问 [OpenRouter.ai](https://openrouter.ai/)。
    - 注册并在您的帐户设置中创建一个新的 API Key。
    - 确保您可以访问免费模型（Free Tier）。

2.  **配置您的模型：**
    创建或编辑 `.env` 文件，或修改 `config.py` 文件，以使用以下免费和低成本的模型：

    ```bash
    # .env
    OPENROUTER_API_KEY="your-api-key-here"

    # Chat Model (免费路由器，根据分配的任务随机选择模型)
    DEFAULT_CHAT_MODEL="openrouter/openrouter/free"

    # Vision Model (免费且功能强大，可用于图像/图表分析)
    DEFAULT_VISION_MODEL="openrouter/qwen/qwen3-vl-8b-instruct"

    # Embeddings (使用 OpenAI 的成本极低，或者在 HuggingFace 上寻找替代方案)
    EMBEDDING_MODEL="openrouter/openai/text-embedding-3-small"
    ```

3.  **运行系统：**
    ```bash
    pip install -r requirements.txt
    streamlit run app.py
    ```

---

## ⚠️ 财务免责声明

> **重要提示：** Cornel-IA Tyxe 是一种**研究和教育**工具。系统提供的预测、图表和数据基于外部来源和语言模型，这些可能出错或呈现过时的信息。
>
> **请勿使用** 本软件作为做真金白银投资决策的唯一依据。交易和投资具有重大的资本损失风险。在交易之前，请务必通过官方渠道（Bloomberg，Reuters，Brokers）核实数据。本软件的创建者对因使用本软件而造成的财务损失不承担任何责任。

---
*由 EconomiaUNMSM 用 💎 开发*
