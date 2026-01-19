"""Репозиторий для работы с refresh tokens."""
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from src.modules.auth.models import RefreshToken
from src.config import settings


class RefreshTokenRepository:
    """Репозиторий для работы с refresh tokens."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def create(self, token: str, user_id: str) -> RefreshToken:
        """
        Создать refresh token.
        
        Args:
            token: Токен
            user_id: ID пользователя
            
        Returns:
            Созданный refresh token
        """
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
        refresh_token = RefreshToken(
            token=token,
            user_id=user_id,
            expires_at=expires_at
        )
        
        self.db.add(refresh_token)
        self.db.commit()
        self.db.refresh(refresh_token)
        return refresh_token
    
    def get_by_token(self, token: str) -> Optional[RefreshToken]:
        """
        Получить refresh token по значению.
        
        Args:
            token: Токен
            
        Returns:
            Объект refresh token или None
        """
        return self.db.query(RefreshToken).filter(RefreshToken.token == token).first()
    
    def delete(self, refresh_token: RefreshToken) -> None:
        """
        Удалить refresh token.
        
        Args:
            refresh_token: Объект refresh token
        """
        self.db.delete(refresh_token)
        self.db.commit()
    
    def delete_by_user_id(self, user_id: str) -> None:
        """
        Удалить все refresh tokens пользователя.
        
        Args:
            user_id: ID пользователя
        """
        self.db.query(RefreshToken).filter(RefreshToken.user_id == user_id).delete()
        self.db.commit()
    
    def delete_expired(self) -> int:
        """
        Удалить истёкшие refresh tokens.
        
        Returns:
            Количество удалённых токенов
        """
        count = self.db.query(RefreshToken).filter(
            RefreshToken.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()
        return count
