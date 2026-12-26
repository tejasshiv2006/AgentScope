from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Optional

from .trace_collector import TraceTelemetry, collect_trace_telemetry


@dataclass(frozen=True)
class EvaluationContext:
    trace_id: Any
    session_id: Any
    agent_id: Any
    agent_version_id: Any
    agent_name: str
    framework: str
    model_name: str
    assigned_role: str
    user_input: str
    agent_response: str
    expected_outcome: Optional[str]
    latency_threshold_ms: Optional[int]
    cost_threshold_usd: Optional[Decimal]
    is_demo: bool
    telemetry: TraceTelemetry


def build_evaluation_context(
    trace: Any,
    agent: Any,
    latency_threshold_override_ms: int | None = None,
) -> EvaluationContext:
    telemetry = collect_trace_telemetry(trace)

    if latency_threshold_override_ms is not None:
        latency_threshold: int | None = latency_threshold_override_ms
    else:
        raw_lat = getattr(agent, "latency_threshold_ms", None)
        latency_threshold = int(raw_lat) if raw_lat is not None else None

    raw_cost = getattr(agent, "cost_threshold_usd", None)
    cost_threshold = Decimal(str(raw_cost)) if raw_cost is not None else None

    return EvaluationContext(
        trace_id=trace.id,
        session_id=trace.session_id,
        agent_id=agent.id,
        agent_version_id=getattr(trace, "agent_version_id", None),
        agent_name=getattr(agent, "name", "unknown-agent"),
        framework=getattr(agent, "framework", "unknown"),
        model_name=getattr(agent, "model_name", "unknown"),
        assigned_role=getattr(agent, "assigned_role", "") or "",
        user_input=getattr(trace, "user_input", "") or "",
        agent_response=getattr(trace, "agent_response", "") or "",
        expected_outcome=getattr(trace, "expected_outcome", None),
        latency_threshold_ms=latency_threshold,
        cost_threshold_usd=cost_threshold,
        is_demo=bool(getattr(trace, "is_demo", False)),
        telemetry=telemetry,
    )