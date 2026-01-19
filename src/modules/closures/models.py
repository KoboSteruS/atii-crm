"""Модели закрытия сделок."""
import enum
from sqlalchemy import Column, String, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from src.database import Base
from src.common.base_model import BaseModel


class CloseResult(str, enum.Enum):
    """
    Результат закрытия сделки.
    
    - SUCCESS: успех (продажа состоялась)
    - FAIL: провал (отказ)
    """
    SUCCESS = "success"
    FAIL = "fail"


class Closure(Base, BaseModel):
    """
    Модель закрытия сделки.
    
    ⚠️ ВАЖНО: одна компания может иметь только одно закрытие (UNIQUE по company_id).
    
    Attributes:
        company_id: ID компании (уникальный)
        result: Результат (успех/провал)
        reason: Причина/комментарий
        company: Связь с компанией
    """
    
    __tablename__ = "closures"
    
    company_id = Column(
        String(36),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
        comment="ID компании (уникальный)"
    )
    
    result = Column(
        SQLEnum(CloseResult),
        nullable=False,
        comment="Результат закрытия"
    )
    
    reason = Column(
        Text,
        nullable=True,
        comment="Причина/комментарий"
    )
    
    # Связи
    company = relationship("Company", backref="closure", uselist=False)
    
    def __repr__(self):
        return f"<Closure company_id={self.company_id} result={self.result}>"
