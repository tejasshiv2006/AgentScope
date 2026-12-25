from pydantic import BaseModel
class IncidentUpdate(BaseModel): severity:str|None=None; failure_category:str|None=None; root_cause_explanation:str|None=None; recommended_action:str|None=None; review_status:str|None=None
