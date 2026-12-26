from typing import Any
from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional
from app.database.session import get_db
from app.models import Agent,AgentSession,Trace,Span,ToolCall
from app.services.common import create_record,list_records

router=APIRouter(prefix="/api/traces",tags=["Traces"])
@router.get("")
def get_traces(
    skip:int=0,
    limit:int=Query(50,ge=1,le=200),
    agent_id:Optional[UUID]=None,
    session_id:Optional[UUID]=None,
    is_demo:Optional[bool]=None,
    execution_status:Optional[str]=None,
    db:Session=Depends(get_db)):

    result=list_records(db,Trace,skip=skip,limit=limit,agent_id=agent_id,session_id=session_id,is_demo=is_demo)
    if execution_status is not None: result["items"]=[x for x in result["items"] if x.execution_status==execution_status]; result["total"]=len(result["items"])
    return result

@router.post("/ingest",status_code=201)
def ingest_trace(payload:dict[str,Any],db:Session=Depends(get_db)):
    try:
        data=dict(payload); spans=data.pop("spans",[]) or []; calls=data.pop("tool_calls",[]) or []; trace_data=data.pop("trace",None)
        if isinstance(trace_data,dict): data={**trace_data,**data}
        if not data.get("session_id") or not data.get("agent_id"): raise HTTPException(422,"session_id and agent_id are required")
        if not db.get(AgentSession,data["session_id"]): raise HTTPException(404,"Session not found")
        if not db.get(Agent,data["agent_id"]): raise HTTPException(404,"Agent not found")
        obj=create_record(db,Trace,data); db.flush(); span_refs={}
        for item in spans:
            item=dict(item); parent_ref=item.pop("parent_ref",None); item["trace_id"]=obj.id
            parent_id=span_refs.get(parent_ref) if parent_ref is not None else item.get("parent_span_id")
            if parent_id: item["parent_span_id"]=parent_id
            span=create_record(db,Span,item)
            if item.get("ref") is not None: span_refs[item["ref"]]=span.id
        for item in calls: item=dict(item); item["trace_id"]=obj.id; create_record(db,ToolCall,item)
        db.commit(); db.refresh(obj); return {"message":"Trace ingested successfully","trace":obj}
    except HTTPException: db.rollback(); raise
    except Exception as exc: db.rollback(); raise HTTPException(400,detail=str(exc))

@router.get("/{trace_id}")
def get_trace(trace_id:UUID,db:Session=Depends(get_db)):
    obj=db.get(Trace,trace_id)
    if not obj: raise HTTPException(404,"Trace not found")
    return {"trace":obj,"spans":db.scalars(select(Span).where(Span.trace_id==trace_id)).all(),"tool_calls":db.scalars(select(ToolCall).where(ToolCall.trace_id==trace_id)).all()}
