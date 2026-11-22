
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import QdrantClient, models


COLLECTION_NAME = "code_chunks"
VECTOR_SIZE = 384

# Store Qdrant data locally inside the backend directory
DB_PATH = Path(__file__).resolve().parents[2] / "qdrant_data"


def get_qdrant_client():
    return QdrantClient(path=str(DB_PATH))


def create_collection(client: QdrantClient):

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )



def store_embeddings(
    client: QdrantClient,
    embedded_chunks: list[dict],
    repository_id: str
):
    if not embedded_chunks:
        return

    points = []

    for chunk in embedded_chunks:
        point_id = str(uuid5(NAMESPACE_URL, chunk["chunk_id"]))

        payload = {
            "repository_id": repository_id,
            "chunk_id": chunk["chunk_id"],
            "file_path": chunk["file_path"],
            "symbol_name": chunk["symbol_name"],
            "symbol_type": chunk["symbol_type"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "content": chunk["content"],
            "imports": chunk.get("imports", [])
        }

        points.append(
            models.PointStruct(
                id=point_id,
                vector=chunk["embedding"],
                payload=payload
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )


def search_code(
    client: QdrantClient,
    query_embedding: list[float],
    repository_id: str,
    limit: int = 5
) -> list[dict]:

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="repository_id",
                    match=models.MatchValue(value=repository_id)
                )
            ]
        ),
        limit=limit,
        with_payload=True
    )

    return [
        {
            **point.payload,
            "score": point.score
        }
        for point in results.points
        if point.payload
    ]



