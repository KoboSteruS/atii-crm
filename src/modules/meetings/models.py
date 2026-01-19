"""Модели встреч."""
import enum
from sqlalchemy import Column, String, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from src.database import Base
from src.common.base_model import BaseModel


class MeetingFormat(str, enum.Enum):
    """
    Формат встречи.
    
    - ONLINE: онлайн
    - OFFLINE: оффлайн (в офисе)
    """
    ONLINE = "online"
    OFFLINE = "offline"


class MeetingStatus(str, enum.Enum):
    """
    Статус встречи.
    
    - SCHEDULED: запланирована
    - DONE: проведена
    - CANCELED: отменена
    """
    SCHEDULED = "scheduled"
    DONE = "done"
    CANCELED = "canceled"


class Meeting(Base, BaseModel):
    """
    Модель встречи.
    
    Attributes:
        company_id: ID компании
        scheduled_at: Дата и время встречи
        format: Формат встречи
        status: Статус встречи
        company: Связь с компанией
    """
    
    __tablename__ = "meetings"
    
    company_id = Column(
        String(36),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID компании"
    )
    
    scheduled_at = Column(
        DateTime,
        nullable=False,
        index=True,
        comment="Дата и время встречи"
    )
    
    format = Column(
        SQLEnum(MeetingFormat),
        nullable=False,
        comment="Формат встречи"
    )
    
    status = Column(
        SQLEnum(MeetingStatus),
        nullable=False,
        default=MeetingStatus.SCHEDULED,
        index=True,
        comment="Статус встречи"
    )
    
    # Связи
    company = relationship("Company", backref="meetings")
    
    def __repr__(self):
        return f"<Meeting company_id={self.company_id} status={self.status}>"
