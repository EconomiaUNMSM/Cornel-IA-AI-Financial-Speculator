import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio
import json
from datetime import datetime
from memory_manager import ModernMemoryManager, UserManager
from chatbot import ChatbotManager
from utils import (
    format_timestamp,
    truncate_text,
    validate_user_id,
    get_memory_category_icon
)
from config import PAGE_TITLE, PAGE_ICON
from prompts import EXAMPLE_PROMPTS

# Configuración de la página
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS CUSTOM: GLASSMORPHISM & PREMIUM DARK ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=JetBrains+Mono:wght@400;700&display=swap');
    
    :root {
        --glass-bg: rgba(255, 255, 255, 0.05);
        --glass-border: rgba(255, 255, 255, 0.1);
        --accent-color: #00f2ff;
        --accent-glow: rgba(0, 242, 255, 0.3);
    }

    .stApp {
        background: radial-gradient(circle at 50% 50%, #0d1117 0%, #010409 100%);
        font-family: 'Inter', sans-serif;
    }

    .stChatMessage {
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        border-radius: 15px;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
    }

    .stButton>button {
        background: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        box-shadow: 0 0 15px var(--accent-glow);
        transform: translateY(-2px);
    }

    /* Estilo para bloques de código y métricas */
    .stMetric {
        background: rgba(0, 0, 0, 0.2);
        padding: 15px;
        border-radius: 10px;
        border-left: 3px solid var(--accent-color);
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    if 'current_user' not in st.session_state: st.session_state.current_user = None
    if 'current_chat' not in st.session_state: st.session_state.current_chat = None
    if 'chatbot' not in st.session_state: st.session_state.chatbot = None
    if 'memory_manager' not in st.session_state: st.session_state.memory_manager = None
    if 'chat_history' not in st.session_state: st.session_state.chat_history = []
    if 'last_response_charts' not in st.session_state: st.session_state.last_response_charts = []

def user_selection_sidebar():
    st.sidebar.title("🎛️ Terminal")
    existing_users = UserManager.get_users()
    
    selected_user = st.sidebar.selectbox(
        "Cuenta Activa",
        [""] + existing_users,
        key="user_selector"
    )
    
    if selected_user and selected_user != st.session_state.current_user:
        st.session_state.clear() # Limpiar estado al cambiar de usuario
        st.session_state.current_user = selected_user
        st.session_state.chatbot = ChatbotManager.get_chatbot(selected_user)
        st.session_state.memory_manager = ModernMemoryManager(selected_user)
        st.rerun()

    with st.sidebar.expander("➕ Nueva Terminal"):
        new_user = st.text_input("ID Terminal")
        if st.button("Inicializar"):
            if new_user and validate_user_id(new_user):
                UserManager.create_user(new_user)
                st.rerun()

    # Botón de borrar usuario (Zona de Peligro)
    if st.session_state.current_user:
        with st.sidebar.expander("⚠️ Zona de Peligro"):
            if st.button("Eliminar Usuario Actual"):
                UserManager.delete_user(st.session_state.current_user)
                st.session_state.clear()
                st.rerun()

def chat_history_sidebar():
    if not st.session_state.current_user: return
    
    st.sidebar.markdown("---")
    if st.sidebar.button("✨ Nueva Sesión", width="stretch"):
        st.session_state.current_chat = None
        st.session_state.chat_history = []
        st.session_state.last_response_charts = []
        st.rerun()

    chats = st.session_state.memory_manager.get_user_chats()
    if chats:
        st.sidebar.subheader("Historial de Sesiones")
        for chat in chats:
            col1, col2 = st.sidebar.columns([0.8, 0.2])
            title = truncate_text(chat['title'], 20)
            is_active = st.session_state.current_chat == chat['chat_id']
            
            with col1:
                if st.button(f"{'🔹' if is_active else '🗨️'} {title}", key=f"chat_{chat['chat_id']}", width="stretch"):
                    st.session_state.current_chat = chat['chat_id']
                    st.session_state.chat_history = st.session_state.chatbot.get_conversation_history(chat['chat_id'])
                    st.session_state.last_response_charts = [] 
                    st.rerun()
            
            with col2:
                if st.button("🗑️", key=f"del_{chat['chat_id']}"):
                    st.session_state.memory_manager.delete_chat(chat['chat_id'])
                    st.session_state.chatbot.clear_conversation(chat['chat_id'])
                    if is_active:
                        st.session_state.current_chat = None
                        st.session_state.chat_history = []
                    st.rerun()

def process_message(user_input):
    """Maneja el envío de mensajes y asegura la persistencia del chat"""
    
    # 1. Si no hay chat activo, creamos uno
    if st.session_state.current_chat is None:
        new_id = st.session_state.memory_manager.create_new_chat(user_input)
        st.session_state.current_chat = new_id

    # 2. Obtener respuesta del chatbot
    with st.chat_message("assistant"):
        with st.spinner("Decodificando señales de mercado..."):
            response = st.session_state.chatbot.chat(user_input, st.session_state.current_chat)
            
            if response['success']:
                st.markdown(response['response'])
                
                # Guardar gráficos para que persistan hasta el próximo mensaje
                if response.get("charts"):
                    st.session_state.last_response_charts = response["charts"]
                    for i, fig in enumerate(response["charts"]):
                        st.plotly_chart(fig, width="stretch", key=f"cmd_chart_{datetime.now().timestamp()}_{i}")
                else:
                    st.session_state.last_response_charts = []
                
                # Actualizar metadatos del chat (título, mensajes, etc)
                st.session_state.memory_manager.update_chat_metadata(st.session_state.current_chat)
                
                # IMPORTANTE: Recargar historial completo de la DB para sincronizar
                st.session_state.chat_history = st.session_state.chatbot.get_conversation_history(st.session_state.current_chat)
                st.rerun()
            else:
                st.error(response['error'])

def welcome_screen():
    st.markdown(f"""
    <div style="text-align: center; margin-top: 50px;">
        <h1>{PAGE_TITLE} {PAGE_ICON}</h1>
        <p style="color: #888;">Tu Especuladora de Confianza. Selecciona un ejemplo o escribe tu consulta.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Grid de ejemplos
    cols = st.columns(3)
    for i, (cat, prompt) in enumerate(EXAMPLE_PROMPTS.items()):
        with cols[i % 3]:
            if st.button(f"**{cat}**\n\n{prompt}", key=f"ex_{i}", width="stretch"):
                # Simular input de usuario
                with st.chat_message("user"):
                    st.markdown(prompt)
                process_message(prompt)

def main():
    init_session_state()
    user_selection_sidebar()
    chat_history_sidebar()

    if not st.session_state.current_user:
        st.title(f"{PAGE_TITLE} {PAGE_ICON}")
        st.info("Conecte un User ID en la terminal lateral para comenzar el flujo de datos.")
        return

    # Header con métricas
    col1, col2, col3 = st.columns(3)
    with col1: st.metric("Status", "Online", "Stable")
    with col2: st.metric("Model", "Cornel-IA v1.0")
    with col3: st.metric("Session ID", truncate_text(st.session_state.current_chat or "Nueva", 15))

    st.markdown("---")

    # Si no hay historial, mostrar bienvenida
    if not st.session_state.chat_history:
        welcome_screen()

    # Contenedor de Chat (Historial)
    for i, msg in enumerate(st.session_state.chat_history):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Renderizar gráficos históricos
            if msg.get("chart_data"):
                try:
                    charts_json = json.loads(msg["chart_data"])
                    for j, c_json in enumerate(charts_json):
                        fig = pio.from_json(c_json)
                        st.plotly_chart(fig, width="stretch", key=f"hist_chart_{i}_{j}")
                except Exception as e:
                    st.error(f"Error cargando gráfico: {e}")

    # Input fijo abajo
    if user_input := st.chat_input("Comando de análisis..."):
        with st.chat_message("user"):
            st.markdown(user_input)
        process_message(user_input)

if __name__ == "__main__":
    main()