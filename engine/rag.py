"""
RAG Ligero para LS Electric — Embeddings + Cosine Search
Sin dependencias externas de bases de datos vectoriales.
"""
import json
import math
import os
from pathlib import Path


class SimpleEmbedder:
    """
    Embedding basado en TF-IDF simplificado.
    Para producción usarías google-genai embeddings, pero para hackathon esto es suficiente
    y no requiere llamadas a API externas.
    """

    def __init__(self):
        self.vocab = {}
        self.idf = {}

    def _tokenize(self, text: str) -> list[str]:
        stopwords = {"el", "la", "los", "las", "un", "una", "de", "del", "en", "que", "y",
                      "a", "por", "para", "con", "sin", "sobre", "se", "su", "al", "es",
                      "no", "como", "más", "o", "pero", "este", "esta", "ha", "lo", "le",
                      "ni", "da", "di", "do", "fo", "si", "to", "the", "and", "or", "is"}
        words = text.lower().split()
        words = [w.strip(".,;:()[]{}!?\"'") for w in words]
        return [w for w in words if len(w) > 2 and w not in stopwords]

    def _term_freq(self, tokens: list[str]) -> dict[str, int]:
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        return tf

    def fit(self, documents: list[str]):
        doc_freq = {}
        all_tokens = set()

        tokenized = []
        for doc in documents:
            tokens = self._tokenize(doc)
            tokenized.append(tokens)
            unique = set(tokens)
            all_tokens.update(unique)
            for t in unique:
                doc_freq[t] = doc_freq.get(t, 0) + 1

        n_docs = len(documents)
        self.vocab = {w: i for i, w in enumerate(sorted(all_tokens))}
        self.idf = {w: math.log((n_docs + 1) / (freq + 1)) + 1
                     for w, freq in doc_freq.items()}

        self._tokenized_docs = tokenized
        self._vectors = [self._to_vector(tokens) for tokens in tokenized]

    def _to_vector(self, tokens: list[str]) -> list[float]:
        tf = self._term_freq(tokens)
        vec = [0.0] * len(self.vocab)
        for word, count in tf.items():
            if word in self.vocab:
                idx = self.vocab[word]
                vec[idx] = count * self.idf.get(word, 1.0)
        return vec

    def _magnitude(self, vec: list[float]) -> float:
        return math.sqrt(sum(v * v for v in vec))

    def _cosine_similarity(self, a: list[float], b: list[float]) -> float:
        dot = sum(ai * bi for ai, bi in zip(a, b))
        mag_a = self._magnitude(a)
        mag_b = self._magnitude(b)
        if mag_a == 0 or mag_b == 0:
            return 0.0
        return dot / (mag_a * mag_b)

    def search(self, query: str, top_k: int = 3) -> list[tuple[int, float]]:
        query_tokens = self._tokenize(query)
        query_vec = self._to_vector(query_tokens)

        scores = []
        for i, doc_vec in enumerate(self._vectors):
            score = self._cosine_similarity(query_vec, doc_vec)
            scores.append((i, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class RAGEngine:
    """Motor RAG que combina knowledge base + search por similitud."""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = str(Path(__file__).parent.parent / "data")

        self.fallas = self._load_json(os.path.join(data_dir, "fallas.json"))
        self.variantes = self._load_json(os.path.join(data_dir, "variantes.json"))
        self.manuales = self._load_json(os.path.join(data_dir, "manuales.json"))

        self.embedder = SimpleEmbedder()
        self._build_index()

    def _load_json(self, path: str) -> dict:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_index(self):
        documents = []
        self._doc_metadata = []

        for falla_id, falla in self.fallas["fallas"].items():
            doc_text = (
                f"{falla['codigo']} {falla['nombre']} "
                f"{falla['causa_raiz']} "
                f"{' '.join(falla['acciones_correctivas'])} "
                f"{falla.get('manual_ref', '')} "
                f"{falla.get('manual_s100_ref', '')}"
            )
            documents.append(doc_text)
            self._doc_metadata.append({
                "tipo": "falla",
                "id": falla_id,
                "data": falla
            })

        for manual in self.manuales["manuals"]:
            doc_text = (
                f"{manual['manual']} {manual['seccion']} "
                f"{manual['contenido']} "
                f"{' '.join(manual.get('tags', []))}"
            )
            documents.append(doc_text)
            self._doc_metadata.append({
                "tipo": "manual",
                "id": manual["id"],
                "data": manual
            })

        for mig in self.variantes.get("tabla_migracion", []):
            doc_text = (
                f"migracion {mig['original']} {mig['reemplazo_directo']} "
                f"{mig['reemplazo_premium']} {mig['notas']}"
            )
            documents.append(doc_text)
            self._doc_metadata.append({
                "tipo": "migracion",
                "id": mig["original"],
                "data": mig
            })

        self.embedder.fit(documents)

    def search_fallas(self, query: str, top_k: int = 3) -> list[dict]:
        results = self.embedder.search(query, top_k=top_k)
        output = []
        for idx, score in results:
            meta = self._doc_metadata[idx]
            output.append({
                "tipo": meta["tipo"],
                "score": round(score, 4),
                "data": meta["data"]
            })
        return output

    def get_falla_by_codigo(self, codigo: str) -> dict | None:
        return self.fallas["fallas"].get(codigo.upper())

    def get_migracion_by_modelo(self, modelo_original: str) -> list[dict]:
        modelo_lower = modelo_original.lower()
        matches = []
        for mig in self.variantes.get("tabla_migracion", []):
            if modelo_lower in mig["original"].lower():
                matches.append(mig)
        return matches

    def get_context_for_query(self, query: str) -> str:
        results = self.search_fallas(query, top_k=5)

        context_parts = []
        seen_ids = set()

        for r in results:
            if r["tipo"] == "falla":
                f = r["data"]
                key = f"falla_{f['codigo']}"
                if key not in seen_ids:
                    seen_ids.add(key)
                    context_parts.append(
                        f"## Falla: {f['codigo']} — {f['nombre']}\n"
                        f"Causa raíz: {f['causa_raiz']}\n"
                        f"Acciones: {'; '.join(f['acciones_correctivas'])}\n"
                        f"Referencia: {f.get('manual_ref', 'N/A')}\n"
                        f"(Severidad: {f['severidad']})"
                    )

            elif r["tipo"] == "manual":
                m = r["data"]
                key = f"manual_{m['id']}"
                if key not in seen_ids:
                    seen_ids.add(key)
                    context_parts.append(
                        f"## {m['manual']} — {m['seccion']}\n"
                        f"Pág. {m['pagina']}: {m['contenido']}"
                    )

            elif r["tipo"] == "migracion":
                mg = r["data"]
                key = f"migracion_{mg['original']}"
                if key not in seen_ids:
                    seen_ids.add(key)
                    context_parts.append(
                        f"## Migración: {mg['original']}\n"
                        f"Reemplazo directo: {mg['reemplazo_directo']}\n"
                        f"Reemplazo premium: {mg['reemplazo_premium']}\n"
                        f"Montaje: {mg['compatibilidad_montaje']}\n"
                        f"Notas: {mg['notas']}"
                    )

        return "\n\n---\n\n".join(context_parts) if context_parts else "No se encontró información relevante."
