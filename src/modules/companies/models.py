"""Модели компаний."""
import enum
from sqlalchemy import Column, String, ForeignKey, Enum as SQLEnum, Integer, Text
from sqlalchemy.orm import relationship
from src.database import Base
from src.common.base_model import BaseModel


class CompanyStatus(str, enum.Enum):
    """
    Статусы компаний в воронке продаж.
    
    - NEW: новая компания (свободна)
    - IN_PROGRESS: в работе (назначена менеджеру)
    - MEETING: назначена встреча
    - CLOSED: завершена (успех/провал)
    """
    NEW = "new"
    IN_PROGRESS = "in_progress"
    MEETING = "meeting"
    CLOSED = "closed"


class Company(Base, BaseModel):
    """
    Модель компании.
    
    Attributes:
        name: Название компании
        industry: Отрасль
        source: Источник лида
        assigned_user_id: ID назначенного менеджера
        status: Текущий статус в воронке
        lock_version: Версия для оптимистической блокировки
        assigned_user: Связь с пользователем (менеджером)
    """
    
    __tablename__ = "companies"
    
    name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Название компании"
    )
    
    industry = Column(
        String(255),
        nullable=True,
        comment="Отрасль"
    )
    
    source = Column(
        String(255),
        nullable=True,
        comment="Источник лида"
    )
    
    assigned_user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="ID назначенного менеджера"
    )
    
    status = Column(
        SQLEnum(CompanyStatus),
        nullable=False,
        default=CompanyStatus.NEW,
        index=True,
        comment="Статус в воронке"
    )
    
    lock_version = Column(
        Integer,
        nullable=False,
        default=0,
        comment="Версия для оптимистической блокировки"
    )
    
    notes = Column(
        Text,
        nullable=True,
        comment="Дополнительные заметки"
    )
    
    # Контактная информация компании
    phone = Column(
        String(50),
        nullable=True,
        comment="Телефон компании"
    )
    
    email = Column(
        String(255),
        nullable=True,
        comment="Email компании"
    )
    
    website = Column(
        String(255),
        nullable=True,
        comment="Сайт компании"
    )
    
    address = Column(
        Text,
        nullable=True,
        comment="Адрес компании"
    )
    
    # Контактное лицо (ЛПР - лицо принимающее решение)
    contact_person_name = Column(
        String(255),
        nullable=True,
        comment="ФИО контактного лица"
    )
    
    contact_person_position = Column(
        String(255),
        nullable=True,
        comment="Должность контактного лица"
    )
    
    contact_person_phone = Column(
        String(50),
        nullable=True,
        comment="Телефон контактного лица"
    )
    
    contact_person_email = Column(
        String(255),
        nullable=True,
        comment="Email контактного лица"
    )
    
    # Цель работы с компанией
    purpose = Column(
        Text,
        nullable=True,
        comment="Цель звонка/работы (что предлагаем, какой продукт)"
    )
    
    # Связи
    assigned_user = relationship("User", backref="companies")
    
    def __repr__(self):
        return f"<Company {self.name} ({self.status})>"
