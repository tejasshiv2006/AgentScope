from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class TraceTelemetry:
    execution_status: str
    total_latency_ms: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost_usd: Decimal
    retry_count: int


def _to_int(value: Any, default: int = 0) -> int:
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_decimal(value: Any, default: str = "0") -> Decimal:
    if value is None:
        return Decimal(default)
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except Exception:
        return Decimal(default)


def collect_trace_telemetry(trace: Any) -> TraceTelemetry:
    input_tokens = _to_int(getattr(trace, "input_tokens", 0))
    output_tokens = _to_int(getattr(trace, "output_tokens", 0))
    raw_total = getattr(trace, "total_tokens", None)
    total_tokens = _to_int(raw_total, default=input_tokens + output_tokens)

    return TraceTelemetry(
        execution_status=(getattr(trace, "execution_status", None) or "unknown").strip().lower(),
        total_latency_ms=max(0, _to_int(getattr(trace, "total_latency_ms", 0))),
        input_tokens=max(0, input_tokens),
        output_tokens=max(0, output_tokens),
        total_tokens=max(0, total_tokens),
        estimated_cost_usd=max(Decimal("0"), _to_decimal(getattr(trace, "estimated_cost_usd", 0))),
        retry_count=max(0, _to_int(getattr(trace, "retry_count", 0))),
    )