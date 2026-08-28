from app.database import product_collection

VECTOR_INDEX_NAME = "vector_index"


async def vector_search(
    query_embedding: list[float],
    limit: int = 10,
    business_id=None,
    exclude_ids: list | None = None,
    min_score: float | None = None,
    num_candidates: int = 100,
) -> list[dict]:

    vector_search_stage = {
        "index": VECTOR_INDEX_NAME,
        "path": "embedding",
        "queryVector": query_embedding,
        "numCandidates": num_candidates,
       
        "limit": limit + (len(exclude_ids) if exclude_ids else 0),
    }
    if business_id is not None:
        vector_search_stage["filter"] = {"business_id": business_id}

    pipeline = [
        {"$vectorSearch": vector_search_stage},
        {"$addFields": {"score": {"$meta": "vectorSearchScore"}}},
    ]

    exclude_ids = exclude_ids or []
    results = []
    async for doc in product_collection.aggregate(pipeline):
        if doc["_id"] in exclude_ids:
            continue

        # Atlas normalizes cosine similarity into a 0-1 range using
        # score = (1 + cosine_similarity) / 2, instead of returning the raw
        # cosine similarity directly. Convert it back so min_score means the
        # same thing it always did (e.g. 0.3 raw cosine, not 0.3 normalized -
        # a totally unrelated product normalizes to ~0.5, which would
        # otherwise slip right past a 0.3 cutoff).
        doc["score"] = (doc["score"] * 2) - 1

        if min_score is not None and doc["score"] < min_score:
            continue
        results.append(doc)
        if len(results) >= limit:
            break

    return results
