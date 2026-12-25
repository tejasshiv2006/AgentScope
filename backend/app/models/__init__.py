# Import every model so SQLAlchemy registers all 12 tables in Base.metadata.
from app.models.agent import Agent
from app.models.agent_version import AgentVersion
from app.models.session import AgentSession
from app.models.conversation import Conversation
from app.models.trace import Trace
from app.models.span import Span
from app.models.tool_call import ToolCall
from app.models.evaluation import Evaluation
from app.models.evaluation_score import EvaluationScore
from app.models.incident import Incident
from app.models.evidence import Evidence
from app.models.recommendation import Recommendation

__all__ = [
    "Agent", "AgentVersion", "AgentSession", "Conversation", "Trace",
    "Span", "ToolCall", "Evaluation", "EvaluationScore", "Incident",
    "Evidence", "Recommendation"
]
