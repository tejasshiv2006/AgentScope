from sqlalchemy import select
from app.database.session import SessionLocal
from app.models import Agent

db = SessionLocal()

try:
    # 1. INSERT
    test_agent = Agent(
        name="Database Test Agent",
        framework="Test Framework",
        model_name="Test Model",
        assigned_role="Testing",
        description="Temporary agent for database testing"
    )

    db.add(test_agent)
    db.commit()
    db.refresh(test_agent)

    print("INSERT successful!")
    print("Agent ID:", test_agent.id)

    # 2. SELECT
    agent = db.execute(
        select(Agent).where(Agent.id == test_agent.id)
    ).scalar_one()

    print("\nSELECT successful!")
    print("Agent Name:", agent.name)
    print("Framework:", agent.framework)

    # 3. DELETE
    db.delete(agent)
    db.commit()

    print("\nDELETE successful!")

except Exception as e:
    db.rollback()
    print("Database operation failed!")
    print(e)

finally:
    db.close()