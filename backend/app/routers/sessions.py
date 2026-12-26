from typing import Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database.session import get_db
from app.models import Agent, AgentSession, Conversation
from app.services.common import create_record, list_records

router=APIRouter(prefix="/api/sessions",tags=["Sessions"])
@router.get("")
def get_sessions(
    skip:int=0,
    limit:int=Query(50,ge=1,le=200),
    agent_id:Optional[UUID]=None,
    is_demo:Optional[bool]=None,
    status:Optional[str]=None,
    db:Session=Depends(get_db)):
    return list_records(db,AgentSession,skip=skip,limit=limit,agent_id=agent_id,is_demo=is_demo,status=status)

@router.post("",status_code=201)
def create_session(payload:dict[str,Any],db:Session=Depends(get_db)):
    try:
        data=dict(payload); messages=data.pop("conversations",data.pop("messages",[])) or []; aid=data.get("agent_id")
        if not aid or not db.get(Agent,aid): raise HTTPException(404,"Agent not found")
        obj=create_record(db,AgentSession,data)
        for i,msg in enumerate(messages): create_record(db,Conversation,{"session_id":obj.id,"role":msg.get("role","user"),"content":msg.get("content",""),"sequence_index":msg.get("sequence_index",i)})
        db.commit(); db.refresh(obj); return obj
    except HTTPException: db.rollback(); raise
    except Exception as exc: db.rollback(); raise HTTPException(400,detail=str(exc))
