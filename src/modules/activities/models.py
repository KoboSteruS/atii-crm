"""Модели действий."""
import enum
from sqlalchemy import Column, String, ForeignKey, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import relationship
from src.database import Base
from src.common.base_model import BaseModel


class ActivityType(str, enum.Enum):
    """
    Типы действий.
    
    - CALL: звонок
    - NOTE: заметка
    - EMAIL: письмо
    """
    CALL = "call"
    NOTE = "note"
    EMAIL = "email"


class CallOutcome(str, enum.Enum):
    """
    Результаты звонков.
    
    - NO_ANSWER: не ответил
    - BUSY: занято
    - CALLBACK: перезвонить
    - CONNECTED: контакт установлен
    - WRONG_NUMBER: неверный номер
    - NOT_INTERESTED: не заинтересован
    """
    NO_ANSWER = "no_answer"
    BUSY = "busy"
    CALLBACK = "callback"
    CONNECTED = "connected"
    WRONG_NUMBER = "wrong_number"
    NOT_INTERESTED = "not_interested"


class Activity(Base, BaseModel):
    """
    Модель действия (append-only лог).
    
    ⚠️ ВАЖНО: записи нельзя редактировать или удалять (append-only).
    
    Attributes:
        company_id: ID компании
        user_id: ID пользователя (кто сделал действие)
        type: Тип действия
        outcome: Результат (для звонков)
        comment: Комментарий
        meta: Метаданные (для телефонии: call_id, duration, recording_url)
        company: Связь с компанией
        user: Связь с пользователем
    """
    
    __tablename__ = "activities"
    
    company_id = Column(
        String(36),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID компании"
    )
    
    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID пользователя"
    )
    
    type = Column(
        SQLEnum(ActivityType),
        nullable=False,
        comment="Тип действия"
    )
    
    outcome = Column(
        SQLEnum(CallOutcome),
        nullable=True,
        comment="Результат звонка"
    )
    
    comment = Column(
        Text,
        nullable=True,
        comment="Комментарий"
    )
    
    meta = Column(
        JSON,
        nullable=False,
        default={},
        comment="Метаданные (call_id, duration, recording_url, etc.)"
    )
    
    # Связи
    company = relationship("Company", backref="activities")
    user = relationship("User", backref="activities")
    
    def __repr__(self):
        return f"<Activity {self.type} company_id={self.company_id}>"
