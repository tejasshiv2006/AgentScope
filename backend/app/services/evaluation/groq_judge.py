from __future__ import annotations

import json
import os
from dataclasses import dataclass
from app.core.config import settings
from typing import Any

from app.agent_engine.context_manager import EvaluationContext

DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"


@dataclass(frozen=True)
class GroqJudgeResult:
    available: bool
    engine_label: str
    response_quality: float
    goal_completion: float
    claim_risk: float
    claim_status: str
    uncertainty_level: str
    explanation: str
    error: str | None = None


def _clamp_score(value: Any, default: float) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    return max(0.0, min(100.0, num))


def _fallback_result(model_name: str, reason: str) -> GroqJudgeResult:
    return GroqJudgeResult(
        available=False,
        engine_label=f"deterministic_fallback_groq_unavailable({model_name})",
        response_quality=50.0,
        goal_completion=50.0,
        claim_risk=60.0,
        claim_status="unverified",
        uncertainty_level="high",
        explanation=f"Fallback evaluation used because Groq judge was unavailable: {reason}",
        error=reason,
    )


class GroqJudge:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 20.0,
        client: Any = None,
    ) -> None:
        self.api_key = (
            api_key if api_key is not None
            else settings.GROQ_API_KEY
        ).strip()

        self.model = (
            model if model is not None
            else settings.GROQ_MODEL
        ).strip()

        self.timeout_seconds = timeout_seconds
        self._client = client

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        from groq import Groq  # Imported lazily so tests without live SDK/key stay fast

        self._client = Groq(api_key=self.api_key, timeout=self.timeout_seconds)
        return self._client

    def evaluate(self, context: EvaluationContext) -> GroqJudgeResult:
        if not self.api_key and self._client is None:
            return _fallback_result(self.model, "GROQ_API_KEY is missing")

        expected_text = (
            context.expected_outcome
            if context.expected_outcome
            else "Not provided (do not claim verified goal completion)."
        )
        system_prompt = (
            "You are an AI agent evaluation judge. Return ONLY valid JSON with keys: "
            "response_quality (0-100), goal_completion (0-100), claim_risk (0-100), "
            "claim_status ('verified'|'unverified'|'contradicted'), "
            "uncertainty_level ('low'|'medium'|'high'), explanation (string). "
            "Never claim factual verification without supplied reference evidence."
        )
        user_prompt = (
            f"Agent: {context.agent_name} ({context.model_name})\n"
            f"User input: {context.user_input}\n"
            f"Agent response: {context.agent_response}\n"
            f"Expected outcome: {expected_text}\n"
            f"Execution status: {context.telemetry.execution_status}"
        )

        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                temperature=0.0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content or ""
            payload = json.loads(content)
            if not isinstance(payload, dict):
                return _fallback_result(self.model, "LLM response JSON was not an object")

            return GroqJudgeResult(
                available=True,
                engine_label=f"groq_hybrid_v1:{self.model}",
                response_quality=_clamp_score(payload.get("response_quality"), 50.0),
                goal_completion=_clamp_score(payload.get("goal_completion"), 50.0),
                claim_risk=_clamp_score(payload.get("claim_risk"), 50.0),
                claim_status=str(payload.get("claim_status") or "unverified"),
                uncertainty_level=str(payload.get("uncertainty_level") or "medium"),
                explanation=str(payload.get("explanation") or "Groq evaluation completed."),
            )
        except json.JSONDecodeError:
            return _fallback_result(self.model, "invalid JSON from Groq")
        except Exception as exc:
            err_name = exc.__class__.__name__
            return _fallback_result(self.model, f"{err_name}: {exc}")