from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional


class TodoTask(BaseModel):
    id: str = ""
    title: str = Field(..., min_length=1)
    details: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    started: datetime
    completed: datetime
    last_modified: datetime = Field(default_factory=datetime.utcnow)

    @validator('completed')
    def completed_after_started(cls, v, values):
        if 'started' in values and v < values['started']:
            raise ValueError('Completed date must be after started date')
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
