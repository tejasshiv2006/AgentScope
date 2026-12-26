from decimal import Decimal
from uuid import UUID
from typing import Optional
import traceback

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.agent_engine.agent_runner import AgentRunner
from app.database.session import get_db
from app.models import Evaluation, EvaluationScore, Trace, Agent, Evidence, Recommendation
from app.models.tool_call import ToolCall
from app.services.common import list_records
from app.services.evidence.evidence_generator import EvidenceGenerator
from app.services.recommendations.recommendation_generator import RecommendationGenerator


class RunEvaluationRequest(BaseModel):
    trace_id: UUID
    latency_threshold_ms: Optional[int] = Field(default=None, gt=0)


router = APIRouter(
    prefix="/api/evaluations",
    tags=["Evaluations"]
)


@router.get("")
def get_evaluations(
    skip: int = 0,
    limit: int = Query(50, ge=1, le=200),
    agent_id: Optional[UUID] = None,
    trace_id: Optional[UUID] = None,
    is_demo: Optional[bool] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return list_records(
        db,
        Evaluation,
        skip=skip,
        limit=limit,
        agent_id=agent_id,
        trace_id=trace_id,
        is_demo=is_demo,
        status=status
    )


@router.post("/run", status_code=201)
def run_evaluation(
    payload: RunEvaluationRequest,
    db: Session = Depends(get_db)
):
    # 1. Retrieve trace
    trace = db.query(Trace).filter(
        Trace.id == payload.trace_id
    ).first()

    if trace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trace not found."
        )

    # 2. Retrieve agent
    agent = db.query(Agent).filter(
        Agent.id == trace.agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found."
        )

    try:
        # 3. Execute evaluation engine
        run_result = AgentRunner().evaluate_trace(
            trace=trace,
            agent=agent,
            latency_threshold_override_ms=payload.latency_threshold_ms
        )

        ev_data = run_result.evaluation

        # 4. Normalize claim status
        claim_status_mapping = {
            "verified": "verified",
            "false_success_claim": "false_success_claim",
            "unverified": "unverified_claim",
            "unverified_claim": "unverified_claim",
            "no_claim": "no_claim"
        }

        normalized_claim_status = claim_status_mapping.get(
            ev_data.claim_status,
            "unverified_claim"
        )

        # 5. Normalize uncertainty level
        uncertainty_mapping = {
            "low": "confirmed",
            "medium": "likely",
            "high": "unverifiable",
            "confirmed": "confirmed",
            "likely": "likely",
            "unverifiable": "unverifiable"
        }

        normalized_uncertainty = uncertainty_mapping.get(
            ev_data.uncertainty_level,
            "unverifiable"
        )

        # 6. Create evaluation
        evaluation = Evaluation(
            trace_id=trace.id,
            agent_id=agent.id,
            agent_version_id=trace.agent_version_id,
            overall_score=ev_data.overall_score,
            status=ev_data.status,
            claim_status=normalized_claim_status,
            uncertainty_level=normalized_uncertainty,
            summary_explanation=ev_data.summary_explanation,
            evaluator_engine=ev_data.evaluator_engine,
            is_demo=trace.is_demo
        )

        db.add(evaluation)
        db.flush()

        # 7. Save evaluation scores
        score_rows = []

        for dim in ev_data.scores:
            row = EvaluationScore(
                evaluation_id=evaluation.id,
                dimension=dim.dimension,
                score=Decimal(f"{dim.score:.2f}"),
                weight=Decimal(f"{dim.weight:.2f}"),
                confidence=dim.confidence,
                explanation=dim.explanation
            )

            db.add(row)
            score_rows.append(row)

        # 8. Generate and persist grounded Evidence & deduplicated Recommendations
        tool_calls = db.query(ToolCall).filter(ToolCall.trace_id == trace.id).all()

        evidence_generator = EvidenceGenerator()
        evidence_specs = evidence_generator.generate_specs(
            trace=trace,
            tool_calls=tool_calls,
            evaluation=evaluation,
        )
        evidence_rows = evidence_generator.persist_for_evaluation(
            db=db,
            evidence_model=Evidence,
            trace=trace,
            tool_calls=tool_calls,
            evaluation=evaluation,
        )

        recommendation_generator = RecommendationGenerator()
        recommendation_rows = recommendation_generator.persist_for_evaluation(
            db=db,
            recommendation_model=Recommendation,
            agent_id=agent.id,
            evaluation=evaluation,
            evidence_specs=evidence_specs,
            is_demo=trace.is_demo,
        )

        # 9. Commit transaction
        db.commit()

        db.refresh(evaluation)
        for row in score_rows:
            db.refresh(row)
        for row in evidence_rows:
            db.refresh(row)
        for row in recommendation_rows:
            db.refresh(row)

        # 10. Return evaluation (response contract preserved)
        return {
            "evaluation": evaluation,
            "scores": score_rows
        }

    except SQLAlchemyError:
        db.rollback()
        traceback.print_exc()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist evaluation."
        )

    except Exception:
        db.rollback()
        traceback.print_exc()
        raise