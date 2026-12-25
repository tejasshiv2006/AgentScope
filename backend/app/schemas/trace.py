from pydantic import BaseModel
from uuid import UUID
from typing import Optional,Any
class TraceIngest(BaseModel): session_id:UUID; agent_id:UUID; agent_version_id:Optional[UUID]=None; user_input:str; agent_response:str; expected_outcome:Optional[str]=None; execution_status:str="success"; total_latency_ms:int=0; input_tokens:int=0; output_tokens:int=0; estimated_cost_usd:float=0; retry_count:int=0; is_demo:bool=False; spans:list[dict[str,Any]]=[]; tool_calls:list[dict[str,Any]]=[]
