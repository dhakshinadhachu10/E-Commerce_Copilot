from typing import Any

from app.ai.rag.ingest import DEFAULT_STORE_FAQS
from app.ai.vector_store.mongo_vector_store import MongoVectorStore
from app.repositories.knowledge_repository import KnowledgeRepository


class RAGRetriever:
    """Retrieves relevant store knowledge and policy snippets for grounding copilot answers."""

    def __init__(self, knowledge_repo: KnowledgeRepository | None = None) -> None:
        self.knowledge_repo = knowledge_repo
        self.vector_store = MongoVectorStore()

    async def retrieve(self, query: str, top_k: int = 3) -> list[str]:
        docs: list[dict[str, Any]] = []
        if self.knowledge_repo is not None:
            docs = await self.knowledge_repo.list_chunks(limit=300)
        if not docs:
            docs = list(DEFAULT_STORE_FAQS)

        ranked = self.vector_store.score_documents(
            query,
            docs,
            text_fn=lambda d: f"{d.get('title', '')} {d.get('content', '')}",
        )
        results = [doc["content"] for doc, score in ranked[:top_k] if score > 0.08]
        return results
