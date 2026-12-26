from datetime import datetime,timezone
from uuid import UUID
from typing import Any
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database.session import get_db
from app.models import Recommendation
from app.services.common import list_records

router=APIRouter(prefix="/api/recommendations",tags=["Recommendations"])
@router.get("")
def get_recommendations(
    skip:int=0,
    limit:int=Query(50,ge=1,le=200),
    agent_id:Optional[UUID]=None,
    is_demo: Optional[bool]=None,
    status:Optional[str]=None,
    priority:Optional[str]=None,
    db:Session=Depends(get_db)):
    result=list_records(db,Recommendation,skip=skip,limit=limit,agent_id=agent_id,is_demo=is_demo,status=status)
    if priority: result["items"]=[x for x in result["items"] if x.priority==priority]; result["total"]=len(result["items"])
    return result

@router.patch("/{recommendation_id}")
def patch_recommendation(recommendation_id:UUID,payload:dict[str,Any],db:Session=Depends(get_db)):
    obj=db.get(Recommendation,recommendation_id)
    if not obj: raise HTTPException(404,"Recommendation not found")
    for k,v in payload.items():
        if k in {"category","title","description","priority","status"}: setattr(obj,k,v)
    obj.updated_at=datetime.now(timezone.utc); db.commit(); db.refresh(obj); return obj
