from datetime import datetime,timezone,timedelta
from sqlalchemy import select,func
from app.models import Agent,AgentSession,Trace,Evaluation,Incident,Recommendation

def dashboard_data(db,is_demo=None):
    def count(model,where=None):
        stmt=select(func.count()).select_from(model)
        if is_demo is not None and "is_demo" in {c.key for c in model.__table__.columns}: stmt=stmt.where(model.is_demo==is_demo)
        if where is not None: stmt=stmt.where(where)
        return db.scalar(stmt) or 0
    stmt=select(func.avg(Trace.total_latency_ms))
    if is_demo is not None: stmt=stmt.where(Trace.is_demo==is_demo)
    avg=db.scalar(stmt)
    return {"total_agents":count(Agent,Agent.status=="active"),"total_sessions":count(AgentSession),"total_traces":count(Trace),"successful_executions":count(Trace,Trace.execution_status.in_(["success","succeeded","completed"])),"failed_executions":count(Trace,Trace.execution_status.in_(["failed","error"])),"total_evaluations":count(Evaluation),"total_incidents":count(Incident),"open_incidents":count(Incident,Incident.review_status=="open"),"total_recommendations":count(Recommendation),"average_latency_ms":float(avg) if avg is not None else 0}
def trends_data(db,days=30,is_demo=None,agent_id=None):
    since=datetime.now(timezone.utc)-timedelta(days=days)
    stmt=select(func.date(Trace.created_at).label("date"),func.count(Trace.id).label("total_traces"),func.avg(Trace.total_latency_ms).label("average_latency_ms")).where(Trace.created_at>=since)
    if is_demo is not None: stmt=stmt.where(Trace.is_demo==is_demo)
    if agent_id is not None: stmt=stmt.where(Trace.agent_id==agent_id)
    rows=db.execute(stmt.group_by(func.date(Trace.created_at)).order_by(func.date(Trace.created_at))).all()
    return {"days":days,"items":[{"date":str(r.date),"total_traces":r.total_traces,"average_latency_ms":float(r.average_latency_ms or 0)} for r in rows]}
