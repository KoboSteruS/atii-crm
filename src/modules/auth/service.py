"""Сервис аутентификации (бизнес-логика)."""
from datetime import timedelta
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.common.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token
)
from src.modules.users.repository import UserRepository
from src.modules.auth.repository import RefreshTokenRepository
from src.modules.auth.schemas import LoginRequest, TokenResponse
from src.config import settings


class AuthService:
    """Сервис аутентификации."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.user_repo = UserRepository(db)
        self.token_repo = RefreshTokenRepository(db)
    
    def login(self, login_data: LoginRequest) -> TokenResponse:
        """
        Вход пользователя.
        
        Args:
            login_data: Данные для входа (email + password)
            
        Returns:
            Токены (access + refresh)
            
        Raises:
            HTTPException: Если учётные данные неверные
        """
        # Проверка существования пользователя
        user = self.user_repo.get_by_email(login_data.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный email или пароль",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Проверка пароля
        if not verify_password(login_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный email или пароль",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Создание токенов
        access_token = create_access_token(
            data={"sub": user.id},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        refresh_token = create_refresh_token(data={"sub": user.id})
        
        # Сохранение refresh token в БД
        self.token_repo.create(token=refresh_token, user_id=user.id)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
    
    def refresh(self, refresh_token: str) -> TokenResponse:
        """
        Обновление access token по refresh token.
        
        Args:
            refresh_token: Refresh token
            
        Returns:
            Новые токены (access + refresh)
            
        Raises:
            HTTPException: Если refresh token невалидный
        """
        # Декодирование токена
        payload = decode_token(refresh_token)
        if payload is None or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Невалидный refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Проверка наличия токена в БД
        token_record = self.token_repo.get_by_token(refresh_token)
        if not token_record:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token не найден или отозван",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Проверка истечения
        if token_record.is_expired():
            self.token_repo.delete(token_record)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token истёк",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Невалидный refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Проверка существования пользователя
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Пользователь не найден",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Удаление старого refresh token
        self.token_repo.delete(token_record)
        
        # Создание новых токенов
        new_access_token = create_access_token(
            data={"sub": user.id},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        new_refresh_token = create_refresh_token(data={"sub": user.id})
        
        # Сохранение нового refresh token
        self.token_repo.create(token=new_refresh_token, user_id=user.id)
        
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer"
        )
    
    def logout(self, refresh_token: str) -> None:
        """
        Выход пользователя (отзыв refresh token).
        
        Args:
            refresh_token: Refresh token
        """
        token_record = self.token_repo.get_by_token(refresh_token)
        if token_record:
            self.token_repo.delete(token_record)
