"""Metrics.py — RAG evaluation metrics for the job recommendation pipeline.

Implemented metrics
-------------------
Retrieval quality (computed without ground-truth labels):
  - MRR  (Mean Reciprocal Rank)      — how early the first relevant result appears
  - NDCG (Normalized Discounted Cumulative Gain) — graded relevance quality
  - Hit Rate @ K                     — fraction of queries with ≥1 relevant hit in top-K

Answer quality (computed against a reference answer when available):
  - Faithfulness       — does the answer contradict the retrieved context?
  - Answer Relevance   — cosine similarity between query and generated answer embeddings
  - Context Precision  — what fraction of retrieved chunks were actually relevant?
  - Context Recall     — what fraction of relevant chunks were retrieved?

All functions are standalone and have no hard dependencies beyond numpy.
"""

from __future__ import annotations

import math
import re
from typing import Optional

import numpy as np


# ── Utility ───────────────────────────────────────────────────────────────────

def _cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two embedding vectors."""
    va, vb = np.array(a, dtype=float), np.array(b, dtype=float)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    return float(np.dot(va, vb) / denom) if denom > 0 else 0.0


def _keyword_relevance(text: str, keywords: list[str]) -> float:
    """Simple keyword-overlap relevance score in [0, 1]."""
    if not keywords:
        return 0.0
    text_lower = text.lower()
    hits = sum(1 for kw in keywords if kw.lower() in text_lower)
    return hits / len(keywords)


# ── Retrieval metrics ─────────────────────────────────────────────────────────

def reciprocal_rank(retrieved_rows: list, resume_keywords: list[str], threshold: float = 0.3) -> float:
    """Return the reciprocal rank of the first 'relevant' result.

    A result is considered relevant if its keyword-overlap score ≥ threshold.

    Args:
        retrieved_rows:   Ordered list of DB rows (title, company, …, skills, similarity).
        resume_keywords:  Key skills/tokens from the resume used as relevance signal.
        threshold:        Minimum keyword overlap to count as relevant (default 0.3).

    Returns:
        1/rank of first relevant result, or 0 if none found.
    """
    for rank, row in enumerate(retrieved_rows, start=1):
        # Combine title, description, and skills for relevance check
        doc_text = " ".join([
            str(row[0] or ""),   # title
            str(row[7] or ""),   # description
            " ".join(row[8] or []),  # skills array
        ])
        if _keyword_relevance(doc_text, resume_keywords) >= threshold:
            return 1.0 / rank
    return 0.0


def mean_reciprocal_rank(results_per_query: list[list], keywords_per_query: list[list[str]],
                          threshold: float = 0.3) -> float:
    """MRR averaged over multiple queries."""
    if not results_per_query:
        return 0.0
    rrs = [
        reciprocal_rank(rows, kws, threshold)
        for rows, kws in zip(results_per_query, keywords_per_query)
    ]
    return float(np.mean(rrs))


def ndcg_at_k(retrieved_rows: list, resume_keywords: list[str], k: int = 10) -> float:
    """Normalized Discounted Cumulative Gain @ K.

    Graded relevance = keyword-overlap score ∈ [0, 1].

    Args:
        retrieved_rows:  Ordered retrieved results.
        resume_keywords: Relevance signal keywords.
        k:               Cut-off rank.

    Returns:
        NDCG@K ∈ [0, 1].
    """
    rows_k = retrieved_rows[:k]
    gains = []
    for row in rows_k:
        doc_text = " ".join([
            str(row[0] or ""),
            str(row[7] or ""),
            " ".join(row[8] or []),
        ])
        gains.append(_keyword_relevance(doc_text, resume_keywords))

    dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))

    ideal_gains = sorted(gains, reverse=True)
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal_gains))

    return dcg / idcg if idcg > 0 else 0.0


def hit_rate_at_k(retrieved_rows: list, resume_keywords: list[str],
                   k: int = 5, threshold: float = 0.3) -> float:
    """1 if at least one of the top-K results is relevant, else 0."""
    for row in retrieved_rows[:k]:
        doc_text = " ".join([
            str(row[0] or ""),
            str(row[7] or ""),
            " ".join(row[8] or []),
        ])
        if _keyword_relevance(doc_text, resume_keywords) >= threshold:
            return 1.0
    return 0.0


# ── Answer-quality metrics ────────────────────────────────────────────────────

def answer_relevance(query: str, answer: str, model) -> float:
    """Cosine similarity between query embedding and answer embedding.

    Measures whether the generated answer is on-topic w.r.t. the query.

    Args:
        query:  The user query or resume summary used as context.
        answer: The LLM-generated answer text.
        model:  SentenceTransformer model with .encode() method.

    Returns:
        Cosine similarity ∈ [-1, 1] (higher = more relevant).
    """
    q_emb = model.encode(query[:512]).tolist()
    a_emb = model.encode(answer[:512]).tolist()
    return _cosine(q_emb, a_emb)


def context_precision(retrieved_rows: list, resume_keywords: list[str],
                       threshold: float = 0.3) -> float:
    """Fraction of retrieved documents that are relevant.

    Precision = |relevant ∩ retrieved| / |retrieved|
    """
    if not retrieved_rows:
        return 0.0
    relevant_count = sum(
        1 for row in retrieved_rows
        if _keyword_relevance(
            " ".join([str(row[0] or ""), str(row[7] or ""), " ".join(row[8] or [])]),
            resume_keywords
        ) >= threshold
    )
    return relevant_count / len(retrieved_rows)


def context_recall(retrieved_rows: list, resume_keywords: list[str],
                    total_relevant_in_db: Optional[int] = None,
                    threshold: float = 0.3) -> Optional[float]:
    """Fraction of all relevant documents that were retrieved.

    Recall = |relevant ∩ retrieved| / |relevant in corpus|

    Args:
        retrieved_rows:       Rows returned by the retriever.
        resume_keywords:      Relevance signal.
        total_relevant_in_db: Estimated total relevant docs in the database.
                              Pass None to skip (returns None).
        threshold:            Keyword-overlap threshold.

    Returns:
        Recall ∈ [0, 1] if total_relevant_in_db is known, else None.
    """
    if total_relevant_in_db is None or total_relevant_in_db == 0:
        return None
    relevant_retrieved = sum(
        1 for row in retrieved_rows
        if _keyword_relevance(
            " ".join([str(row[0] or ""), str(row[7] or ""), " ".join(row[8] or [])]),
            resume_keywords
        ) >= threshold
    )
    return relevant_retrieved / total_relevant_in_db


def faithfulness(answer: str, context_rows: list) -> float:
    """Heuristic faithfulness score — fraction of answer sentences supported by context.

    A sentence is considered 'supported' if any significant word in it
    appears in the combined context text.

    Args:
        answer:       LLM-generated answer string.
        context_rows: Retrieved DB rows used as RAG context.

    Returns:
        Score ∈ [0, 1] (1 = fully grounded, 0 = no overlap with context).
    """
    context_blob = " ".join([
        " ".join([str(row[0] or ""), str(row[7] or ""), " ".join(row[8] or [])])
        for row in context_rows
    ]).lower()

    sentences = [s.strip() for s in re.split(r'[.!?\n]', answer) if len(s.strip()) > 20]
    if not sentences:
        return 1.0  # Nothing to verify

    supported = 0
    for sent in sentences:
        words = [w for w in sent.lower().split() if len(w) > 4]
        if not words:
            continue
        if any(w in context_blob for w in words):
            supported += 1

    return supported / len(sentences)


# ── Convenience: evaluate a full RAG run ─────────────────────────────────────

def evaluate_rag_run(
    retrieved_rows: list,
    resume_text: str,
    answer: str,
    model,
    k_ndcg: int = 10,
    k_hit: int = 5,
    relevance_threshold: float = 0.3,
    total_relevant_in_db: Optional[int] = None,
) -> dict:
    """Compute all available RAG metrics for a single retrieval + generation run.

    Args:
        retrieved_rows:       Ordered DB rows from get_similar().
        resume_text:          Plain-text resume (used as keyword source).
        answer:               LLM-generated recommendation text.
        model:                SentenceTransformer model for answer_relevance.
        k_ndcg:               K for NDCG (default 10).
        k_hit:                K for Hit Rate (default 5).
        relevance_threshold:  Keyword-overlap threshold for binary relevance.
        total_relevant_in_db: Optional — enables context recall.

    Returns:
        Dict of metric_name → float value.
    """
    # Extract keywords from resume text (words > 4 chars, deduplicated)
    keywords = list({
        w.lower() for w in resume_text.split()
        if len(w) > 4 and w.isalpha()
    })

    metrics: dict[str, float | None] = {}

    metrics["mrr"] = reciprocal_rank(retrieved_rows, keywords, relevance_threshold)
    metrics[f"ndcg@{k_ndcg}"] = ndcg_at_k(retrieved_rows, keywords, k=k_ndcg)
    metrics[f"hit_rate@{k_hit}"] = hit_rate_at_k(retrieved_rows, keywords, k=k_hit, threshold=relevance_threshold)
    metrics["context_precision"] = context_precision(retrieved_rows, keywords, relevance_threshold)
    metrics["context_recall"] = context_recall(retrieved_rows, keywords, total_relevant_in_db, relevance_threshold)
    metrics["faithfulness"] = faithfulness(answer, retrieved_rows)
    metrics["answer_relevance"] = answer_relevance(resume_text[:512], answer, model)

    return metrics


def print_metrics(metrics: dict) -> None:
    """Pretty-print a metrics dict to stdout."""
    print("\n" + "=" * 50)
    print("  RAG EVALUATION METRICS")
    print("=" * 50)
    for name, value in metrics.items():
        if value is None:
            print(f"  {name:<25} N/A  (ground-truth count not provided)")
        else:
            print(f"  {name:<25} {value:.4f}")
    print("=" * 50 + "\n")
