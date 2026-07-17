from pydantic import BaseModel
from datetime import datetime


class GenerateRequest(BaseModel):

    selection_id: int
    question: str


class GenerationResponse(BaseModel):

    id: int
    selection_id: int
    prompt: str
    response: str
    is_stale: bool
    created_at: datetime

    class Config:
        from_attributes = True