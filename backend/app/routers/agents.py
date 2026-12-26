from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database.session import get_db
from app.schemas.agent import AgentCreate, AgentResponse, AgentDetailResponse, AgentListResponse
from app.services import agent_service

router=APIRouter(prefix="/api/agents", tags=["Agents"])

@router.post("", status_code=201)
def create_agent(payload: AgentCreate, db: Session=Depends(get_db)):
    try:
        obj=agent_service.create_agent(db,payload); result=agent_service.get_agent_by_id(db,obj.id)
        agent=AgentResponse.model_validate(result["agent"])
        return {"message":"Agent created successfully", "agent":AgentDetailResponse(**agent.model_dump(), versions=result["versions"])}
    except Exception as exc:
        db.rollback(); raise HTTPException(400, detail=str(exc))
    
@router.get("", response_model=AgentListResponse)
def list_agents(
    skip:int=Query(0,ge=0), 
    limit:int=Query(20,ge=1,le=100), 
    is_demo:Optional[bool]=None, 
    status:Optional[str]=None, 
    search:Optional[str]=None, 
    db:Session=Depends(get_db)):
    return agent_service.get_agents(db,skip,limit,is_demo,status,search)

# Keep /compare before /{agent_id} to avoid treating 'compare' as a UUID.
@router.get("/compare")
def compare_agents(agent_ids:list[UUID]=Query(...), db:Session=Depends(get_db)):
    try: return {"agents":agent_service.compare_agents(db,agent_ids)}
    except ValueError as exc: raise HTTPException(400,detail=str(exc))

@router.get("/{agent_id}")
def get_agent(agent_id:UUID, db:Session=Depends(get_db)):
    result=agent_service.get_agent_by_id(db,agent_id)
    if not result: raise HTTPException(404,"Agent not found")
    agent=AgentResponse.model_validate(result["agent"])
    return AgentDetailResponse(**agent.model_dump(),versions=result["versions"])
