"""Модели для аутентификации."""
from sqlalchemy import Column, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from src.database import Base
from src.common.base_model import BaseModel


class RefreshToken(Base, BaseModel):
    """
    Модель refresh token.
    
    Attributes:
        token: Refresh token (хешированный)
        user_id: ID пользователя
        expires_at: Дата истечения
        user: Связь с пользователем
    """
    
    __tablename__ = "refresh_tokens"
    
    token = Column(
        String(500),
        unique=True,
        nullable=False,
        index=True,
        comment="Refresh token"
    )
    
    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="ID пользователя"
    )
    
    expires_at = Column(
        DateTime,
        nullable=False,
        comment="Дата истечения"
    )
    
    # Связи
    user = relationship("User", backref="refresh_tokens")
    
    def is_expired(self) -> bool:
        """Проверка истечения токена."""
        return datetime.utcnow() > self.expires_at
    
    def __repr__(self):
        return f"<RefreshToken user_id={self.user_id}>"
