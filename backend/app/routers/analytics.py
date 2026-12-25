from uuid import UUID
from fastapi import APIRouter,Depends,Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.analytics_service import dashboard_data,trends_data

router=APIRouter(prefix="/api/analytics",tags=["Analytics"])

@router.get("/dashboard")
def dashboard(is_demo:bool|None=None,db:Session=Depends(get_db)): return dashboard_data(db,is_demo)

@router.get("/trends")
def trends(days:int=Query(30,ge=1,le=365),is_demo:bool|None=None,agent_id:UUID|None=None,db:Session=Depends(get_db)): return trends_data(db,days,is_demo,agent_id)
