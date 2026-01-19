"""Модели пользователей."""
import enum
from sqlalchemy import Column, String, Enum as SQLEnum
from src.database import Base
from src.common.base_model import BaseModel


class UserRole(str, enum.Enum):
    """
    Роли пользователей.
    
    - ADMIN: полный доступ + управление пользователями
    - LEAD: видит всё, может переназначать компании
    - MANAGER: работает только со своими компаниями
    """
    ADMIN = "admin"
    LEAD = "lead"
    MANAGER = "manager"


class User(Base, BaseModel):
    """
    Модель пользователя.
    
    Attributes:
        name: Имя пользователя
        email: Email (уникальный, используется для входа)
        password_hash: Хеш пароля
        role: Роль пользователя
    """
    
    __tablename__ = "users"
    
    name = Column(
        String(255),
        nullable=False,
        comment="Имя пользователя"
    )
    
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Email (логин)"
    )
    
    password_hash = Column(
        String(255),
        nullable=False,
        comment="Хеш пароля"
    )
    
    role = Column(
        SQLEnum(UserRole),
        nullable=False,
        default=UserRole.MANAGER,
        comment="Роль пользователя"
    )
    
    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
