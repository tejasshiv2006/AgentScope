from pydantic import BaseModel
class RecommendationUpdate(BaseModel): category:str|None=None; title:str|None=None; description:str|None=None; priority:str|None=None; status:str|None=None
