import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from pathlib import Path

ROOT = Path("C:/Users/fredy/Desktop/programacion/hackaton-ls-electric")
env_file = ROOT / ".env"
for line in env_file.read_text().splitlines():
    if "=" in line:
        k, v = line.strip().split("=", 1)
        os.environ[k.strip()] = v.strip().strip('"')

sys.path.insert(0, str(ROOT))

from engine.agent import LSCopilot

print("=== TEST COMPLETO ===\n")

copilot = LSCopilot()

tests = [
    "Tengo un iG5A con código OCT",
    "¿Qué reemplazo hay para iG5A 5.5kW?",
    "Necesito un variador para bomba de agua",
    "¿Qué es la vida?",
    "Cuéntame un chiste",
    "Compara S100 vs H100",
    "Error NTC en motor",
]

for query in tests:
    print(f"\n{'='*50}")
    print(f"PREGUNTA: {query}")
    print(f"{'='*50}")

    result = copilot.query(query)

    print(f"\nRESPUESTA:")
    lines = result["response"].split("\n")
    for line in lines[:10]:
        print(f"  {line}")
    if len(lines) > 10:
        print(f"  ... ({len(lines)-10} líneas más)")

    print(f"\nTools: {result['tools_used']}")
    print(f"Confianza: {result['confidence']}%")

    copilot.reset()

print("\n=== TESTS COMPLETADOS ===")
