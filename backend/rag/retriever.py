"""
rag/retriever.py
─────────────────
RAG Retriever — Semantic Search over Market Intelligence Documents

Implementation:
  TF-IDF vectors + cosine similarity (sklearn) — fully local, no HuggingFace needed.
  High-quality for structured domain documents like these market reports.

  To upgrade to dense embeddings in production:
  1. pip install sentence-transformers
  2. Replace TfidfVectorizer with SentenceTransformer("all-MiniLM-L6-v2")
  3. Replace cosine_similarity with faiss.IndexFlatIP

USAGE:
    from rag.retriever import get_retriever
    r = get_retriever()
    context = r.query("What is the CPL for Meta ads in Egypt?", k=3)
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from dataclasses import dataclass
from typing import Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from rag.knowledge_base import get_document_texts, get_document_metadata, get_all_documents


@dataclass
class RetrievedChunk:
    doc_id: str
    title: str
    source: str
    content: str
    score: float
    rank: int


class RAGRetriever:
    def __init__(self):
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._doc_matrix = None
        self._documents = None
        self._texts = None
        print("  [RAG] Retriever initialised (TF-IDF index builds on first search)")

    def _load(self) -> None:
        if self._doc_matrix is not None:
            return
        self._documents = get_all_documents()
        self._texts = get_document_texts()
        print(f"  [RAG] Building TF-IDF index over {len(self._texts)} documents …")
        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=8000,
            sublinear_tf=True,
            stop_words="english",
        )
        self._doc_matrix = self._vectorizer.fit_transform(self._texts)
        print(f"  [RAG] Index ready — vocab: {len(self._vectorizer.vocabulary_)} terms")

    def search(self, query: str, k: int = 3) -> list[RetrievedChunk]:
        self._load()
        query_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._doc_matrix).flatten()
        top_indices = np.argsort(scores)[::-1][:k]
        results = []
        for rank, idx in enumerate(top_indices):
            doc = self._documents[idx]
            results.append(RetrievedChunk(
                doc_id=doc["id"],
                title=doc["title"],
                source=doc["source"],
                content=doc["content"].strip(),
                score=float(scores[idx]),
                rank=rank + 1,
            ))
        return results

    def format_context(self, chunks: list[RetrievedChunk], max_chars: int = 6000) -> str:
        parts = ["[RETRIEVED MARKET INTELLIGENCE — use this as ground truth]\n"]
        total = 0
        for chunk in chunks:
            block = (
                f"--- Source {chunk.rank}: {chunk.title} ---\n"
                f"From: {chunk.source} | Relevance: {chunk.score:.3f}\n"
                f"{chunk.content}\n\n"
            )
            if total + len(block) > max_chars:
                break
            parts.append(block)
            total += len(block)
        parts.append("[END RETRIEVED CONTEXT]\n")
        return "\n".join(parts)

    def query(self, question: str, k: int = 3, max_chars: int = 5000) -> str:
        chunks = self.search(question, k=k)
        return self.format_context(chunks, max_chars=max_chars)

    def explain(self, query: str, k: int = 3) -> None:
        chunks = self.search(query, k=k)
        print(f"\nQuery: '{query}'")
        for c in chunks:
            print(f"  #{c.rank} [score={c.score:.3f}] {c.title}")
            print(f"       {c.content[:150].strip()}…")


_retriever_instance: Optional[RAGRetriever] = None

def get_retriever() -> RAGRetriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = RAGRetriever()
    return _retriever_instance


if __name__ == "__main__":
    r = RAGRetriever()
    queries = [
        "cost per lead Facebook Meta ads Egypt",
        "buyer persona conversion probability young professional",
        "North Coast sea-view pricing benchmarks",
        "EGP devaluation real estate purchase behavior",
        "clustering real estate units market segmentation",
    ]
    for q in queries:
        print(f"\n{'='*60}")
        r.explain(q, k=2)
