from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import health,analytics,agents,sessions,traces,evaluations,incidents,recommendations,evidence
import app.models  # register all existing ORM models; does not create/alter tables

app=FastAPI(
    title="AgentScope",
    description="AI Agent Reliability and Observability Platform",
    version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"]
        ,allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
        )
for module in (
    health,
    analytics,
    agents,
    sessions,
    traces,
    evaluations,
    incidents,
    recommendations,
    evidence): app.include_router(module.router)
@app.get("/")
def root(): return {"message":"Welcome to AgentScope API","status":"running"}
