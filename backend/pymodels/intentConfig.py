from pydantic import BaseModel
from typing import Optional, List


class IntentConfigBase(BaseModel):
    intent_name: str
    endpoint_id: int
    path_params: Optional[List[str]] = []
    query_params: Optional[List[str]] = []
    body_params: Optional[List[str]] = []
    response_template: Optional[str] = None


class IntentConfigCreate(IntentConfigBase):
   examples: Optional[List[str]] = []  # training phrases


class IntentConfigUpdate(BaseModel):
    endpoint_id: Optional[int] = None
    path_params: Optional[List[str]] = None
    query_params: Optional[List[str]] = None
    body_params: Optional[List[str]] = None
    response_template: Optional[str] = None


class IntentConfigOut(IntentConfigBase):
    id: int
    path: str
    method: str

    class Config:
        orm_mode = True
