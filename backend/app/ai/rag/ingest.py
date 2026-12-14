from typing import Any

from app.ai.embeddings.embedder import embed_text
from app.ai.rag.chunker import chunk_text
from app.repositories.knowledge_repository import KnowledgeRepository

DEFAULT_STORE_FAQS = [
    {
        "source_id": "policy-shipping",
        "source_type": "policy",
        "title": "Shipping & Delivery Policy",
        "content": "Standard shipping is free on orders of ₹999 or above; otherwise a flat ₹79 shipping fee applies. Orders ship within 24 hours and arrive in 2-5 business days.",
    },
    {
        "source_id": "policy-returns",
        "source_type": "policy",
        "title": "Returns & Warranty Policy",
        "content": "We offer a 30-day hassle-free return and exchange policy on unused items in original packaging. Electronics include a 1-year manufacturer warranty.",
    },
    {
        "source_id": "policy-payments",
        "source_type": "policy",
        "title": "Payment Methods",
        "content": "We accept Credit/Debit Cards, UPI, and Cash on Delivery (COD) for eligible pin codes across India.",
    },
]


async def ingest_product_knowledge(repo: KnowledgeRepository, product: dict[str, Any]) -> int:
    """Chunk and store a product's descriptive knowledge with embeddings."""
    product_id = str(product.get("_id", product.get("id", "")))
    text = (
        f"{product.get('title', '')} by {product.get('brand', '')} ({product.get('category', '')}). "
        f"Price: ₹{product.get('price', 0)}. {product.get('description', '')}"
    )
    chunks = chunk_text(text)
    for idx, chunk in enumerate(chunks):
        await repo.upsert_chunk(
            source_id=f"product:{product_id}:{idx}",
            chunk_doc={
                "source_type": "product",
                "title": product.get("title", ""),
                "content": chunk,
                "metadata": {"product_id": product_id, "category": product.get("category", "")},
                "embedding": embed_text(chunk),
            },
        )
    return len(chunks)


async def ingest_default_policies(repo: KnowledgeRepository) -> int:
    count = 0
    for faq in DEFAULT_STORE_FAQS:
        await repo.upsert_chunk(
            source_id=faq["source_id"],
            chunk_doc={
                "source_type": faq["source_type"],
                "title": faq["title"],
                "content": faq["content"],
                "metadata": {},
                "embedding": embed_text(f"{faq['title']} {faq['content']}"),
            },
        )
        count += 1
    return count
