"""Схемы Pydantic для встреч."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator
from src.modules.meetings.models import MeetingFormat, MeetingStatus


class MeetingBase(BaseModel):
    """Базовая схема встречи."""
    
    scheduled_at: datetime = Field(
        ...,
        description="Дата и время встречи",
        examples=["2026-01-20T10:00:00"]
    )
    format: MeetingFormat = Field(
        ...,
        description="Формат встречи"
    )
    
    @field_validator("scheduled_at")
    @classmethod
    def validate_future_date(cls, v):
        """Проверка что встреча в будущем."""
        if v < datetime.utcnow():
            raise ValueError("Дата встречи должна быть в будущем")
        return v


class MeetingCreate(MeetingBase):
    """Схема создания встречи."""
    pass


class MeetingUpdate(BaseModel):
    """Схема обновления встречи."""
    
    scheduled_at: Optional[datetime] = Field(
        None,
        description="Дата и время встречи"
    )
    format: Optional[MeetingFormat] = Field(
        None,
        description="Формат встречи"
    )
    status: Optional[MeetingStatus] = Field(
        None,
        description="Статус встречи"
    )
    
    @field_validator("scheduled_at")
    @classmethod
    def validate_future_date(cls, v):
        """Проверка что встреча в будущем."""
        if v and v < datetime.utcnow():
            raise ValueError("Дата встречи должна быть в будущем")
        return v


class MeetingResponse(MeetingBase):
    """Схема ответа с данными встречи."""
    
    id: str = Field(..., description="ID встречи")
    company_id: str = Field(..., description="ID компании")
    status: MeetingStatus = Field(..., description="Статус встречи")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    
    model_config = ConfigDict(from_attributes=True)


class MeetingListResponse(BaseModel):
    """Схема списка встреч."""
    
    meetings: list[MeetingResponse] = Field(..., description="Список встреч")
    total: int = Field(..., description="Общее количество")
