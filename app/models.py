from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime
from typing import Optional


class TodoTask(BaseModel):
    model_config = ConfigDict()
    
    id: str = ""
    title: str = Field(..., min_length=1)
    details: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    started: datetime
    completed: datetime
    last_modified: datetime = Field(default_factory=datetime.utcnow)

    @field_validator('completed')
    @classmethod
    def completed_after_started(cls, v, info):
        if 'started' in info.data and v < info.data['started']:
            raise ValueError('Completed date must be after started date')
        return v
