from datetime import datetime
from typing import Any, TypedDict


class KnowledgeChunkDocument(TypedDict, total=False):
    _id: Any
    source_id: str
    source_type: str
    title: str
    content: str
    metadata: dict[str, Any]
    embedding: list[float]
    created_at: datetime
