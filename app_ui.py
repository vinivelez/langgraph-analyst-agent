import os
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_anthropic import ChatAnthropic
from duckduckgo_search import DDGS 

load_dotenv()

# Configuración visual de la página
st.set_page_config(page_title="Agente Analista C-Level", page_icon="📈", layout="centered")
st.title("📈 Agente Analista Autónomo")
st.caption("Powered by Claude 3.5 Haiku + LangGraph + RAG")

# 1. CACHÉ DEL RAG: Evita que el PDF se lea de nuevo en cada clic
@st.cache_resource
def inicializar_rag():
    try:
        loader = PyPDFLoader("documento.pdf")
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        textos_divididos = text_splitter.split_documents(loader.load())
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        base_datos_vectorial = FAISS.from_documents(textos_divididos, embeddings)
        return base_datos_vectorial.as_retriever(search_kwargs={"k": 3})
    except Exception as e:
        st.error(f"Error cargando documento.pdf: {e}")
        return None

retriever = inicializar_rag()

# 2. DEFINICIÓN DE HERRAMIENTAS
@tool
def buscar_documento_interno(consulta: str) -> str:
    """Busca información en los documentos internos y PDFs de la empresa."""
    if not retriever: return "Base de datos inactiva."
    resultados = retriever.invoke(consulta)
    return "\n\n---\n\n".join([doc.page_content for doc in resultados])

@tool
def buscar_en_internet(consulta: str) -> str:
    """Busca noticias actuales, precios de mercado o datos en internet."""
    try:
        return str(DDGS().text(consulta, max_results=3))
    except Exception as e:
        return f"Error web: {e}"

@tool
def calculadora_financiera(operacion: str) -> str:
    """Evalúa operaciones matemáticas para proyecciones."""
    try:
        return str(eval(operacion))
    except Exception as e:
        return f"Error: {e}"

# 3. ORQUESTADOR (Iniciado solo una vez por sesión)
@st.cache_resource
def inicializar_agente():
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)
    herramientas = [buscar_documento_interno, buscar_en_internet, calculadora_financiera]
    return create_react_agent(llm, tools=herramientas)

agente_analista = inicializar_agente()

# 4. INTERFAZ DE CHAT (Memoria Visual)
if "mensajes_ui" not in st.session_state:
    st.session_state.mensajes_ui = []

# Dibujar historial
for msg in st.session_state.mensajes_ui:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Capturar nuevo input
if prompt := st.chat_input("Ej: Proyecta las ventas de BYD si suben un 15% y resume nuestro PDF interno..."):
    # Mostrar mensaje del usuario
    st.session_state.mensajes_ui.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Procesar con el Agente
    with st.chat_message("assistant"):
        with st.spinner("🧠 Analizando, buscando y calculando..."):
            entradas = {"messages": [("user", prompt)]}
            respuesta = agente_analista.invoke(entradas)
            respuesta_texto = respuesta['messages'][-1].content
            st.markdown(respuesta_texto)
    
    # Guardar respuesta del asistente
    st.session_state.mensajes_ui.append({"role": "assistant", "content": respuesta_texto})