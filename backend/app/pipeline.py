
from pathlib import Path

from app.ingestion.github import clone_repository
from app.ingestion.file_filter import get_source_files
from app.code_intelligence.parser import parse_python_file
from app.ingestion.chunker import chunk_code

from app.retrieval.embeddings import (
    generate_embeddings,
    get_embedding_model
)
from app.retrieval.vector_store import (
    get_qdrant_client,
    create_collection,
    store_embeddings,
)
from app.retrieval.bm25 import BM25Index
from app.retrieval.hybrid import hybrid_search
from app.retrieval.reranker import rerank_results
from app.llm.generator import generate_answer


# One in-memory BM25 index per repository URL
repository_indexes = {}

client = get_qdrant_client()
create_collection(client)


def index_repository(repo_url: str) -> dict:
    repo_path = clone_repository(repo_url)

    source_files = get_source_files(repo_path)

    python_files = [
        file_path for file_path in source_files
        if Path(file_path).suffix.lower() == ".py"
    ]

    all_chunks = []

    for file_path in python_files:
        try:
            parsed_data = parse_python_file(file_path)

            chunks = chunk_code(
                file_path,
                parsed_data
            )

            all_chunks.extend(chunks)

        except Exception as error:
            print(f"Skipping {file_path}: {error}")

    if not all_chunks:
        raise ValueError("No Python code chunks could be extracted.")

    embedded_chunks = generate_embeddings(all_chunks)

    store_embeddings(
        client,
        embedded_chunks,
        repository_id=repo_url
    )

    bm25_index = BM25Index()
    bm25_index.build_index(all_chunks)

    repository_indexes[repo_url] = bm25_index

    return {
        "repository": repo_url,
        "total_files": len(python_files),
        "total_chunks": len(all_chunks),
        "status": "indexed"
    }


def ask_repository(repo_url: str, query: str) -> dict:
    bm25_index = repository_indexes.get(repo_url)

    if bm25_index is None:
        raise ValueError(
            "Repository not indexed in this server session. "
            "Please analyze it first."
        )

    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    retrieved_chunks = hybrid_search(
        query=query,
        query_embedding=query_embedding,
        client=client,
        bm25_index=bm25_index,
        repository_id=repo_url,
        top_k=10
    )

    ranked_chunks = rerank_results(
        query,
        retrieved_chunks,
        top_k=5
    )

    return generate_answer(
        query,
        ranked_chunks
    )
