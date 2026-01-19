"""Схемы Pydantic для действий."""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from src.modules.activities.models import ActivityType, CallOutcome


class ActivityBase(BaseModel):
    """Базовая схема действия."""
    
    type: ActivityType = Field(
        ...,
        description="Тип действия",
        examples=["call"]
    )
    outcome: Optional[CallOutcome] = Field(
        None,
        description="Результат звонка (обязательно для type=call)"
    )
    comment: Optional[str] = Field(
        None,
        description="Комментарий",
        examples=["Договорились о встрече на понедельник"]
    )
    meta: Dict[str, Any] = Field(
        default_factory=dict,
        description="Метаданные (call_id, duration, recording_url, etc.)"
    )


class ActivityCreate(ActivityBase):
    """Схема создания действия."""
    pass


class ActivityResponse(ActivityBase):
    """Схема ответа с данными действия."""
    
    id: str = Field(..., description="ID действия")
    company_id: str = Field(..., description="ID компании")
    user_id: str = Field(..., description="ID пользователя")
    created_at: datetime = Field(..., description="Дата создания")
    
    model_config = ConfigDict(from_attributes=True)


class ActivityListResponse(BaseModel):
    """Схема списка действий."""
    
    activities: list[ActivityResponse] = Field(..., description="Список действий")
    total: int = Field(..., description="Общее количество")
