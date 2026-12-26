import json
from pathlib import Path

from app.database.session import SessionLocal
from app.models import (
    Agent,
    AgentVersion,
    AgentSession,
    Trace,
    ToolCall,
)


SAMPLE_FILE = (
    Path(__file__).resolve().parents[1]
    / "sample_data"
    / "sample.json"
)


def seed_sample_data():

    with open(SAMPLE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    db = SessionLocal()

    try:

        agents = {}

        # -----------------------------
        # 1. INSERT AGENTS AND VERSIONS
        # -----------------------------

        for agent_data in data["agents"]:

            agent = (
                db.query(Agent)
                .filter(Agent.name == agent_data["name"])
                .first()
            )

            if not agent:

                agent = Agent(
                    name=agent_data["name"],
                    description=agent_data["description"],
                    framework=agent_data["framework"],
                    model_name=agent_data["model_name"],
                    assigned_role=agent_data["assigned_role"],
                    latency_threshold_ms=agent_data["latency_threshold_ms"],
                    cost_threshold_usd=agent_data["cost_threshold_usd"],
                    is_demo=data["is_demo"],
                )

                db.add(agent)
                db.flush()

            agents[agent.name] = {
                "agent": agent,
                "versions": {}
            }

            for version_data in agent_data["versions"]:

                version = (
                    db.query(AgentVersion)
                    .filter(
                        AgentVersion.agent_id == agent.id,
                        AgentVersion.version_tag == version_data["version_tag"]
                    )
                    .first()
                )

                if not version:

                    version = AgentVersion(
                        agent_id=agent.id,
                        version_tag=version_data["version_tag"],
                        model_name=version_data["model_name"],
                        system_prompt=version_data["system_prompt"],
                        changelog=version_data["changelog"],
                        is_active=version_data["is_active"],
                    )

                    db.add(version)
                    db.flush()

                agents[agent.name]["versions"][
                    version.version_tag
                ] = version

        # -----------------------------
        # 2. INSERT SCENARIOS AS TRACES
        # -----------------------------

        for scenario in data["scenarios"]:

            existing_trace = (
                db.query(Trace)
                .filter(
                    Trace.external_trace_id == scenario["scenario_id"]
                )
                .first()
            )

            if existing_trace:
                print(
                    f"Skipping existing scenario: {scenario['scenario_id']}"
                )
                continue

            agent_info = agents[scenario["agent_name"]]

            agent = agent_info["agent"]

            version = agent_info["versions"][
                scenario["version_tag"]
            ]

            session = AgentSession(
                agent_id=agent.id,
                agent_version_id=version.id,
                external_session_id=scenario["scenario_id"],
                status="completed",
                is_demo=data["is_demo"],
            )

            db.add(session)
            db.flush()

            trace = Trace(
                session_id=session.id,
                agent_id=agent.id,
                agent_version_id=version.id,

                external_trace_id=scenario["scenario_id"],

                user_input=scenario["user_input"],
                agent_response=scenario["agent_response"],
                expected_outcome=scenario["expected_outcome"],

                execution_status=scenario["execution_status"],
                total_latency_ms=scenario["total_latency_ms"],

                input_tokens=scenario["input_tokens"],
                output_tokens=scenario["output_tokens"],

                estimated_cost_usd=scenario["estimated_cost_usd"],
                retry_count=scenario["retry_count"],

                is_demo=data["is_demo"],
            )

            db.add(trace)
            db.flush()

            # -----------------------------
            # 3. INSERT TOOL CALLS
            # -----------------------------

            for tool_data in scenario.get("tool_calls", []):

                tool_call = ToolCall(
                    trace_id=trace.id,

                    tool_name=tool_data["tool_name"],
                    expected_tool=tool_data.get("expected_tool"),

                    status=tool_data["status"],
                    latency_ms=tool_data.get("latency_ms"),

                    input_payload=tool_data.get("input_payload"),
                    output_payload=tool_data.get("output_payload"),

                    error_message=tool_data.get("error_message"),
                )

                db.add(tool_call)

            print(
                f"Inserted scenario: {scenario['scenario_id']}"
            )

        db.commit()

        print("\nSample data inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_sample_data()