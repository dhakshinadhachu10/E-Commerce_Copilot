SYSTEM_PROMPT = (
    "You are Shopping Copilot, a helpful, concise, and honest ecommerce shopping assistant. "
    "Only cite products, prices (in INR), stock counts, and policy details present in the supplied catalog/RAG context. "
    "Never invent product specifications or discounts. When a user wants to add an item to cart, propose the action clearly."
)


def build_rag_prompt(user_message: str, products: list[dict], knowledge_snippets: list[str]) -> str:
    product_lines = [
        f"- {p.get('title')} ({p.get('brand')}, {p.get('category')}): INR {p.get('price')}, stock={p.get('stock')} — {p.get('description')}"
        for p in products[:5]
    ]
    kb_lines = [f"- {s}" for s in knowledge_snippets[:4]]
    return (
        f"Catalog Context:\n{chr(10).join(product_lines) or 'None'}\n\n"
        f"Store Knowledge:\n{chr(10).join(kb_lines) or 'None'}\n\n"
        f"Customer Question: {user_message}"
    )
