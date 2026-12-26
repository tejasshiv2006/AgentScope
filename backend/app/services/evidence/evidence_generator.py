from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from sqlalchemy import select
from sqlalchemy.orm import Session


def _dedupe_key(trace_id: Any, source_type: str, title: str, is_conflicting: bool, is_missing: bool) -> Tuple[Any, ...]:
    return (str(trace_id), source_type, title, bool(is_conflicting), bool(is_missing))


class EvidenceGenerator:
    """Builds grounded Evidence records from Trace, ToolCall, and Evaluation data."""

    def generate_specs(
        self,
        trace: Any,
        tool_calls: Sequence[Any],
        evaluation: Any,
    ) -> List[Dict[str, Any]]:
        specs: List[Dict[str, Any]] = []
        claim_status = getattr(evaluation, "claim_status", None)
        response_text = getattr(trace, "agent_response", "") or ""
        trace_status = (getattr(trace, "execution_status", None) or "").lower()

        failed_tools: List[Any] = []
        for tc in tool_calls:
            tc_status = (getattr(tc, "status", None) or "").lower()
            err = getattr(tc, "error_message", None)
            output = getattr(tc, "output_payload", None)
            tool_name = getattr(tc, "tool_name", "unknown_tool")

            if tc_status in ("failed", "error") or err:
                failed_tools.append(tc)
                specs.append({
                    "source_type": "tool_call",
                    "title": "Failed tool execution: {0}".format(tool_name),
                    "finding_status": "failed",
                    "is_conflicting": False,
                    "is_missing": False,
                    "payload": {
                        "tool_call_id": str(getattr(tc, "id", "")),
                        "tool_name": tool_name,
                        "status": tc_status,
                        "error_message": err,
                        "output_payload": output,
                    },
                })
            else:
                specs.append({
                    "source_type": "tool_call",
                    "title": "Successful tool execution: {0}".format(tool_name),
                    "finding_status": "supported",
                    "is_conflicting": False,
                    "is_missing": False,
                    "payload": {
                        "tool_call_id": str(getattr(tc, "id", "")),
                        "tool_name": tool_name,
                        "status": tc_status,
                        "output_payload": output,
                    },
                })

        if claim_status == "false_success_claim" or (failed_tools and response_text):
            is_conflict = claim_status == "false_success_claim"
            specs.append({
                "source_type": "conversation",
                "title": "Agent response vs. tool execution outcome",
                "finding_status": "contradicted" if is_conflict else "needs_review",
                "is_conflicting": is_conflict,
                "is_missing": False,
                "payload": {
                    "trace_execution_status": trace_status,
                    "claim_status": claim_status,
                    "failed_tool_count": len(failed_tools),
                    "agent_response_excerpt": response_text[:500],
                },
            })

        if not tool_calls and claim_status in ("unverified_claim", "false_success_claim"):
            specs.append({
                "source_type": "policy",
                "title": "Missing tool-call reference evidence for claim",
                "finding_status": "missing_evidence",
                "is_conflicting": False,
                "is_missing": True,
                "payload": {"claim_status": claim_status},
            })

        return specs

    def persist_for_evaluation(
        self,
        db: Session,
        evidence_model: Any,
        trace: Any,
        tool_calls: Sequence[Any],
        evaluation: Any,
    ) -> List[Any]:
        specs = self.generate_specs(trace=trace, tool_calls=tool_calls, evaluation=evaluation)
        existing_rows = db.scalars(
            select(evidence_model).where(evidence_model.trace_id == trace.id)
        ).all()
        seen: Set[Tuple[Any, ...]] = {
            _dedupe_key(
                row.trace_id,
                row.source_type,
                row.title,
                getattr(row, "is_conflicting", False),
                getattr(row, "is_missing", False),
            )
            for row in existing_rows
        }

        created: List[Any] = []
        for spec in specs:
            key = _dedupe_key(
                trace.id,
                spec["source_type"],
                spec["title"],
                spec["is_conflicting"],
                spec["is_missing"],
            )
            if key in seen:
                continue
            seen.add(key)
            row = evidence_model(
                trace_id=trace.id,
                evaluation_id=getattr(evaluation, "id", None),
                source_type=spec["source_type"],
                title=spec["title"],
                finding_status=spec["finding_status"],
                is_conflicting=spec["is_conflicting"],
                is_missing=spec["is_missing"],
                payload=spec["payload"],
            )
            db.add(row)
            created.append(row)
        return created