from decimal import Decimal
from uuid import UUID
from typing import Any
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.database.session import get_db
from app.models import Evaluation,EvaluationScore,Trace,Agent
from app.services.common import create_record,list_records

router=APIRouter(prefix="/api/evaluations",tags=["Evaluations"])

@router.get("")
def get_evaluations(skip:int=0,limit:int=Query(50,ge=1,le=200),agent_id:UUID|None=None,trace_id:UUID|None=None,is_demo:bool|None=None,status:str|None=None,db:Session=Depends(get_db)):
    return list_records(db,Evaluation,skip=skip,limit=limit,agent_id=agent_id,trace_id=trace_id,is_demo=is_demo,status=status)

@router.post("/run",status_code=201)
def run_evaluation(payload:dict[str,Any],db:Session=Depends(get_db)):
    try:
        tid=payload.get("trace_id")
        if not tid: raise HTTPException(422,"trace_id is required")
        trace=db.get(Trace,tid)
        if not trace: raise HTTPException(404,"Trace not found")
        agent=db.get(Agent,trace.agent_id); limit=payload.get("latency_threshold_ms",agent.latency_threshold_ms if agent else None)
        success=(trace.execution_status or "").lower() in {"success","succeeded","completed"}; latency_ok=limit is None or (trace.total_latency_ms or 0)<=limit
        score=Decimal("100.00") if success and latency_ok else Decimal("50.00") if success or latency_ok else Decimal("0.00")
        ev=create_record(db,Evaluation,{"trace_id":trace.id,"agent_id":trace.agent_id,"agent_version_id":trace.agent_version_id,"overall_score":score,"status":"passed" if score>=70 else "failed","claim_status":"unverified","uncertainty_level":"estimated","summary_explanation":"Baseline evaluation based on execution status and configured latency threshold; not an LLM judge.","evaluator_engine":"agentscope_baseline_v1","is_demo":trace.is_demo})
        create_record(db,EvaluationScore,{"evaluation_id":ev.id,"dimension":"execution_reliability","score":score,"weight":Decimal("1.00"),"confidence":"estimated","explanation":"Score derived from trace execution status and latency threshold."})
        db.commit(); db.refresh(ev); scores=db.scalars(select(EvaluationScore).where(EvaluationScore.evaluation_id==ev.id)).all(); return {"evaluation":ev,"scores":scores}
    except HTTPException: db.rollback(); raise
    except Exception as exc: db.rollback(); raise HTTPException(400,detail=str(exc))
