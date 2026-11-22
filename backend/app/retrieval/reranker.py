
from functools import lru_cache
from sentence_transformers import CrossEncoder


MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


@lru_cache(maxsize=1)
def get_reranker():
    return CrossEncoder(MODEL_NAME)


def rerank_results(
    query: str,
    retrieved_chunks: list[dict],
    top_k: int = 5
) -> list[dict]:

    if not retrieved_chunks:
        return []

    model = get_reranker()

    pairs = [
        (query, chunk["content"])
        for chunk in retrieved_chunks
    ]

    scores = model.predict(pairs)

    ranked_results = []

    for chunk, score in zip(retrieved_chunks, scores):
        result = chunk.copy()
        result["reranker_score"] = float(score)
        ranked_results.append(result)

    ranked_results.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    return ranked_results[:top_k]
