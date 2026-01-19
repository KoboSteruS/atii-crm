"""Сервис для работы с пользователями (бизнес-логика)."""
from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.modules.users.models import User, UserRole
from src.modules.users.repository import UserRepository
from src.modules.users.schemas import UserCreate, UserUpdate


class UserService:
    """Сервис для работы с пользователями."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.repo = UserRepository(db)
    
    def get_user_by_id(self, user_id: str) -> User:
        """
        Получить пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Объект пользователя
            
        Raises:
            HTTPException: Если пользователь не найден
        """
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден"
            )
        return user
    
    def get_all_users(self, skip: int = 0, limit: int = 100) -> tuple[List[User], int]:
        """
        Получить список пользователей.
        
        Args:
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Кортеж (список пользователей, общее количество)
        """
        users = self.repo.get_all(skip=skip, limit=limit)
        total = self.repo.count()
        return users, total
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Создать пользователя.
        
        Args:
            user_data: Данные пользователя
            
        Returns:
            Созданный пользователь
            
        Raises:
            HTTPException: Если email уже занят
        """
        # Проверка уникальности email
        existing_user = self.repo.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )
        
        return self.repo.create(
            email=user_data.email,
            password=user_data.password,
            name=user_data.name,
            role=user_data.role
        )
    
    def update_user(self, user_id: str, user_data: UserUpdate, current_user: User) -> User:
        """
        Обновить пользователя.
        
        Args:
            user_id: ID пользователя
            user_data: Данные для обновления
            current_user: Текущий пользователь (для проверки прав)
            
        Returns:
            Обновлённый пользователь
            
        Raises:
            HTTPException: Если нет прав или пользователь не найден
        """
        user = self.get_user_by_id(user_id)
        
        # Проверка прав: только админ может менять роли и других пользователей
        if user.id != current_user.id and current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для редактирования этого пользователя"
            )
        
        # Только админ может менять роль
        if user_data.role is not None and current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Только администратор может изменять роли"
            )
        
        # Проверка уникальности email
        if user_data.email and user_data.email != user.email:
            existing_user = self.repo.get_by_email(user_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Пользователь с таким email уже существует"
                )
        
        return self.repo.update(
            user,
            email=user_data.email,
            name=user_data.name,
            role=user_data.role,
            password=user_data.password
        )
    
    def delete_user(self, user_id: str) -> None:
        """
        Удалить пользователя.
        
        Args:
            user_id: ID пользователя
            
        Raises:
            HTTPException: Если пользователь не найден
        """
        user = self.get_user_by_id(user_id)
        self.repo.delete(user)
