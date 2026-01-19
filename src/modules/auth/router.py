"""Роутер для аутентификации."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from loguru import logger
from src.database import get_db
from src.modules.auth.schemas import (
    LoginRequest,
    TokenResponse,
    RefreshRequest,
    MessageResponse
)
from src.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Вход в систему",
    description="Аутентификация пользователя по email и паролю. Возвращает access и refresh токены."
)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Вход пользователя.
    
    - **email**: Email пользователя
    - **password**: Пароль
    
    Возвращает access_token и refresh_token.
    """
    logger.info(f"🔐 Попытка входа: email={login_data.email}, password={'*' * len(login_data.password)}")
    try:
        service = AuthService(db)
        result = service.login(login_data)
        logger.success(f"✅ Успешный вход: {login_data.email}")
        return result
    except Exception as e:
        logger.error(f"❌ Ошибка входа: {e}")
        raise


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Обновить access token",
    description="Получить новый access token используя refresh token."
)
async def refresh_token(
    refresh_data: RefreshRequest,
    db: Session = Depends(get_db)
):
    """
    Обновление access token.
    
    - **refresh_token**: Refresh token
    
    Возвращает новый access_token и refresh_token.
    """
    service = AuthService(db)
    return service.refresh(refresh_data.refresh_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Выход из системы",
    description="Отзыв refresh token (выход из системы)."
)
async def logout(
    refresh_data: RefreshRequest,
    db: Session = Depends(get_db)
):
    """
    Выход пользователя.
    
    - **refresh_token**: Refresh token для отзыва
    
    Отзывает refresh token.
    """
    service = AuthService(db)
    service.logout(refresh_data.refresh_token)
    return MessageResponse(message="Успешный выход из системы")
