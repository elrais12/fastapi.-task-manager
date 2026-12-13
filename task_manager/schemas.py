import json
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


PriorityType = Literal["low", "medium", "high"]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=50)
    priority: PriorityType
    description: Optional[str] = "No description"

    @field_validator("title")
    @classmethod
    def validate_title_starts_with_uppercase(cls, value: str) -> str:
        if not value[0].isupper():
            raise ValueError("Title must start with an uppercase letter")
        return value


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=50)
    priority: Optional[PriorityType] = None
    description: Optional[str] = None
    status: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_optional_title_starts_with_uppercase(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not value[0].isupper():
            raise ValueError("Title must start with an uppercase letter")
        return value


class TaskResponse(BaseModel):
    task_id: int
    title: str
    priority: str
    description: str
    status: str


sample_task = TaskCreate(title="Finish report", priority="high")
sample_dict = sample_task.model_dump()
sample_json = sample_task.model_dump_json()
parsed_back = json.loads(sample_json)
