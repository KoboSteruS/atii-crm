"""Репозиторий для работы с пользователями."""
from typing import Optional, List
from sqlalchemy.orm import Session
from src.modules.users.models import User, UserRole
from src.common.security import hash_password


class UserRepository:
    """Репозиторий для работы с пользователями в БД."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """
        Получить пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Объект пользователя или None
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """
        Получить пользователя по email.
        
        Args:
            email: Email пользователя
            
        Returns:
            Объект пользователя или None
        """
        return self.db.query(User).filter(User.email == email).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Получить список всех пользователей.
        
        Args:
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Список пользователей
        """
        return self.db.query(User).offset(skip).limit(limit).all()
    
    def count(self) -> int:
        """
        Подсчитать количество пользователей.
        
        Returns:
            Количество пользователей
        """
        return self.db.query(User).count()
    
    def create(
        self,
        email: str,
        password: str,
        name: str,
        role: UserRole = UserRole.MANAGER
    ) -> User:
        """
        Создать пользователя.
        
        Args:
            email: Email
            password: Пароль (будет захеширован)
            name: Имя
            role: Роль
            
        Returns:
            Созданный пользователь
        """
        user = User(
            email=email,
            password_hash=hash_password(password),
            name=name,
            role=role
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update(self, user: User, **kwargs) -> User:
        """
        Обновить пользователя.
        
        Args:
            user: Объект пользователя
            **kwargs: Поля для обновления
            
        Returns:
            Обновлённый пользователь
        """
        for key, value in kwargs.items():
            if value is not None:
                if key == "password":
                    setattr(user, "password_hash", hash_password(value))
                else:
                    setattr(user, key, value)
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete(self, user: User) -> None:
        """
        Удалить пользователя.
        
        Args:
            user: Объект пользователя
        """
        self.db.delete(user)
        self.db.commit()
