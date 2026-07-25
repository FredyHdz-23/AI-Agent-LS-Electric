import os
from pathlib import Path

env_file = Path("C:/Users/fredy/Desktop/programacion/hackaton-ls-electric/.env")
for line in env_file.read_text().splitlines():
    if "=" in line:
        k, v = line.strip().split("=", 1)
        os.environ[k.strip()] = v.strip().strip('"')

from google import genai
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

print("Modelos disponibles:")
for m in client.models.list():
    name = m.name
    if "flash" in name.lower() or "gemini" in name.lower():
        print(f"  {name}")

print("\nTest con modelo 'gemini-2.0-flash':")
try:
    resp = client.models.generate_content(
        model="gemini-2.0-flash",
        contents="Responde solo: OK",
    )
    print(f"  OK: {resp.text}")
except Exception as e:
    print(f"  FAIL: {e}")

print("\nTest con modelo 'gemini-1.5-flash':")
try:
    resp = client.models.generate_content(
        model="gemini-1.5-flash",
        contents="Responde solo: OK",
    )
    print(f"  OK: {resp.text}")
except Exception as e:
    print(f"  FAIL: {e}")

print("\nTest con modelo 'gemini-1.5-pro':")
try:
    resp = client.models.generate_content(
        model="gemini-1.5-pro",
        contents="Responde solo: OK",
    )
    print(f"  OK: {resp.text}")
except Exception as e:
    print(f"  FAIL: {e}")
