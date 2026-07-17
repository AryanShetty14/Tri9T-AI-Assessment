from pydantic import BaseModel
from datetime import datetime


class CreateSelectionRequest(BaseModel):

    name: str
    version_id: int


class SelectionResponse(BaseModel):

    id: int
    name: str
    version_id: int
    created_at: datetime

    class Config:
        from_attributes = True