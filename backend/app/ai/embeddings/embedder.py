import hashlib
import math

from app.ai.preprocessing.lemmatizer import lemmatize_tokens
from app.ai.preprocessing.tokenizer import tokenize

EMBEDDING_DIM = 128


def _hash_feature(token: str, dim: int = EMBEDDING_DIM) -> tuple[int, float]:
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
    idx = int.from_bytes(digest[:4], "big") % dim
    sign = 1.0 if (digest[4] & 1) == 0 else -1.0
    return idx, sign


def embed_text(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Produce a normalized 128-dim semantic feature-hashing vector with char-ngram support."""
    vector = [0.0] * dim
    tokens = lemmatize_tokens(tokenize(text, remove_stopwords=True))
    if not tokens:
        tokens = tokenize(text, remove_stopwords=False)

    for tok in tokens:
        idx, sign = _hash_feature(tok, dim)
        vector[idx] += sign * 1.5
        if len(tok) >= 4:
            for i in range(len(tok) - 2):
                ngram = f"ng:{tok[i:i + 3]}"
                n_idx, n_sign = _hash_feature(ngram, dim)
                vector[n_idx] += n_sign * 0.4

    norm = math.sqrt(sum(v * v for v in vector))
    if norm == 0.0:
        return vector
    return [round(v / norm, 6) for v in vector]


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
