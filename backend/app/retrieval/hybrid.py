
from app.retrieval.bm25 import BM25Index
from app.retrieval.vector_store import search_code


def reciprocal_rank_fusion(
    vector_results: list[dict],
    bm25_results: list[dict],
    top_k: int = 5,
    k: int = 60
) -> list[dict]:

    fused_scores = {}
    chunk_data = {}

    result_lists = [vector_results, bm25_results]

    for results in result_lists:
        for rank, chunk in enumerate(results, start=1):

            chunk_id = chunk["chunk_id"]

            score = 1 / (k + rank)

            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0) + score
            )

            chunk_data[chunk_id] = chunk

    ranked_chunks = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    final_results = []

    for chunk_id, score in ranked_chunks[:top_k]:
        result = chunk_data[chunk_id].copy()
        result["rrf_score"] = score
        final_results.append(result)

    return final_results



def hybrid_search(
    query: str,
    query_embedding: list[float],
    client,
    bm25_index: BM25Index,
    repository_id: str,
    top_k: int = 5
) -> list[dict]:

    vector_results = search_code(
        client,
        query_embedding,
        repository_id=repository_id,
        limit=top_k * 2
    )

    bm25_results = bm25_index.search(
        query,
        top_k=top_k * 2
    )

    return reciprocal_rank_fusion(
        vector_results,
        bm25_results,
        top_k=top_k
    )
