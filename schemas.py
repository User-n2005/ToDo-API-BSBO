from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    description: str | None = None
    is_important: bool = False
    deadline_at: date
class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None
    is_important: bool | None = None
    deadline_at: date | None = None
    completed: bool | None = None
    @model_validator(mode='after')
    def reject_null(self):
        for key in self.model_fields_set - {'description'}:
            if getattr(self, key) is None:
                raise ValueError(f'{key} cannot be null')
        return self
class TaskResponse(TaskCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    completed: bool
    created_at: datetime
    completed_at: datetime | None
    days_remaining: int
    is_urgent: bool
    quadrant: str
class DeadlineStatsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str | None
    created_at: datetime
    deadline_at: date
    days_remaining: int
