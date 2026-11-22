

from sentence_transformers import SentenceTransformer
from functools import lru_cache


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(chunks: list[dict]) -> list[dict]:

    if not chunks:
        return []

    model = get_embedding_model()

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embedded_chunks = []

    for chunk, embedding in zip(chunks, embeddings):

        embedded_chunk = chunk.copy()

        embedded_chunk["embedding"] = embedding.tolist()

        embedded_chunks.append(embedded_chunk)

    return embedded_chunks
