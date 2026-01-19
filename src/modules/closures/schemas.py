"""Схемы Pydantic для закрытия сделок."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from src.modules.closures.models import CloseResult


class ClosureBase(BaseModel):
    """Базовая схема закрытия."""
    
    result: CloseResult = Field(
        ...,
        description="Результат закрытия"
    )
    reason: Optional[str] = Field(
        None,
        description="Причина/комментарий",
        examples=["Клиент согласился на покупку", "Отказ: высокая цена"]
    )


class ClosureCreate(ClosureBase):
    """Схема создания закрытия."""
    pass


class ClosureResponse(ClosureBase):
    """Схема ответа с данными закрытия."""
    
    id: str = Field(..., description="ID закрытия")
    company_id: str = Field(..., description="ID компании")
    created_at: datetime = Field(..., description="Дата закрытия")
    
    model_config = ConfigDict(from_attributes=True)
