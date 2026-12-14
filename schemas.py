from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator


class TaskBase(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_important: bool
    is_urgent: bool


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_important: bool | None = None
    is_urgent: bool | None = None
    completed: bool | None = None

    @model_validator(mode='after')
    def reject_null(self):
        for field in self.model_fields_set - {'description'}:
            if getattr(self, field) is None:
                raise ValueError(f'{field} cannot be null')
        return self


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    quadrant: str
    completed: bool = False
    created_at: datetime
    completed_at: datetime | None = None
