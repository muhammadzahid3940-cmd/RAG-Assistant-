import re
from collections import Counter

STOPWORDS = frozenset(
    "a an and are as at be but by for from has have he her his i if in is it its "
    "me my of on or our she so that the their them they this to was we were what "
    "when where which who will with you your".split()
)


def _tokens(text: str) -> list[str]:
    return [
        t for t in re.findall(r"[a-z0-9']+", text.lower())
        if t not in STOPWORDS and len(t) > 1
    ]


def faithfulness(answer: str, context: str) -> float:
    if not answer or not context:
        return 0.0
    a = set(_tokens(answer))
    c = set(_tokens(context))
    if not a:
        return 0.0
    return round(len(a & c) / len(a), 4)


def hallucination_rate(answer: str, context: str) -> float:
    return round(1.0 - faithfulness(answer, context), 4)


def score_distribution(scores: list[float]) -> dict:
    if not scores:
        return {"count": 0, "mean": 0.0, "min": 0.0, "max": 0.0}
    return {
        "count": len(scores),
        "mean": round(sum(scores) / len(scores), 4),
        "min": round(min(scores), 4),
        "max": round(max(scores), 4),
    }


def kpi_summary(records: list[dict]) -> dict:
    if not records:
        return {}
    n = len(records)
    return {
        "queries": n,
        "avg_latency_ms": round(sum(r["total_ms"] for r in records) / n, 1),
        "avg_retrieval_score": round(sum(r["mean_score"] for r in records) / n, 4),
        "avg_faithfulness": round(sum(r["faithfulness"] for r in records) / n, 4),
        "hallucination_proxy": round(100.0 - 100.0 * sum(r["faithfulness"] for r in records) / n, 1),
        "flagged": sum(1 for r in records if r.get("quality_flag") == "review"),
    }
