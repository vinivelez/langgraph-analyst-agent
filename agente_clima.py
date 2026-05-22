import os
import json
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

# ---------------------------------------------------------
# 1. TUS HERRAMIENTAS REALES (LAS "MANOS" DEL AGENTE)
# ---------------------------------------------------------
# Esta es una función normal en Python. Aquí podrías consultar
# una base de datos, una API real del clima, o crear un archivo.
def obtener_clima_falso(ciudad, unidad="celsius"):
    print(f"[Sistema] Ejecutando herramienta en Python para {ciudad}...")
    if ciudad.lower() == "quito":
        return f"15 grados {unidad}, parcialmente nublado."
    elif ciudad.lower() == "madrid":
        return f"22 grados {unidad}, soleado."
    return f"Clima desconocido para {ciudad}."

# ---------------------------------------------------------
# 2. EL CATÁLOGO JSON (EL "MANUAL" PARA CLAUDE)
# ---------------------------------------------------------
# Este esquema sigue estrictamente el formato JSON Schema.
# Le dice a Claude EXACTAMENTE cómo se llama tu herramienta y qué parámetros necesita.
mis_herramientas = [
    {
        "name": "obtener_clima",
        "description": "Obtiene el clima actual para una ciudad específica.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ciudad": {
                    "type": "string",
                    "description": "El nombre de la ciudad, por ejemplo 'Quito' o 'Madrid'."
                },
                "unidad": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "La unidad de temperatura. Si no se especifica, usa celsius."
                }
            },
            "required": ["ciudad"] # Claude sabrá que no puede llamar a esta herramienta sin este dato
        }
    }
]

# ---------------------------------------------------------
# 3. EL AGENTE EN ACCIÓN (EL BUCLE REACT)
# ---------------------------------------------------------
print("Usuario: ¿Cómo está el clima en Quito hoy?")

# Primer llamado: Le pasamos la pregunta y el catálogo de herramientas
respuesta_inicial = client.messages.create(
    model="claude-haiku-4-5-20251001", # <--- Usa el modelo que te funcionó en el paso anterior
    max_tokens=1024,
    tools=mis_herramientas, # <--- ¡Aquí le damos el catálogo!
    messages=[
        {"role": "user", "content": "¿Cómo está el clima en Quito hoy?"}
    ]
)

# Claude decide qué hacer. ¿Nos respondió con texto o nos pidió usar una herramienta?
if respuesta_inicial.stop_reason == "tool_use":
    # Extraemos la petición de Claude
    bloque_herramienta = next(bloque for bloque in respuesta_inicial.content if bloque.type == "tool_use")
    nombre_herramienta = bloque_herramienta.name
    argumentos_herramienta = bloque_herramienta.input
    
    print(f"Claude pide usar: '{nombre_herramienta}' con los argumentos: {argumentos_herramienta}")
    
    # Aquí conectamos el cerebro (Claude) con las manos (Python)
    if nombre_herramienta == "obtener_clima":
        resultado_real = obtener_clima_falso(
            ciudad=argumentos_herramienta["ciudad"], 
            unidad=argumentos_herramienta.get("unidad", "celsius")
        )
        print(f"Resultado de Python: {resultado_real}")
        
        # --- PASO CRUCIAL: Devolverle el resultado a Claude ---
        # Tenemos que enviarle el historial completo: la pregunta, su petición, y nuestro resultado.
        respuesta_final = client.messages.create(
            model="claude-haiku-4-5-20251001", # <--- Usa tu modelo
            max_tokens=1024,
            tools=mis_herramientas,
            messages=[
                {"role": "user", "content": "¿Cómo está el clima en Quito hoy?"},
                {"role": "assistant", "content": respuesta_inicial.content}, # La petición de Claude
                {
                    "role": "user", 
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": bloque_herramienta.id,
                            "content": resultado_real
                        }
                    ]
                }
            ]
        )
        print(f"\nRespuesta final de Claude: {respuesta_final.content[0].text}")

else:
    # Si Claude decidió no usar herramientas, simplemente imprimimos su texto
    print(f"Claude respondió sin herramientas: {respuesta_inicial.content[0].text}")