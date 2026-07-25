"""
Test rápido del agente — ejecutar: python test_rapido.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent
env_file = ROOT / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip().strip("'\"")

sys.path.insert(0, str(ROOT))

from engine.agent import LSCopilot

print("=== TEST RÁPIDO LS COPILOT ===\n")

copilot = LSCopilot()

tests = [
    "Tengo un iG5A con código OCT",
    "¿Qué reemplazo hay para iG5A 5.5kW?",
    "Necesito un variador para bomba de agua",
    "¿Qué es la vida?",
    "Cuéntame un chiste",
]

for query in tests:
    print(f"\n{'='*50}")
    print(f"PREGUNTA: {query}")
    print(f"{'='*50}")

    result = copilot.query(query)

    print(f"\nRESPUESTA ({len(result['response'])} chars):")
    # Imprimir solo primeras 5 líneas
    lines = result["response"].split("\n")
    for line in lines[:8]:
        print(f"  {line}")
    if len(lines) > 8:
        print(f"  ... ({len(lines)-8} líneas más)")

    print(f"\nTools: {result['tools_used']}")
    print(f"Confianza: {result['confidence']}%")

    copilot.reset()

print("\n=== TODOS LOS TESTS COMPLETADOS ===")
