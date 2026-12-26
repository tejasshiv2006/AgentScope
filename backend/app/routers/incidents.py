from datetime import datetime,timezone
from uuid import UUID
from typing import Any
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database.session import get_db
from app.models import Incident
from app.services.common import list_records

router=APIRouter(prefix="/api/incidents",tags=["Incidents"])
@router.get("")
def get_incidents(
    skip:int=0,
    limit:int=Query(50,ge=1,le=200),
    agent_id:Optional[UUID]=None,
    is_demo:Optional[bool]=None,
    status:Optional[str]=None,
    severity:Optional[str]=None,
    db:Session=Depends(get_db)):

    result=list_records(db,Incident,skip=skip,limit=limit,agent_id=agent_id,is_demo=is_demo,status=status)
    if severity: result["items"]=[x for x in result["items"] if x.severity==severity]; result["total"]=len(result["items"])
    return result

@router.patch("/{incident_id}")
def patch_incident(incident_id:UUID,payload:dict[str,Any],db:Session=Depends(get_db)):
    obj=db.get(Incident,incident_id)
    if not obj: raise HTTPException(404,"Incident not found")
    for k,v in payload.items():
        if k in {"severity","failure_category","root_cause_explanation","recommended_action","review_status"}: setattr(obj,k,v)
    obj.updated_at=datetime.now(timezone.utc); db.commit(); db.refresh(obj); return obj
