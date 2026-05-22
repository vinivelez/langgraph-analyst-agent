import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

# ---------------------------------------------------------
# 1. TUS HERRAMIENTAS REALES
# ---------------------------------------------------------
def obtener_clima_falso(ciudad, unidad="celsius"):
    print(f"\n[🛠️ Ejecutando] Consultando clima para {ciudad}...")
    if ciudad.lower() == "quito":
        return f"15 grados {unidad}, lluvia ligera."
    return f"22 grados {unidad}, soleado."

def calculadora(operacion):
    print(f"\n[🛠️ Ejecutando] Calculando: {operacion}...")
    try:
        # Precaución: eval() es peligroso en producción, pero ideal para este ejercicio
        return str(eval(operacion))
    except Exception as e:
        return f"Error en el cálculo: {e}"

# Diccionario mágico: Conecta el nombre en texto con la función real en Python
herramientas_python = {
    "obtener_clima": obtener_clima_falso,
    "calculadora": calculadora
}

# ---------------------------------------------------------
# 2. EL CATÁLOGO JSON
# ---------------------------------------------------------
mis_herramientas = [
    {
        "name": "obtener_clima",
        "description": "Obtiene el clima actual para una ciudad.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ciudad": {"type": "string"},
                "unidad": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["ciudad"]
        }
    },
    {
        "name": "calculadora",
        "description": "Evalúa una expresión matemática simple en Python (ej. '2 + 2', '15 * 3.14').",
        "input_schema": {
            "type": "object",
            "properties": {
                "operacion": {"type": "string"}
            },
            "required": ["operacion"]
        }
    }
]

# ---------------------------------------------------------
# 3. EL NÚCLEO: EL BUCLE REACT DINÁMICO
# ---------------------------------------------------------
def ejecutar_agente(prompt_usuario):
    print(f"\nUsuario: {prompt_usuario}")
    
    # El historial de mensajes es la 'memoria a corto plazo' del agente
    mensajes = [{"role": "user", "content": prompt_usuario}]
    
    # Aquí empieza la autonomía
    while True:
        respuesta = client.messages.create(
            model="claude-haiku-4-5-20251001", # <--- Tu modelo exacto
            max_tokens=1024,
            tools=mis_herramientas,
            messages=mensajes
        )
        
        # Guardamos lo que dijo/hizo Claude en la memoria
        mensajes.append({"role": "assistant", "content": respuesta.content})
        
        # CONDICIÓN A: Claude quiere usar una o más herramientas
        if respuesta.stop_reason == "tool_use":
            tool_results = []
            
            # Recorremos todo lo que Claude nos pidió hacer
            for bloque in respuesta.content:
                if bloque.type == "tool_use":
                    nombre = bloque.name
                    argumentos = bloque.input
                    
                    # Ejecutamos la función de Python correspondiente
                    if nombre in herramientas_python:
                        resultado_real = herramientas_python[nombre](**argumentos)
                        
                        # Empaquetamos el resultado como Claude lo espera
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": bloque.id,
                            "content": str(resultado_real)
                        })
            
            # Devolvemos todos los resultados a la memoria y el bucle VUELVE A INICIAR
            mensajes.append({"role": "user", "content": tool_results})
            
        # CONDICIÓN B: Claude terminó de pensar y tiene la respuesta final
        elif respuesta.stop_reason == "end_turn":
            respuesta_final = next(
                (bloque.text for bloque in respuesta.content if bloque.type == "text"), 
                "Proceso completado sin texto final."
            )
            print(f"\nClaude Final: {respuesta_final}\n")
            break # Rompemos el bucle infinito

# ---------------------------------------------------------
# PRUEBA DE ESTRÉS (Multi-Step Reasoning)
# ---------------------------------------------------------
# Esta pregunta obliga al agente a ejecutar una herramienta, esperar el resultado, 
# y usar ese resultado como variable para ejecutar la segunda herramienta.
ejecutar_agente("¿Cuál es el clima en Quito hoy? Extrae el número de la temperatura, y multiplícalo por 3.14 usando la calculadora.")