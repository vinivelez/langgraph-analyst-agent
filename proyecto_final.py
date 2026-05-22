import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_anthropic import ChatAnthropic
# 1. Importamos la fuente directa, ignorando LangChain
from duckduckgo_search import DDGS 

load_dotenv()

# ---------------------------------------------------------
# 1. INICIALIZAR MEMORIA RAG (Documentos internos)
# ---------------------------------------------------------
print("[Sistema] Levantando base de datos vectorial...")
try:
    loader = PyPDFLoader("documento.pdf")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    textos_divididos = text_splitter.split_documents(loader.load())
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    base_datos_vectorial = FAISS.from_documents(textos_divididos, embeddings)
    retriever = base_datos_vectorial.as_retriever(search_kwargs={"k": 3})
except Exception as e:
    print("Asegúrate de tener un 'documento.pdf' en la carpeta para que el RAG funcione.")
    exit()

# ---------------------------------------------------------
# 2. LAS 3 HERRAMIENTAS DEL AGENTE (Su arsenal)
# ---------------------------------------------------------
@tool
def buscar_documento_interno(consulta: str) -> str:
    """Busca información en los documentos internos y PDFs de la empresa."""
    print(f"\n[🔎 RAG] Consultando PDF interno: '{consulta}'")
    resultados = retriever.invoke(consulta)
    return "\n\n---\n\n".join([doc.page_content for doc in resultados])

# 2. Nueva herramienta nativa y directa
@tool
def buscar_en_internet(consulta: str) -> str:
    """Busca noticias actuales, precios de mercado o datos en tiempo real en internet."""
    print(f"\n[🌐 WEB] Buscando en internet: '{consulta}'")
    try:
        # Buscamos directamente y devolvemos los 3 primeros resultados como texto
        resultados = DDGS().text(consulta, max_results=3)
        return str(resultados)
    except Exception as e:
        return f"Error en la búsqueda web: {e}"

@tool
def calculadora_financiera(operacion: str) -> str:
    """Evalúa operaciones matemáticas para proyecciones, sumas o porcentajes."""
    print(f"\n[🧮 CALC] Calculando: {operacion}")
    try:
        return str(eval(operacion))
    except Exception as e:
        return f"Error: {e}"

# ---------------------------------------------------------
# 3. EL CEREBRO Y EL ORQUESTADOR
# ---------------------------------------------------------
llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)

herramientas_disponibles = [
    buscar_documento_interno, 
    buscar_en_internet, 
    calculadora_financiera
]

agente_analista = create_react_agent(llm, tools=herramientas_disponibles)

# ---------------------------------------------------------
# 4. LA PRUEBA DE ESTRÉS EJECUTIVA
# ---------------------------------------------------------
if __name__ == "__main__":
    print("\n=== AGENTE ANALISTA C-LEVEL INICIADO ===")
    
    prompt_complejo = """
    Actúa como un analista de estrategia. Realiza estas 3 tareas paso a paso:
    1. Busca en internet las noticias más recientes o lanzamientos de la marca de vehículos BYD en este año.
    2. Busca en nuestro documento interno de qué trata el archivo (haz un resumen de 1 línea).
    3. Si BYD lograra vender 1250 vehículos este mes y esperamos un crecimiento del 18.5% mensual, 
       ¿cuántos vehículos exactos se proyectan para el próximo mes? Usa la calculadora.
       
    Redacta tu respuesta final como un informe ejecutivo breve en Markdown.
    """
    
    print(f"\n[Instrucción]: {prompt_complejo}\n")
    print("Procesando (observa la toma de decisiones)...")
    
    entradas = {"messages": [("user", prompt_complejo)]}
    respuesta = agente_analista.invoke(entradas)
    
    print("\n" + "="*40)
    print("INFORME FINAL DEL AGENTE:")
    print("="*40)
    print(respuesta['messages'][-1].content)