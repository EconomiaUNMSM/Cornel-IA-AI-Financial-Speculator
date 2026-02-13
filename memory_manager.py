import os
import uuid
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import lancedb
import pandas as pd
from litellm import completion, embedding
from config import USERS_DIR, MAX_VECTOR_RESULTS, DEFAULT_MODEL, OPENROUTER_API_KEY, EMBEDDING_MODEL

class ModernMemoryManager:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.user_dir = os.path.join(USERS_DIR, user_id)
        os.makedirs(self.user_dir, exist_ok=True)

        # Base de datos LanceDB (Serverless, ultra-rápida)
        self.lancedb_path = os.path.join(self.user_dir, "lancedb_data")
        self._init_lancedb()

    def _init_lancedb(self):
        """Inicializa LanceDB y la tabla de memorias."""
        try:
            self.db = lancedb.connect(self.lancedb_path)
            
            # Si no existe la tabla de memorias, la creamos con un esquema inicial
            if "memories" not in self.db.table_names():
                # Creamos un ejemplo vacío para definir el esquema
                # text-embedding-3-small usa 1536 dimensiones
                data = [{
                    "vector": [0.0] * 1536, 
                    "text": "init",
                    "category": "system",
                    "importance": 0,
                    "timestamp": datetime.now().isoformat()
                }]
                self.table = self.db.create_table("memories", data=data)
            else:
                self.table = self.db.open_table("memories")
        except Exception as e:
            print(f"Error inicializando LanceDB: {e}")
            self.table = None

    def _get_embedding(self, text: str) -> List[float]:
        """Obtiene el embedding de un texto usando LiteLLM."""
        try:
            response = embedding(
                model=EMBEDDING_MODEL,
                input=[text],
                api_key=OPENROUTER_API_KEY
            )
            return response.data[0]['embedding']
        except Exception as e:
            print(f"Error generando embedding: {e}")
            return [0.0] * 1536 # text-embedding-3-small usa 1536 dims

    def save_vector_memory(self, text: str, metadata: Optional[Dict] = None):
        """Guarda una memoria en LanceDB."""
        if self.table is None: return ""
        
        try:
            vec = self._get_embedding(text)
            new_data = [{
                "vector": vec,
                "text": text,
                "category": metadata.get("category", "general"),
                "importance": metadata.get("importance", 1),
                "timestamp": datetime.now().isoformat()
            }]
            self.table.add(new_data)
            return "SUCCESS"
        except Exception as e:
            print(f"Error guardando en LanceDB: {e}")
            return ""

    def search_vector_memory(self, query: str, k: int = MAX_VECTOR_RESULTS) -> List[str]:
        """Busca memorias similares usando búsqueda vectorial en LanceDB."""
        if self.table is None: return []
        
        try:
            query_vec = self._get_embedding(query)
            # LanceDB hace la búsqueda vectorial y retorna un DataFrame
            results = self.table.search(query_vec).limit(k).to_list()
            
            # Filtramos el registro de 'init' y extraemos el texto
            memories = [r['text'] for r in results if r['text'] != "init"]
            return memories
        except Exception as e:
            print(f"Error buscando en LanceDB: {e}")
            return []

    def extract_and_store_memories(self, user_message: str):
        """Analiza si hay algo relevante para recordar y lo guarda."""
        try:
            prompt = f"""Analiza el mensaje del usuario y extrae información personal o técnica importante 
            que deba recordarse para el futuro (trading, preferencias, datos demográficos).
            
            Mensaje: "{user_message}"
            
            Responde ÚNICAMENTE con un objeto JSON válido, sin texto adicional:
            {{"should_record": true, "content": "resumen breve", "category": "personal", "importance": 3}}"""

            response = completion(
                model=DEFAULT_MODEL,
                messages=[{"role": "user", "content": prompt}],
                api_key=OPENROUTER_API_KEY
            )

            raw_content = response.choices[0].message.content.strip()
            
            # Limpieza robusta: extraer JSON de la respuesta
            # Algunos modelos envuelven en ```json ... ``` o agregan texto extra
            import re
            json_match = re.search(r'\{[^{}]*\}', raw_content, re.DOTALL)
            if not json_match:
                return False
            
            data = json.loads(json_match.group())
            
            if data.get("should_record") and data.get("importance", 0) >= 2:
                self.save_vector_memory(
                    data["content"],
                    {
                        "category": data.get("category", "general"),
                        "importance": data.get("importance", 3)
                    }
                )
                return True
            return False
        except Exception as e:
            print(f"Error extracción memoria: {e}")
            return False

    # --- GESTIÓN DE CHATS (JSON Tradicional) ---
    def get_user_chats(self):
        try:
            path = os.path.join(self.user_dir, "chats_meta.json")
            if not os.path.exists(path): return []
            with open(path, 'r', encoding='utf-8') as f:
                return sorted(json.load(f), key=lambda x: x['updated_at'], reverse=True)
        except: return []

    def _save_chats_meta(self, data):
        with open(os.path.join(self.user_dir, "chats_meta.json"), 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def create_new_chat(self, first_msg: str = ""):
        chat_id = str(uuid.uuid4())
        title = self._generate_title(first_msg) if first_msg else "Nuevo Chat"
        new_chat = {
            "chat_id": chat_id,
            "title": title,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        chats = self.get_user_chats()
        chats.append(new_chat)
        self._save_chats_meta(chats)
        return chat_id

    def update_chat_metadata(self, chat_id, title=None):
        chats = self.get_user_chats()
        for c in chats:
            if c['chat_id'] == chat_id:
                if title: c['title'] = title
                c['updated_at'] = datetime.now().isoformat()
        self._save_chats_meta(chats)

    def get_chat_info(self, chat_id):
        for c in self.get_user_chats():
            if c['chat_id'] == chat_id: return c
        return None

    def delete_chat(self, chat_id):
        chats = [c for c in self.get_user_chats() if c['chat_id'] != chat_id]
        self._save_chats_meta(chats)
        return True

    def _generate_title(self, text):
        try:
            res = completion(
                model=DEFAULT_MODEL,
                messages=[{"role": "user", "content": f"Resume en 3 palabras: {text}"}],
                api_key=OPENROUTER_API_KEY
            )
            return res.choices[0].message.content.strip()
        except: return text[:20]

class UserManager:
    @staticmethod
    def get_users():
        if not os.path.exists(USERS_DIR): return []
        return [d for d in os.listdir(USERS_DIR) if os.path.isdir(os.path.join(USERS_DIR, d))]
    
    @staticmethod
    def create_user(user_id):
        os.makedirs(os.path.join(USERS_DIR, user_id), exist_ok=True)
        return True

    @staticmethod
    def delete_user(user_id):
        """Elimina permanentemente el directorio del usuario y todos sus datos."""
        user_path = os.path.join(USERS_DIR, user_id)
        if os.path.exists(user_path):
            import shutil
            shutil.rmtree(user_path)
            return True
        return False
