from decimal import Decimal
from types import SimpleNamespace

from app.agent_engine.agent_runner import AgentRunner
from app.services.evaluation.groq_judge import GroqJudge, GroqJudgeResult
from app.services.evaluation.orchestrator import EvaluationOrchestrator


def _make_agent():
    return SimpleNamespace(
        id="agent-1",
        name="support-agent",
        framework="custom",
        model_name="llama-3.3-70b-versatile",
        assigned_role="Support",
        latency_threshold_ms=2000,
        cost_threshold_usd=Decimal("0.05"),
    )


def _make_trace(status="completed", latency_ms=500, cost="0.001", retries=0):
    return SimpleNamespace(
        id="trace-1",
        session_id="session-1",
        agent_id="agent-1",
        agent_version_id=None,
        user_input="Refund order O101",
        agent_response="Refunded order O101.",
        expected_outcome="Order O101 refunded",
        execution_status=status,
        total_latency_ms=latency_ms,
        input_tokens=50,
        output_tokens=30,
        total_tokens=80,
        estimated_cost_usd=Decimal(cost),
        retry_count=retries,
        is_demo=True,
    )


def test_deterministic_and_orchestrator_fallback(monkeypatch):
    def fake_evaluate(self, context):
        return GroqJudgeResult(
            available=False,
            engine_label="deterministic_fallback_groq_unavailable(llama-3.3-70b-versatile)",
            response_quality=50.0,
            goal_completion=50.0,
            claim_risk=60.0,
            claim_status="unverified",
            uncertainty_level="high",
            explanation="Groq unavailable in unit test",
        )

    monkeypatch.setattr(GroqJudge, "evaluate", fake_evaluate)
    runner = AgentRunner(orchestrator=EvaluationOrchestrator(judge=GroqJudge()))
    result = runner.evaluate_trace(_make_trace(), _make_agent())

    assert result.evaluation.status in {"passed", "failed"}
    assert result.evaluation.claim_status == "unverified"
    assert len(result.evaluation.scores) == 7