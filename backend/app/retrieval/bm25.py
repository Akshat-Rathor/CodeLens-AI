
import re
from rank_bm25 import BM25Okapi


def tokenize_code(text: str) -> list[str]:
    """
    Tokenize code while preserving identifiers and splitting
    snake_case and camelCase names.
    """
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", text)

    processed_tokens = []

    for token in tokens:
        processed_tokens.append(token.lower())

        # Split snake_case identifiers
        parts = token.replace("_", " ").split()

        for part in parts:
            # Split camelCase identifiers
            camel_parts = re.sub(
                r"([a-z])([A-Z])", r"\1 \2", part
            ).split()

            processed_tokens.extend(
                p.lower() for p in camel_parts if p
            )

    return processed_tokens


class BM25Index:

    def __init__(self):
        self.chunks = []
        self.bm25 = None

    def build_index(self, chunks: list[dict]):
        if not chunks:
            self.chunks = []
            self.bm25 = None
            return

        self.chunks = chunks

        tokenized_corpus = [
            tokenize_code(chunk["content"])
            for chunk in chunks
        ]

        self.bm25 = BM25Okapi(tokenized_corpus)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        if not self.bm25 or not self.chunks:
            return []

        query_tokens = tokenize_code(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for index in ranked_indices[:top_k]:
            if scores[index] <= 0:
                continue

            result = self.chunks[index].copy()
            result["bm25_score"] = float(scores[index])
            results.append(result)

        return results
