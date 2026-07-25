import os
from pathlib import Path

env_file = Path("C:/Users/fredy/Desktop/programacion/hackaton-ls-electric/.env")
for line in env_file.read_text().splitlines():
    if "=" in line:
        k, v = line.strip().split("=", 1)
        os.environ[k.strip()] = v.strip().strip('"')

from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

models = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-3-pro-preview",
]

for model in models:
    print(f"\nProbando {model}...")
    try:
        resp = client.models.generate_content(
            model=model,
            contents="Responde solo: OK",
        )
        print(f"  OK: {resp.text}")
    except Exception as e:
        print(f"  FAIL: {str(e)[:120]}")
