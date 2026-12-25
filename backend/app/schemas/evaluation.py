from pydantic import BaseModel
from uuid import UUID
class EvaluationRun(BaseModel): trace_id:UUID; latency_threshold_ms:int|None=None
