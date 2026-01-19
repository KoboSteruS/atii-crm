"""Схемы Pydantic для пользователей."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from src.modules.users.models import UserRole


class UserBase(BaseModel):
    """Базовая схема пользователя."""
    
    email: EmailStr = Field(
        ...,
        description="Email пользователя (используется для входа)",
        examples=["manager@atii.local"]
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Имя пользователя",
        examples=["Иван Иванов"]
    )
    role: UserRole = Field(
        default=UserRole.MANAGER,
        description="Роль пользователя"
    )


class UserCreate(UserBase):
    """Схема создания пользователя."""
    
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="Пароль (минимум 6 символов)",
        examples=["password123"]
    )


class UserUpdate(BaseModel):
    """Схема обновления пользователя."""
    
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Имя пользователя"
    )
    email: Optional[EmailStr] = Field(
        None,
        description="Email пользователя"
    )
    role: Optional[UserRole] = Field(
        None,
        description="Роль пользователя"
    )
    password: Optional[str] = Field(
        None,
        min_length=6,
        max_length=100,
        description="Новый пароль"
    )


class UserResponse(UserBase):
    """Схема ответа с данными пользователя."""
    
    id: str = Field(..., description="ID пользователя")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    
    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Схема списка пользователей."""
    
    users: list[UserResponse] = Field(..., description="Список пользователей")
    total: int = Field(..., description="Общее количество")
