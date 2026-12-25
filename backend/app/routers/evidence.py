from uuid import UUID
from fastapi import APIRouter,Depends,Query
from sqlalchemy.orm import Session
from sqlalchemy import select,func
from app.database.session import get_db
from app.models import Evidence
router=APIRouter(prefix="/api/evidence",tags=["Evidence"])
@router.get("")
def get_evidence(skip:int=0,limit:int=Query(50,ge=1,le=200),trace_id:UUID|None=None,evaluation_id:UUID|None=None,incident_id:UUID|None=None,finding_status:str|None=None,db:Session=Depends(get_db)):
    stmt=select(Evidence)
    for field,value in (("trace_id",trace_id),("evaluation_id",evaluation_id),("incident_id",incident_id),("finding_status",finding_status)):
        if value is not None: stmt=stmt.where(getattr(Evidence,field)==value)
    total=db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items=db.scalars(stmt.order_by(Evidence.recorded_at.desc()).offset(skip).limit(limit)).all()
    return {"items":items,"total":total,"skip":skip,"limit":limit}
