from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ItemCreate(BaseModel):
    title: str
    description: str = ""
    status: str = "new"


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class ItemOut(BaseModel):
    id: int
    title: str
    description: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
