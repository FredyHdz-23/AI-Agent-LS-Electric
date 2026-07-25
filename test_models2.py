import os
from pathlib import Path

env_file = Path("C:/Users/fredy/Desktop/programacion/hackaton-ls-electric/.env")
for line in env_file.read_text().splitlines():
    if "=" in line:
        k, v = line.strip().split("=", 1)
        os.environ[k.strip()] = v.strip().strip('"')

from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# Probar cada modelo
models_to_test = ["gemini-2.5-flash", "gemini-2.0-flash-lite", "gemini-2.0-flash"]

for model in models_to_test:
    print(f"\nProbando {model}...")
    try:
        resp = client.models.generate_content(
            model=model,
            contents="Responde solo: OK",
        )
        print(f"  OK: {resp.text}")
    except Exception as e:
        print(f"  FAIL: {str(e)[:100]}")
