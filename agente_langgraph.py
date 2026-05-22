import os
from dotenv import load_dotenv
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition

# 1. Cargar variables de entorno
load_dotenv()

# ---------------------------------------------------------
# 1. DEFINICIÓN DE HERRAMIENTAS (Mucho más limpio ahora)
# ---------------------------------------------------------
@tool
def calculadora(operacion: str) -> str:
    """Evalúa una expresión matemática simple en Python (ej. '15 * 3')."""
    try:
        return str(eval(operacion))
    except Exception as e:
        return f"Error en el cálculo: {e}"

mis_herramientas = [calculadora]

# ---------------------------------------------------------
# 2. DEFINICIÓN DEL ESTADO GLOBAL
# ---------------------------------------------------------
# Esta clase mantiene la memoria estructurada de toda la conversación
class State(TypedDict):
    messages: Annotated[list, add_messages]

# ---------------------------------------------------------
# 3. CONFIGURACIÓN DEL MODELO Y NODOS
# ---------------------------------------------------------
# Inicializamos el modelo asegurando tu versión específica
llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)
# Le inyectamos ("bind") las herramientas al modelo
llm_con_herramientas = llm.bind_tools(mis_herramientas)

# Nodo A: El cerebro (Claude)
def nodo_chatbot(state: State):
    respuesta = llm_con_herramientas.invoke(state["messages"])
    return {"messages": [respuesta]}

# Nodo B: Las manos (Ejecutor de herramientas integrado de LangGraph)
nodo_herramientas = ToolNode(tools=mis_herramientas)

# ---------------------------------------------------------
# 4. ORQUESTACIÓN DEL GRAFO (El mapa de flujo)
# ---------------------------------------------------------
grafo = StateGraph(State)

# Agregamos los nodos al grafo
grafo.add_node("chatbot", nodo_chatbot)
grafo.add_node("tools", nodo_herramientas)

# Definimos el ruteo lógico
grafo.add_edge(START, "chatbot") # El flujo siempre empieza en el chatbot

# Ruteo condicional: tools_condition lee la respuesta de Claude mágicamente.
# Si Claude pide herramienta -> va al nodo 'herramientas'. Si no -> va a 'END'.
grafo.add_conditional_edges(
    "chatbot", 
    tools_condition
)

# Después de usar la herramienta, SIEMPRE regresamos al chatbot para que analice el resultado
grafo.add_edge("tools", "chatbot")

# Compilamos el grafo en un agente ejecutable
agente_empresarial = grafo.compile()

# ---------------------------------------------------------
# 5. EJECUCIÓN
# ---------------------------------------------------------
if __name__ == "__main__":
    print("\n[Sistema] Iniciando orquestador LangGraph...\n")
    
    pregunta = "¿Cuánto es 250 multiplicado por 4.5 y luego sumado a 100? Usa la calculadora paso a paso."
    entradas = {"messages": [("user", pregunta)]}
    
    # Hacemos streaming de los eventos para ver cómo el grafo salta de nodo en nodo
    for evento in agente_empresarial.stream(entradas, stream_mode="values"):
        mensaje = evento["messages"][-1]
        
        # Filtrado simple para imprimir de forma limpia en consola
        if mensaje.type == "ai" and not mensaje.tool_calls:
            print(f"🤖 Claude: {mensaje.content}")
        elif mensaje.type == "ai" and mensaje.tool_calls:
            for tool in mensaje.tool_calls:
                print(f"⚙️ Enrutando a herramienta: {tool['name']} con argumentos {tool['args']}")
        elif mensaje.type == "tool":
            print(f"✅ Resultado de herramienta: {mensaje.content}\n")