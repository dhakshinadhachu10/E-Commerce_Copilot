from typing import Any

from app.ai.embeddings.embedder import cosine_similarity, embed_text


def product_to_text(doc: dict[str, Any]) -> str:
    tags = " ".join(doc.get("tags", []))
    specs = " ".join(f"{k} {v}" for k, v in (doc.get("specs") or {}).items())
    return f"{doc.get('title', '')} {doc.get('brand', '')} {doc.get('category', '')} {doc.get('description', '')} {tags} {specs}"


class MongoVectorStore:
    """Vector similarity store over MongoDB documents with in-process cosine ranking."""

    def score_documents(self, query: str, documents: list[dict[str, Any]], text_fn=None) -> list[tuple[dict[str, Any], float]]:
        query_vec = embed_text(query)
        query_terms = set(query.lower().split())
        scored: list[tuple[dict[str, Any], float]] = []

        for doc in documents:
            doc_text = text_fn(doc) if text_fn else product_to_text(doc)
            doc_vec = doc.get("embedding") or embed_text(doc_text)
            sim = cosine_similarity(query_vec, doc_vec)

            lower_text = doc_text.lower()
            lexical_hits = sum(1 for term in query_terms if len(term) > 1 and term in lower_text)
            lexical_boost = min(0.45, lexical_hits * 0.12)
            score = round(max(0.0, sim) * 0.75 + lexical_boost, 4)
            scored.append((doc, score))

        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored
