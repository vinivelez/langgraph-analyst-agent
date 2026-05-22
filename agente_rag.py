import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_anthropic import ChatAnthropic

load_dotenv()

# ---------------------------------------------------------
# 1. EL MOTOR RAG: Carga, División y Vectorización
# ---------------------------------------------------------
print("[Sistema] Procesando el documento.pdf...")
try:
    loader = PyPDFLoader("documento.pdf")
    documentos = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    textos_divididos = text_splitter.split_documents(documentos)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    base_datos_vectorial = FAISS.from_documents(textos_divididos, embeddings)
    retriever = base_datos_vectorial.as_retriever(search_kwargs={"k": 3})
    
    print("[Sistema] Base de datos vectorial lista.")
except Exception as e:
    print(f"Error crítico: {e}")
    print("¿Aseguraste poner el archivo 'documento.pdf' en la carpeta?")
    exit()

# ---------------------------------------------------------
# 2. LA HERRAMIENTA PARA CLAUDE
# ---------------------------------------------------------
@tool
def buscar_en_documento(consulta: str) -> str:
    """Usa esta herramienta SIEMPRE que necesites buscar información en el documento interno."""
    print(f"\n[🔎 RAG] Claude busca en el PDF: '{consulta}'...")
    resultados = retriever.invoke(consulta)
    texto_extraido = "\n\n---\n\n".join([doc.page_content for doc in resultados])
    return texto_extraido

# ---------------------------------------------------------
# 3. ORQUESTACIÓN DEL AGENTE
# ---------------------------------------------------------
llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)
agente = create_react_agent(llm, tools=[buscar_en_documento])

# ---------------------------------------------------------
# 4. EJECUCIÓN
# ---------------------------------------------------------
if __name__ == "__main__":
    print("\n--- Inicia el Agente ---")
    pregunta = "Basado en el documento, ¿cuáles son los puntos o temas principales? Sé específico."
    print(f"Usuario: {pregunta}")
    
    entradas = {"messages": [("user", pregunta)]}
    respuesta = agente.invoke(entradas)
    
    print(f"\n🤖 Claude:\n{respuesta['messages'][-1].content}")