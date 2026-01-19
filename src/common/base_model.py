"""Базовая модель с uuid, created_at и updated_at."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime
from sqlalchemy.ext.declarative import declared_attr


class BaseModel:
    """
    Базовая модель для всех таблиц.
    
    Содержит:
    - id (UUID)
    - created_at (timestamp)
    - updated_at (timestamp)
    """
    
    @declared_attr
    def __tablename__(cls):
        """Автоматическое имя таблицы из имени класса."""
        return cls.__name__.lower()
    
    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        unique=True,
        nullable=False,
        comment="Уникальный идентификатор"
    )
    
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        comment="Дата создания"
    )
    
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Дата обновления"
    )
