<<<<<<< HEAD
from pydantic import BaseModel, ConfigDict, Field, StrictBool


class TaskCreate(BaseModel):
    """Данные новой задачи для демонстрации проверки тела запроса."""

    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    is_important: StrictBool
    is_urgent: StrictBool
=======
# Pydantic модели
>>>>>>> db5e44abf3cb6a64ea6cca94d8bd86c16b86cb17
