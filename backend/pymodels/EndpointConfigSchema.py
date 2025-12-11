
from pydantic import BaseModel
from typing import Optional

class EndpointConfigSchema(BaseModel):
    id: int
    name: str
    path: str
    method: str
    endpoint_url: str
    payload_template: Optional[str]= None
    response_model: Optional[str] = None

    class Config:
        orm_mode = True  # tells Pydantic to accept ORM objects
