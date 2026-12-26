from __future__ import annotations

from typing import Any, Dict, List, Sequence, Set, Tuple
from sqlalchemy import select
from sqlalchemy.orm import Session


class RecommendationGenerator:
    """Builds justified, deduplicated Recommendation records from evaluation findings."""

    def generate_specs(
        self,
        evaluation: Any,
        evidence_specs: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        specs: List[Dict[str, Any]] = []
        claim_status = getattr(evaluation, "claim_status", None)
        has_conflict = any(bool(e.get("is_conflicting")) for e in evidence_specs)
        has_failed_tool = any(e.get("finding_status") == "failed" for e in evidence_specs)
        has_missing = any(bool(e.get("is_missing")) for e in evidence_specs)

        if claim_status == "false_success_claim" or has_conflict:
            specs.append({
                "category": "Reliability",
                "title": "Prevent false success claims on failed actions",
                "description": (
                    "The agent reported success despite failed or conflicting tool execution. "
                    "Require confirmed tool success before communicating completion."
                ),
                "priority": "high",
                "status": "pending",
            })
        elif has_failed_tool:
            specs.append({
                "category": "Tool Usage",
                "title": "Improve tool failure handling",
                "description": (
                    "One or more tool calls failed during execution. Surface errors accurately "
                    "and handle retries or fallback responses explicitly."
                ),
                "priority": "high",
                "status": "pending",
            })

        if has_missing or claim_status == "unverified_claim":
            specs.append({
                "category": "Accuracy",
                "title": "Improve claim verification with grounding evidence",
                "description": (
                    "Claims lacked supporting reference evidence in the trace. Verify facts "
                    "against retrieved records before presenting them as confirmed."
                ),
                "priority": "medium",
                "status": "pending",
            })

        return specs

    def persist_for_evaluation(
        self,
        db: Session,
        recommendation_model: Any,
        agent_id: Any,
        evaluation: Any,
        evidence_specs: Sequence[Dict[str, Any]],
        is_demo: bool = False,
    ) -> List[Any]:
        specs = self.generate_specs(evaluation=evaluation, evidence_specs=evidence_specs)
        existing_rows = db.scalars(
            select(recommendation_model).where(recommendation_model.agent_id == agent_id)
        ).all()
        seen: Set[Tuple[str, str]] = {
            (getattr(row, "category", ""), getattr(row, "title", ""))
            for row in existing_rows
        }

        created: List[Any] = []
        for spec in specs:
            key = (spec["category"], spec["title"])
            if key in seen:
                continue
            seen.add(key)
            row = recommendation_model(
                agent_id=agent_id,
                evaluation_id=getattr(evaluation, "id", None),
                category=spec["category"],
                title=spec["title"],
                description=spec["description"],
                priority=spec["priority"],
                status=spec["status"],
                is_demo=is_demo,
            )
            db.add(row)
            created.append(row)
        return created