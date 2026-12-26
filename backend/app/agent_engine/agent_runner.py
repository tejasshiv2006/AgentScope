from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.services.evaluation.orchestrator import EvaluationOrchestrator, OrchestratedEvaluation

from .context_manager import EvaluationContext, build_evaluation_context


@dataclass(frozen=True)
class EvaluationRunResult:
    context: EvaluationContext
    evaluation: OrchestratedEvaluation


class AgentRunner:
    """Coordinates evaluation of already-persisted execution traces."""

    def __init__(self, orchestrator: EvaluationOrchestrator | None = None) -> None:
        self._orchestrator = orchestrator or EvaluationOrchestrator()

    def evaluate_trace(
        self,
        trace: Any,
        agent: Any,
        latency_threshold_override_ms: int | None = None,
    ) -> EvaluationRunResult:
        context = build_evaluation_context(
            trace=trace,
            agent=agent,
            latency_threshold_override_ms=latency_threshold_override_ms,
        )
        orchestrated = self._orchestrator.evaluate(context)
        return EvaluationRunResult(context=context, evaluation=orchestrated)