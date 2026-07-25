"""
LS Copilot — App Streamlit
"""
import os
import sys
from pathlib import Path

# Cargar .env manualmente desde la raíz del proyecto
ROOT = Path(__file__).parent.parent
env_file = ROOT / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip().strip("'\"")

sys.path.insert(0, str(ROOT))

import streamlit as st
from engine.agent import LSCopilot

st.set_page_config(page_title="LS Copilot", page_icon="⚡", layout="wide")

st.markdown("""
<style>
    .stApp { background: #0e1117; }
    .block-container { max-width: 900px; }
</style>
""", unsafe_allow_html=True)

# === HEADER ===
st.markdown("# ⚡ LS Copilot")
st.caption("Asistente Técnico — Variadores de Frecuencia LS Electric")

# === SIDEBAR ===
with st.sidebar:
    st.markdown("## Configuración")

    # API Key
    api_key = os.environ.get("GEMINI_API_KEY", "")

    if not api_key:
        api_key = st.text_input("🔑 API Key de Gemini", type="password")
        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key
        else:
            st.info("Obtén tu key en https://aistudio.google.com/apikey")
            st.stop()
    else:
        st.success("API Key cargada")

    st.markdown("---")
    st.markdown("### Consultas de ejemplo")
    ejemplos = [
        "Tengo un iG5A con código OCT",
        "¿Qué reemplazo hay para iG5A 5.5kW?",
        "Necesito un variador para bomba de agua",
        "Mi variador marca ETH y no conecta al PLC",
        "Compara S100 vs H100 para HVAC",
        "Error NTC en motor",
    ]
    for ej in ejemplos:
        if st.button(ej, key=f"ej_{ej[:25]}"):
            st.session_state["query_pendiente"] = ej

    st.markdown("---")
    if st.button("Limpiar chat"):
        st.session_state.pop("mensajes", None)
        st.session_state.pop("copilot", None)
        st.rerun()

# === INICIALIZAR COPILOT ===
if "copilot" not in st.session_state:
    with st.spinner("Inicializando..."):
        try:
            st.session_state.copilot = LSCopilot(api_key=api_key)
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

copilot = st.session_state.copilot

# === INICIALIZAR MENSAJES ===
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

# === MOSTRAR HISTORIAL ===
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# === INPUT ===
query = st.chat_input("Escribe tu pregunta técnica...")
pending = st.session_state.pop("query_pendiente", None)
if pending:
    query = pending

if query:
    # Mostrar mensaje del usuario
    st.session_state.mensajes.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # Generar respuesta
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            result = copilot.query(query)
        st.markdown(result["response"])

    # Guardar respuesta
    st.session_state.mensajes.append({
        "role": "assistant",
        "content": result["response"],
    })
