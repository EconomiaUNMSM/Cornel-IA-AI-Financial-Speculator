import os
import sqlite3
import json
from datetime import datetime
from litellm import completion
from memory_manager import ModernMemoryManager
from prompts import SYSTEM_PROMPT
from config import DEFAULT_MODEL, OPENROUTER_API_KEY, DEFAULT_TEMPERATURE

# Importación de herramientas
from tools.market_db import check_data_status, query_market_db, generate_forecast_chart
from tools.technical_plotting import generate_candlestick_chart
from tools.forecast import (
    forecast_currency_index_bonds,
    forecast_crypto,
    forecast_commodities,
    forecast_indicators
)
from tools.news import extraer_noticias_finance
from tools.upside import obtener_upside_analistas
from tools.options import leer_expectativas_opciones
from tools.technical import obtener_analisis_tecnico
from tools.vision import vision_individual_analyst

class ModernChatbot:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.memory_manager = ModernMemoryManager(user_id)
        self.api_key = OPENROUTER_API_KEY
        
        # Base de datos local para historial de mensajes (reemplaza a LangGraph)
        self.db_path = os.path.join(self.memory_manager.user_dir, "chat_history.db")
        self._init_db()

        self.system_prompt = SYSTEM_PROMPT

    def _init_db(self):
        """Inicializa la base de datos de historial local."""
        print(f"DEBUG: Initializing DB at {self.db_path}")
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    chat_id TEXT,
                    role TEXT,
                    content TEXT,
                    timestamp TEXT
                )
            ''')
            # Migración: Añadir columna chart_data si no existe
            try:
                cursor.execute("ALTER TABLE messages ADD COLUMN chart_data TEXT")
                print("Columna 'chart_data' añadida a la tabla messages.")
            except sqlite3.OperationalError:
                # La columna ya existe
                pass
                
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error initializing DB: {e}")

    def _save_message(self, chat_id: str, role: str, content: str, charts=None):
        chart_str = None
        if charts:
            # Serializar lista de figuras a JSON
            try:
                # fig.to_json() devuelve un string JSON completo para cada figura
                chart_str = json.dumps([fig.to_json() for fig in charts]) 
            except Exception as e:
                print(f"Error serializando charts: {e}")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (chat_id, role, content, timestamp, chart_data) VALUES (?, ?, ?, ?, ?)",
            (chat_id, role, content, datetime.now().isoformat(), chart_str)
        )
        conn.commit()
        conn.close()

    def get_conversation_history(self, chat_id: str, limit: int = 20):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content, timestamp, chart_data FROM messages WHERE chat_id = ? ORDER BY timestamp ASC",
            (chat_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for role, content, timestamp, chart_data in rows:
            history.append({
                "role": role,
                "content": content,
                "timestamp": timestamp,
                "chart_data": chart_data # JSON string, debe ser parseado por el frontend
            })
        return history

    def _get_tools_definition(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_current_datetime",
                    "description": "Obtiene la fecha y hora actual del sistema. Útil para verificar si el mercado está abierto o calcular vencimientos.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_market_data",
                    "description": "Verifica si existen datos recientes en la BD local para una categoría y región.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "category": {"type": "string", "enum": ["currency", "stock-market", "government-bond-10y", "crypto", "commodity", "gdp-growth-rate", "interest-rate", "inflation-rate", "unemployment-rate"]},
                            "region": {"type": "string", "description": "Si commodity -> [Energy, Metals, Agricultural, Industrial]. Si crypto -> [Crypto]. Si bonds/currency/stock -> [America, Europe, Asia]."}
                        },
                        "required": ["category", "region"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_forecast_db",
                    "description": "Descarga datos frescos de la web y actualiza la BD local. Usar SOLO si check_market_data devuelve 'OUTDATED' o 'EMPTY'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string", 
                                "enum": ["currency", "stock-market", "government-bond-10y", "crypto", "commodity", "gdp-growth-rate", "interest-rate", "inflation-rate", "unemployment-rate"]
                            },
                            "region": {
                                "type": "string", 
                                "description": "ESPECIFICO POR CATEGORIA:\n- commodity: [Energy, Metals, Agricultural, Livestock, Industrial]\n- crypto: [Crypto]\n- currency/stock/bonds: [America, Europe, Asia, Australia, Africa]\n- indicators: [America, Europe, Asia]"
                            }
                        },
                        "required": ["category", "region"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "query_market_db",
                    "description": "Ejecuta consulta SQL de solo lectura. OPCIONAL: Incluir 'category' y 'region' si se desea generar un GRÁFICO asociado.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "sql_query": {
                                "type": "string", 
                                "description": "Consulta SQL sobre tabla 'market_forecasts'. SCHEMA: asset_name (TEXT), category (TEXT), region (TEXT), current_price (REAL), qX_forecast (REAL), sentiment_signal (INT), last_updated (TIMESTAMP). EJEMPLO: SELECT * FROM market_forecasts WHERE asset_name='Gold'"
                            },
                            "category": {"type": "string", "description": "Opcional: Para generar gráfico (ej: commodity)"},
                            "region": {"type": "string", "description": "Opcional: Para generar gráfico (ej: Metals)"}
                        },
                        "required": ["sql_query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "obtener_analisis_tecnico",
                    "description": "Calcula indicadores técnicos (RSI, SMA, Bollinger) para un ticker.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticker": {"type": "string", "description": "Ticker del activo (ej: AAPL)"}
                        },
                        "required": ["ticker"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analizar_vision_grafico",
                    "description": "Analiza visualmente el gráfico de velas de un activo usando IA de visión.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticker": {"type": "string", "description": "Ticker del activo"}
                        },
                        "required": ["ticker"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "leer_expectativas_opciones",
                    "description": "Obtiene probabilidades de mercado y rangos esperados (1SD/2SD) vía opciones.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticker": {"type": "string"},
                            "dias": {"type": "integer", "default": 30}
                        },
                        "required": ["ticker"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "obtener_upside_analistas",
                    "description": "Obtiene el precio objetivo promedio y recomendación de analistas de Wall Street.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "simbolo": {"type": "string", "description": "Ticker de la acción"}
                        },
                        "required": ["simbolo"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "extraer_noticias_finance",
                    "description": "Extrae noticias financieras recientes de Yahoo Finance para un ticker.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "simbolo": {"type": "string"},
                            "max_articulos": {"type": "integer", "default": 3}
                        },
                    "required": ["simbolo"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "plot_technical_chart",
                    "description": "Genera gráfico de VELAS interactivo con SMA. Usar CUANDO el usuario pida 'ver gráfico', 'plotear', o analizar visualmente el precio. NO usar si solo piden valor.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticker": {"type": "string", "description": "Ticker del activo (ej: NVDA)"},
                            "period": {"type": "string", "enum": ["1mo", "3mo", "6mo", "1y", "2y"], "default": "6mo"}
                        },
                        "required": ["ticker"]
                    }
                }
            }
        ]

    def _execute_tool(self, name, args):
        if name == "get_current_datetime":
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif name == "check_market_data":
            return check_data_status(**args)
        elif name == "update_forecast_db":
            # Mapper para dirigir al scrapper correcto
            cat = args.get("category")
            reg = args.get("region")
            
            if cat in ["currency", "stock-market", "government-bond-10y"]:
                return forecast_currency_index_bonds(type=cat, region=reg)
            elif cat == "crypto":
                return forecast_crypto(market=reg)
            elif cat == "commodity":
                return forecast_commodities(market=reg)
            else: # Indicadores
                return forecast_indicators(indicator=cat, region=reg)

        elif name == "query_market_db":
            # Defensa: si el LLM envía category/region en vez de sql_query,
            # construimos la consulta SQL automáticamente
            if "sql_query" in args:
                return query_market_db(args["sql_query"])
            elif "category" in args or "region" in args:
                cat = args.get("category", "")
                reg = args.get("region", "")
                auto_sql = f"SELECT * FROM market_forecasts WHERE category='{cat}' AND region='{reg}' LIMIT 20"
                return query_market_db(auto_sql)
            else:
                return "Error: Se requiere 'sql_query' o 'category'+'region'."
        elif name == "obtener_analisis_tecnico":
            return obtener_analisis_tecnico(**args)
        elif name == "analizar_vision_grafico":
            return vision_individual_analyst(**args)
        elif name == "leer_expectativas_opciones":
            return leer_expectativas_opciones(**args)
        elif name == "obtener_upside_analistas":
            return obtener_upside_analistas(**args)
        elif name == "extraer_noticias_finance":
            return extraer_noticias_finance(**args)
        elif name == "plot_technical_chart":
            return f"Gráfico técnico generado para {args.get('ticker')}."
        return f"Error: Herramienta {name} no encontrada."

    def chat(self, user_message: str, chat_id: str = "default"):
        try:
            # Recuperar historial
            history = self.get_conversation_history(chat_id)
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Buscar memorias relevantes para inyectar al sistema
            relevant_memories = self.memory_manager.search_vector_memory(user_message)
            if relevant_memories:
                memory_context = "\nInformación que recuerdas del usuario:\n" + "\n".join([f"- {m}" for m in relevant_memories])
                messages[0]["content"] += memory_context

            for msg in history:
                messages.append({"role": msg["role"], "content": msg["content"]})
            
            messages.append({"role": "user", "content": user_message})

            # Guardar mensaje del usuario
            self._save_message(chat_id, "user", user_message)

            # Llamada a LiteLLM con soporte de herramientas
            # BUCLE AGENTICO: permite múltiples rondas de herramientas
            MAX_TOOL_ROUNDS = 5
            tools_definition = self._get_tools_definition()
            final_content = None
            extracted_charts = []  # Lista para guardar objetos Plotly

            for round_num in range(MAX_TOOL_ROUNDS):
                response = completion(
                    model=DEFAULT_MODEL,
                    messages=messages,
                    tools=tools_definition,
                    tool_choice="auto",
                    api_key=self.api_key,
                    temperature=DEFAULT_TEMPERATURE,
                    max_tokens=4096
                )

                response_message = response.choices[0].message
                tool_calls = getattr(response_message, "tool_calls", None)

                if not tool_calls:
                    content = response_message.content or ""
                    
                    # INTERCEPTOR: Solo detectar patrones con underscore (todas las tools tienen _)
                    import re
                    text_tool_match = re.search(
                        r'\b(\w+_\w+)\s*\((.*?)\)', 
                        content.replace('\n', ' ')
                    )
                    
                    # Lista de nombres de herramientas conocidas
                    known_tools = [
                        "check_market_data", "update_forecast_db", "query_market_db",
                        "obtener_analisis_tecnico", "analizar_vision_grafico",
                        "leer_expectativas_opciones", "obtener_upside_analistas",
                        "extraer_noticias_finance", "get_current_datetime",
                        "plot_technical_chart"
                    ]
                    
                    if text_tool_match:
                        func_name = text_tool_match.group(1)
                        
                        if func_name in known_tools:
                            # Caso 1: Herramienta conocida escrita como texto
                            raw_args = text_tool_match.group(2)
                            parsed_args = {}
                            # Regex robusto para capturar argumentos con comillas simples O dobles
                            # Grupo 1: nombre argumento
                            # Grupo 2: valor en comillas dobles
                            # Grupo 3: valor en comillas simples
                            for arg_match in re.finditer(r'(\w+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', raw_args):
                                val = arg_match.group(2) if arg_match.group(2) is not None else arg_match.group(3)
                                parsed_args[arg_match.group(1)] = val
                            
                            print(f"[INTERCEPTOR] LLM escribió texto en vez de tool_call. Ejecutando: {func_name}({parsed_args})")
                            tool_result = self._execute_tool(func_name, parsed_args)
                            print(f"[INTERCEPTOR RESULT]: {str(tool_result)[:200]}...")
                            
                            messages.append({"role": "assistant", "content": content})
                            messages.append({"role": "user", "content": f"Resultado de {func_name}: {str(tool_result)[:2000]}. Ahora analiza estos datos y dame tu informe completo."})
                            
                            if func_name in ["update_forecast_db", "query_market_db"]:
                                cat = parsed_args.get("category")
                                reg = parsed_args.get("region")
                                if cat and reg:
                                    fig = generate_forecast_chart(cat, reg)
                                    if fig: extracted_charts.append(fig)
                            elif func_name == "plot_technical_chart":
                                ticker = parsed_args.get("ticker")
                                period = parsed_args.get("period", "6mo")
                                if ticker:
                                    fig = generate_candlestick_chart(ticker, period)
                                    if fig: extracted_charts.append(fig)

                            
                            continue
                        
                        else:
                            # Caso 2: Herramienta desconocida/alucinada
                            print(f"[INTERCEPTOR] LLM intentó usar herramienta inexistente: {func_name}")
                            messages.append({"role": "assistant", "content": content})
                            messages.append({"role": "user", "content": f"Error: La herramienta '{func_name}' no existe. Usa solo las herramientas disponibles (ej: obtener_upside_analistas)."})
                            continue 
                    
                    # Si no parece herramienta, es respuesta final
                    final_content = content
                    break

                # Ejecutar todas las herramientas de esta ronda
                messages.append(response_message)
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"[TOOL Round {round_num+1}] Ejecutando: {function_name}({function_args})")
                    tool_result = self._execute_tool(function_name, function_args)
                    print(f"[RESULT Round {round_num+1}]: {str(tool_result)[:200]}...") # Nueva línea de logging
                    
                    # LOGICA DE GRÁFICOS: Si se actualizó o consultó forecast, intentamos generar gráfico
                    if function_name in ["update_forecast_db", "query_market_db"]:
                        cat = function_args.get("category")
                        reg = function_args.get("region")
                        
                        # Fallback: Extraer de SQL si no vino en args
                        specific_asset = None
                        if "sql_query" in function_args:
                            import re
                            sql = function_args["sql_query"]
                            # Buscar category='X' o category = 'X'
                            cat_match = re.search(r"category\s*=\s*['\"]([^'\"]+)['\"]", sql, re.IGNORECASE)
                            reg_match = re.search(r"region\s*=\s*['\"]([^'\"]+)['\"]", sql, re.IGNORECASE)
                            # Buscar asset_name para filtrar el gráfico
                            asset_match = re.search(r"asset_name\s*=\s*['\"]([^'\"]+)['\"]", sql, re.IGNORECASE)
                            
                            if not cat and cat_match: cat = cat_match.group(1)
                            if not reg and reg_match: reg = reg_match.group(1)
                            if asset_match: specific_asset = asset_match.group(1)

                        if cat and reg:
                            # Pasamos el activo específico para limpiar el gráfico
                            fig = generate_forecast_chart(cat, reg, specific_asset=specific_asset)
                            if fig: extracted_charts.append(fig)
                    
                    elif function_name == "plot_technical_chart":
                        ticker = function_args.get("ticker")
                        period = function_args.get("period", "6mo")
                        if ticker:
                            fig = generate_candlestick_chart(ticker, period)
                            if fig: extracted_charts.append(fig)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": str(tool_result)
                    })
                # El bucle continúa → el LLM recibe los resultados y decide
                # si necesita otra herramienta o si da la respuesta final

            # Si agotó las rondas sin respuesta final, forzar una síntesis
            if final_content is None:
                # Última llamada SIN tools para forzar al LLM a generar una respuesta
                try:
                    final_response = completion(
                        model=DEFAULT_MODEL,
                        messages=messages,
                        api_key=self.api_key,
                        temperature=DEFAULT_TEMPERATURE,
                        max_tokens=4096
                    )
                    final_content = final_response.choices[0].message.content or "Análisis completado. Los datos están disponibles en la base de datos."
                except:
                    final_content = "Análisis completado tras múltiples consultas. Los datos fueron procesados exitosamente."

            # Guardar respuesta del asistente CON GRÁFICOS
            self._save_message(chat_id, "assistant", final_content, charts=extracted_charts)
            
            # Extraer y guardar memorias de forma asíncrona (simulada aquí)
            self.memory_manager.extract_and_store_memories(user_message)

            return {
                "success": True,
                "response": final_content,
                "error": None,
                "memories_used": len(relevant_memories),
                "context_optimized": True,
                "charts": extracted_charts
            }

        except Exception as e:
            print(f"Error en chat: {e}")
            return {
                "success": False,
                "response": None,
                "error": str(e),
                "memories_used": 0,
                "context_optimized": False
            }

    def clear_conversation(self, chat_id: str = "default") -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
            conn.commit()
            conn.close()
            return True
        except:
            return False

    def delete_chat_from_langgraph(self, chat_id: str) -> bool:
        # Mantenemos el nombre por compatibilidad con app.py, pero limpia nuestra DB local
        return self.clear_conversation(chat_id)

class ChatbotManager:
    _instances = {}

    @classmethod
    def get_chatbot(cls, user_id):
        if user_id not in cls._instances:
            cls._instances[user_id] = ModernChatbot(user_id)
        return cls._instances[user_id]
    
    @classmethod
    def remove_chatbot(cls, user_id):
        if user_id in cls._instances:
            del cls._instances[user_id]

    @classmethod
    def clear_all(cls):
        cls._instances.clear()