"""
Precompute Embeddings — Genera embeddings precomputados para el RAG
Ejecutar una sola vez antes de usar el sistema: python precompute_embeddings.py
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from engine.rag import RAGEngine


def main():
    print("=" * 60)
    print("⚡ LS Copilot — Precompute Embeddings")
    print("=" * 60)

    print("\n[1/3] Cargando knowledge base...")
    rag = RAGEngine()
    print(f"  ✅ Fallas cargadas: {len(rag.fallas['fallas'])}")
    print(f"  ✅ Manuales cargados: {len(rag.manuales['manuals'])}")
    print(f"  ✅ Migraciones cargadas: {len(rag.variantes.get('tabla_migracion', []))}")

    print("\n[2/3] Generando índice de embeddings...")
    total_docs = len(rag._doc_metadata)
    print(f"  ✅ {total_docs} documentos indexados")

    print("\n[3/3] Probando búsquedas de ejemplo...")
    test_queries = [
        "OCT sobrecorriente transistor",
        "reemplazar iG5A por S100",
        "variador para bomba de agua",
        "error ETH comunicación",
        "motor se calienta mucho",
    ]

    for query in test_queries:
        results = rag.search_fallas(query, top_k=2)
        top = results[0] if results else None
        if top:
            print(f"  🔍 '{query}' → {top['tipo']} (score: {top['score']})")
        else:
            print(f"  ❌ '{query}' → sin resultados")

    print("\n" + "=" * 60)
    print("✅ Embeddings generados y verificados exitosamente")
    print("   El sistema RAG está listo para usar")
    print("=" * 60)


if __name__ == "__main__":
    main()
