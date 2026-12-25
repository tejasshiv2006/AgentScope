from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.session import get_db

router = APIRouter(tags=["Health"])
@router.get("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status":"healthy", "application":"AgentScope", "database":"connected"}
    except Exception:
        raise HTTPException(status_code=503, detail={"status":"unhealthy", "application":"AgentScope", "database":"disconnected"})
