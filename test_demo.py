"""
Test Demo — Prueba unitaria del agente sin interfaz gráfica
Ejecutar: python test_demo.py
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from engine.agent import LSCopilot


def on_tool_call(tool_name, args):
    args_str = ", ".join(f"{k}={v}" for k, v in args.items())
    print(f"  🛠️  Tool ejecutada: {tool_name}({args_str})")


def main():
    print("=" * 60)
    print("⚡ LS Copilot — Test Demo")
    print("=" * 60)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("\n❌ ERROR: No se encontró GEMINI_API_KEY en .env")
        print("   Crea un archivo .env con: GEMINI_API_KEY=tu_api_key")
        return

    print(f"\n[1/5] Inicializando agente...")
    copilot = LSCopilot(api_key=api_key)
    print("  ✅ Agente listo")

    test_cases = [
        {
            "name": "Diagnóstico de falla OCT",
            "query": "Tengo un iG5A con código OCT, qué debo hacer?",
        },
        {
            "name": "Migración iG5A → S100",
            "query": "¿Qué reemplazo hay para un iG5A de 5.5kW?",
        },
        {
            "name": "Recomendación por aplicación",
            "query": "Necesito un variador para una bomba de agua en edificio",
        },
        {
            "name": "Búsqueda por síntoma",
            "query": "Mi variador se apaga solo y marca un código que empieza con O",
        },
        {
            "name": "Comparación de modelos",
            "query": "Compara el S100 con el H100 para una aplicación de HVAC",
        },
    ]

    for i, test in enumerate(test_cases, 2):
        print(f"\n[{i}/{len(test_cases)+1}] {test['name']}")
        print(f"  📝 Query: '{test['query']}'")
        print("  " + "-" * 50)

        result = copilot.query(test["query"], on_tool_call=on_tool_call)

        print(f"\n  🤖 Respuesta:")
        response_lines = result["response"].split("\n")
        for line in response_lines[:10]:
            print(f"     {line}")
        if len(response_lines) > 10:
            print(f"     ... ({len(response_lines) - 10} líneas más)")

        print(f"\n  📊 Stats:")
        print(f"     Tools usadas: {result['tools_used']}")
        print(f"     Confianza: {result['confidence']}%")
        print(f"     Etapas: {result['stages']}")
        print("")

    print("=" * 60)
    print("✅ Todos los test cases ejecutados exitosamente")
    print("=" * 60)


if __name__ == "__main__":
    main()
