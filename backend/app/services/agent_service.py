from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from typing import Optional
from app.models import Agent, AgentVersion


def create_agent(db: Session, payload):

    try:

        # Create agent
        agent = Agent(
            name=payload.name,
            description=payload.description,
            framework=payload.framework,
            model_name=payload.model_name,
            assigned_role=payload.assigned_role,
            latency_threshold_ms=payload.latency_threshold_ms,
            cost_threshold_usd=payload.cost_threshold_usd,
            is_demo=payload.is_demo
        )

        db.add(agent)

        # Obtain generated agent ID
        db.flush()

        # Create initial version
        version = AgentVersion(
            agent_id=agent.id,
            version_tag=payload.initial_version.version_tag,
            model_name=payload.initial_version.model_name,
            system_prompt=payload.initial_version.system_prompt,
            changelog=payload.initial_version.changelog,
            is_active=payload.initial_version.is_active
        )

        db.add(version)

        db.commit()

        db.refresh(agent)
        db.refresh(version)

        return agent

    except Exception:

        db.rollback()

        raise


def get_agents(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    is_demo: Optional[bool] = None,
    status: Optional[str] = None,
    search: Optional[str] = None
):

    query = select(Agent)

    if is_demo is not None:
        query = query.where(Agent.is_demo == is_demo)

    if status:
        query = query.where(Agent.status == status)

    if search:
        query = query.where(
            Agent.name.ilike(f"%{search}%")
        )

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    )

    agents = db.scalars(
        query
        .order_by(Agent.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    return {
        "items": agents,
        "total": total or 0,
        "skip": skip,
        "limit": limit
    }


def get_agent_by_id(db: Session, agent_id: UUID):

    agent = db.get(Agent, agent_id)

    if not agent:
        return None

    versions = db.scalars(
        select(AgentVersion)
        .where(AgentVersion.agent_id == agent_id)
        .order_by(AgentVersion.created_at.desc())
    ).all()

    return {
        "agent": agent,
        "versions": versions
    }


def compare_agents(
    db: Session,
    agent_ids: list[UUID]
):

    if len(agent_ids) < 2:
        raise ValueError("At least two agent IDs are required")

    agents = db.scalars(
        select(Agent).where(Agent.id.in_(agent_ids))
    ).all()

    if len(agents) != len(set(agent_ids)):
        raise ValueError("One or more agents were not found")

    return agents