from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.agent_engine.context_manager import EvaluationContext

from .claim_verifier import normalize_claim_assessment
from .deterministic import DimensionScore, evaluate_deterministic
from .groq_judge import GroqJudge

DEFAULT_WEIGHTS: dict[str, float] = {
    "execution_reliability": 0.30,
    "latency_efficiency": 0.15,
    "cost_efficiency": 0.15,
    "retry_stability": 0.10,
    "response_quality": 0.15,
    "goal_completion": 0.10,
    "claim_verification": 0.05,
}


@dataclass(frozen=True)
class OrchestratedEvaluation:
    overall_score: Decimal
    status: str
    claim_status: str
    uncertainty_level: str
    summary_explanation: str
    evaluator_engine: str
    scores: list[DimensionScore]


class EvaluationOrchestrator:
    def __init__(
        self,
        judge: GroqJudge | None = None,
        weights: dict[str, float] | None = None,
        pass_threshold: float = 70.0,
    ) -> None:
        self.judge = judge or GroqJudge()
        self.weights = dict(weights or DEFAULT_WEIGHTS)
        self.pass_threshold = pass_threshold

    def evaluate(self, context: EvaluationContext) -> OrchestratedEvaluation:
        scores = evaluate_deterministic(context, self.weights)
        judge_result = self.judge.evaluate(context)

        claim = normalize_claim_assessment(
            raw_claim_status=judge_result.claim_status,
            raw_uncertainty_level=judge_result.uncertainty_level,
            raw_claim_risk=judge_result.claim_risk,
            has_reference_evidence=False,
            judge_available=judge_result.available,
        )

        goal_conf = "estimated" if (judge_result.available and context.expected_outcome) else "low_confidence"
        goal_expl = (
            judge_result.explanation
            if context.expected_outcome
            else f"{judge_result.explanation} (No expected_outcome provided to verify goal completion.)"
        )

        scores.extend(
            [
                DimensionScore(
                    dimension="response_quality",
                    score=judge_result.response_quality,
                    weight=self.weights["response_quality"],
                    confidence="estimated" if judge_result.available else "fallback",
                    explanation=judge_result.explanation,
                ),
                DimensionScore(
                    dimension="goal_completion",
                    score=judge_result.goal_completion,
                    weight=self.weights["goal_completion"],
                    confidence=goal_conf,
                    explanation=goal_expl,
                ),
                DimensionScore(
                    dimension="claim_verification",
                    score=claim.claim_verification_score,
                    weight=self.weights["claim_verification"],
                    confidence="estimated" if judge_result.available else "fallback",
                    explanation=claim.explanation,
                ),
            ]
        )

        total_weight = sum(s.weight for s in scores) or 1.0
        weighted_sum = sum(s.score * s.weight for s in scores)
        overall = max(0.0, min(100.0, weighted_sum / total_weight))
        overall_dec = Decimal(f"{overall:.2f}")

        status = "passed" if overall >= self.pass_threshold else "failed"
        summary = (
            f"Overall score {overall_dec}/100 ({status}) using {judge_result.engine_label}. "
            f"Claim status: {claim.claim_status} (uncertainty: {claim.uncertainty_level}). "
            f"{judge_result.explanation}"
        )

        return OrchestratedEvaluation(
            overall_score=overall_dec,
            status=status,
            claim_status=claim.claim_status,
            uncertainty_level=claim.uncertainty_level,
            summary_explanation=summary,
            evaluator_engine=judge_result.engine_label,
            scores=scores,
        )