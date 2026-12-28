# Внешние зависимости
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


# Создание задачи
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)


# Возвращаемая модель задачи
class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    completed: bool
    created_at: datetime
    updated_at: Optional[datetime] = None