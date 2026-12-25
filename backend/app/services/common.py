from typing import Any
from sqlalchemy import select, func, desc

def columns(model):
    return {c.key for c in model.__table__.columns}

def create_record(db, model, values: dict[str, Any]):
    allowed = columns(model) - {"id", "created_at", "updated_at", "started_at", "ended_at", "recorded_at", "called_at", "total_tokens"}
    obj = model(**{k: v for k, v in values.items() if k in allowed})
    db.add(obj)
    db.flush()
    return obj

def list_records(db, model, *, skip=0, limit=50, is_demo=None, agent_id=None, status=None, trace_id=None, session_id=None):
    stmt = select(model)
    cols = columns(model)
    if is_demo is not None and "is_demo" in cols: stmt = stmt.where(model.is_demo == is_demo)
    if agent_id is not None and "agent_id" in cols: stmt = stmt.where(model.agent_id == agent_id)
    if status is not None:
        field = "review_status" if "review_status" in cols else "status"
        if field in cols: stmt = stmt.where(getattr(model, field) == status)
    if trace_id is not None and "trace_id" in cols: stmt = stmt.where(model.trace_id == trace_id)
    if session_id is not None and "session_id" in cols: stmt = stmt.where(model.session_id == session_id)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    order = next((getattr(model, x) for x in ("created_at", "started_at", "recorded_at", "called_at") if x in cols), None)
    if order is not None: stmt = stmt.order_by(desc(order))
    return {"items": db.scalars(stmt.offset(skip).limit(limit)).all(), "total": total, "skip": skip, "limit": limit}
