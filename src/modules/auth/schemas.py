"""Схемы Pydantic для аутентификации."""
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Схема запроса на вход."""
    
    email: EmailStr = Field(
        ...,
        description="Email пользователя",
        examples=["admin@atii.local"]
    )
    password: str = Field(
        ...,
        min_length=1,
        description="Пароль",
        examples=["admin123"]
    )


class TokenResponse(BaseModel):
    """Схема ответа с токенами."""
    
    access_token: str = Field(..., description="Access token (JWT)")
    refresh_token: str = Field(..., description="Refresh token (JWT)")
    token_type: str = Field(default="bearer", description="Тип токена")


class RefreshRequest(BaseModel):
    """Схема запроса на обновление токена."""
    
    refresh_token: str = Field(
        ...,
        description="Refresh token",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )


class MessageResponse(BaseModel):
    """Схема ответа с сообщением."""
    
    message: str = Field(..., description="Сообщение")
