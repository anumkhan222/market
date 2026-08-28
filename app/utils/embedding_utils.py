import numpy as np
from sentence_transformers import SentenceTransformer, util

MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

def generate_embedding(text: str) -> list[float]:

    vector = model.encode(text, normalize_embeddings=True)
    return vector.tolist()

def average_embedding(embeddings: list[list[float]]) -> list[float]:

    return np.mean(np.array(embeddings), axis=0).tolist()

def top_similar(
    query_embedding: list[float],
    candidates: list[dict],
    top_n: int = 6,
    min_score: float | None = None,
) -> list[dict]:

    if not candidates:
        return []

    query_vec = np.array(query_embedding)
    scored = []
    for product in candidates:
        candidate_vec = np.array(product["embedding"])
        score = util.cos_sim(query_vec, candidate_vec).item()
        if min_score is not None and score < min_score:
            continue
        scored.append((score, product))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [product for _score, product in scored[:top_n]]


def build_product_text(name: str, category: str, description: str) -> str:
  
    return f"{name}. Category: {category}. {description}"
