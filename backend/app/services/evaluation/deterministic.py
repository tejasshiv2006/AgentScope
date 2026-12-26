from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.agent_engine.context_manager import EvaluationContext

SUCCESS_STATUSES = {"success", "succeeded", "completed"}


@dataclass(frozen=True)
class DimensionScore:
    dimension: str
    score: float
    weight: float
    confidence: str
    explanation: str

    def to_dict(self) -> dict[str, object]:
        return {
            "dimension": self.dimension,
            "score": round(self.score, 2),
            "weight": round(self.weight, 2),
            "confidence": self.confidence,
            "explanation": self.explanation,
        }


def _clamp_0_100(value: float) -> float:
    return max(0.0, min(100.0, value))


def evaluate_deterministic(
    context: EvaluationContext,
    weights: dict[str, float],
) -> list[DimensionScore]:
    t = context.telemetry

    # 1. Execution reliability
    if t.execution_status in SUCCESS_STATUSES:
        exec_score = 100.0
        exec_explanation = f"Execution status '{t.execution_status}' indicates completion."
    elif t.execution_status in {"partial", "degraded", "timeout"}:
        exec_score = 40.0
        exec_explanation = f"Execution status '{t.execution_status}' indicates degraded completion."
    else:
        exec_score = 10.0
        exec_explanation = f"Execution status '{t.execution_status}' indicates failure."

    # 2. Latency efficiency
    threshold_ms = context.latency_threshold_ms
    if threshold_ms is None or threshold_ms <= 0:
        latency_score = 75.0
        latency_conf = "estimated"
        latency_explanation = "No positive latency threshold configured; assigned neutral baseline."
    elif t.total_latency_ms <= threshold_ms:
        latency_score = 100.0
        latency_conf = "confirmed"
        latency_explanation = (
            f"Latency {t.total_latency_ms}ms is within threshold {threshold_ms}ms."
        )
    else:
        ratio = t.total_latency_ms / threshold_ms
        latency_score = _clamp_0_100(100.0 / ratio)
        latency_conf = "confirmed"
        latency_explanation = (
            f"Latency {t.total_latency_ms}ms exceeded threshold {threshold_ms}ms "
            f"({ratio:.2f}x)."
        )

    # 3. Cost efficiency
    threshold_cost = context.cost_threshold_usd
    if threshold_cost is None or threshold_cost <= Decimal("0"):
        cost_score = 75.0
        cost_conf = "estimated"
        cost_explanation = "No positive cost threshold configured; assigned neutral baseline."
    elif t.estimated_cost_usd <= threshold_cost:
        cost_score = 100.0
        cost_conf = "confirmed"
        cost_explanation = (
            f"Cost ${t.estimated_cost_usd} is within threshold ${threshold_cost}."
        )
    else:
        ratio = float(t.estimated_cost_usd / threshold_cost)
        cost_score = _clamp_0_100(100.0 / ratio)
        cost_conf = "confirmed"
        cost_explanation = (
            f"Cost ${t.estimated_cost_usd} exceeded threshold ${threshold_cost} "
            f"({ratio:.2f}x)."
        )

    # 4. Retry stability
    retry_score = _clamp_0_100(100.0 - (t.retry_count * 20.0))
    retry_explanation = (
        "No retries required."
        if t.retry_count == 0
        else f"Observed {t.retry_count} retry/retries; penalized stability score."
    )

    return [
        DimensionScore(
            dimension="execution_reliability",
            score=_clamp_0_100(exec_score),
            weight=weights["execution_reliability"],
            confidence="confirmed",
            explanation=exec_explanation,
        ),
        DimensionScore(
            dimension="latency_efficiency",
            score=latency_score,
            weight=weights["latency_efficiency"],
            confidence=latency_conf,
            explanation=latency_explanation,
        ),
        DimensionScore(
            dimension="cost_efficiency",
            score=cost_score,
            weight=weights["cost_efficiency"],
            confidence=cost_conf,
            explanation=cost_explanation,
        ),
        DimensionScore(
            dimension="retry_stability",
            score=retry_score,
            weight=weights["retry_stability"],
            confidence="confirmed",
            explanation=retry_explanation,
        ),
    ]