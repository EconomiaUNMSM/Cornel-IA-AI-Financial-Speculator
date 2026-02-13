import os
from dotenv import load_dotenv
#openrouter/meta-llama/llama-4-maverick
# Cargar variables de entorno
load_dotenv()

# Configuración de directorios
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) 
DATA_DIR = os.path.join(BASE_DIR, "data") 
USERS_DIR = os.path.join(BASE_DIR, "users")

# Crear directorios si no existen
os.makedirs(DATA_DIR, exist_ok=True)  
os.makedirs(USERS_DIR, exist_ok=True)

# Configuracion de OpenRouter
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# Configuracion de la interfaz
PAGE_TITLE = "Cornel-IA Tyxe: AI Financial Speculator"
PAGE_ICON = "💎"

# Modelos
# Se pueden sobreescribir con variables de entorno
DEFAULT_MODEL = os.getenv("DEFAULT_CHAT_MODEL", "openrouter/openrouter/free") # Precaución por selección aleatoria de modelos aptos para tu tarea encomendada.
VISION_MODEL = os.getenv("DEFAULT_VISION_MODEL", "openrouter/qwen/qwen3-vl-8b-instruct")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "google/gemini-embedding-001")
DEFAULT_TEMPERATURE = 0.3 

# Configuracion de memoria
MAX_VECTOR_RESULTS = 3 
MEMORY_CATEGORIES = ["personal", "profesional", "preferencias", "hechos_importantes"]
