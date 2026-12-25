from pydantic import BaseModel,ConfigDict
from uuid import UUID
from typing import Optional,Any
class SessionCreate(BaseModel): agent_id:UUID; agent_version_id:Optional[UUID]=None; external_session_id:Optional[str]=None; status:str="open"; is_demo:bool=False; conversations:list[dict[str,Any]]=[]
