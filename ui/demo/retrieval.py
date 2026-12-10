"""A tiny lexical retriever for the demo backend (TF-IDF with cosine similarity).

It stands in for embeddings plus a vector store so the demo answers sensibly
without any model or network access. It is not meant for real use.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from ui.text import split_sentences, tokenize

__all__ = ["IndexedChunk", "SearchHit", "TfidfRetriever", "split_sentences", "tokenize"]


@dataclass(frozen=True)
class IndexedChunk:
    chunk_id: str
    doc_id: str
    title: str
    source: str
    section: str | None
    page: int | None
    doc_type: str
    product: str | None
    version: str | None
    text: str


@dataclass(frozen=True)
class SearchHit:
    chunk: IndexedChunk
    score: float


class TfidfRetriever:
    """Builds TF-IDF vectors for chunks and ranks them against a query."""

    def __init__(self, chunks: Iterable[IndexedChunk]) -> None:
        self.chunks: list[IndexedChunk] = list(chunks)
        tokenized = [self._chunk_tokens(c) for c in self.chunks]
        doc_freq: Counter[str] = Counter()
        for tokens in tokenized:
            doc_freq.update(set(tokens))
        n = len(self.chunks)
        self.idf = {term: math.log((n + 1) / (df + 1)) + 1.0 for term, df in doc_freq.items()}
        # A query word the corpus has never seen is as specific as a word can be. Weighting it
        # that way keeps it in the query's norm, so unknown topics lower the confidence.
        self.unseen_idf = math.log(n + 1) + 1.0
        self._vectors = [self._vectorize(tokens) for tokens in tokenized]

    @staticmethod
    def _chunk_tokens(chunk: IndexedChunk) -> list[str]:
        # Titles and section names carry a lot of signal, so they are counted twice.
        heading = f"{chunk.title} {chunk.section or ''}"
        return tokenize(heading) * 2 + tokenize(chunk.text)

    def _vectorize(self, tokens: list[str], *, unseen: float = 0.0) -> dict[str, float]:
        counts = Counter(tokens)
        weights = {
            term: (1.0 + math.log(tf)) * self.idf.get(term, unseen) for term, tf in counts.items()
        }
        norm = math.sqrt(sum(w * w for w in weights.values())) or 1.0
        return {term: w / norm for term, w in weights.items() if w}

    def search(
        self,
        query: str,
        *,
        k: int = 5,
        doc_types: Iterable[str] = (),
        products: Iterable[str] = (),
        versions: Iterable[str] = (),
    ) -> list[SearchHit]:
        query_vec = self._vectorize(tokenize(query), unseen=self.unseen_idf)
        allowed_types, allowed_products, allowed_versions = (
            set(doc_types),
            set(products),
            set(versions),
        )
        hits: list[SearchHit] = []
        for chunk, vec in zip(self.chunks, self._vectors, strict=True):
            if allowed_types and chunk.doc_type not in allowed_types:
                continue
            if allowed_products and chunk.product not in allowed_products:
                continue
            if allowed_versions and chunk.version not in allowed_versions:
                continue
            score = sum(weight * vec.get(term, 0.0) for term, weight in query_vec.items())
            if score > 0:
                hits.append(SearchHit(chunk, round(score, 4)))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]

    def term_weight(self, term: str) -> float:
        return self.idf.get(term, 0.0)
