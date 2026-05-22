import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5-20251001", # <--- Usando Haiku, disponible en todos los tiers
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Hola Claude, ¿estás conectado? Responde en una sola oración."}
    ]
)

print(response.content[0].text)