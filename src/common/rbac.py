"""RBAC - проверка прав доступа."""
from typing import List
from fastapi import HTTPException, status, Depends
from src.modules.users.models import User, UserRole
from src.common.deps import get_current_active_user


class RoleChecker:
    """Проверка роли пользователя."""
    
    def __init__(self, allowed_roles: List[UserRole]):
        """
        Инициализация проверки ролей.
        
        Args:
            allowed_roles: Список разрешённых ролей
        """
        self.allowed_roles = allowed_roles
    
    def __call__(self, user: User = Depends(get_current_active_user)) -> User:
        """
        Проверка роли пользователя.
        
        Args:
            user: Текущий пользователь
            
        Returns:
            Объект пользователя
            
        Raises:
            HTTPException: Если роль не подходит
        """
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения операции"
            )
        return user


# Готовые проверки ролей
require_admin = RoleChecker([UserRole.ADMIN])
require_lead_or_admin = RoleChecker([UserRole.LEAD, UserRole.ADMIN])
require_any_role = RoleChecker([UserRole.MANAGER, UserRole.LEAD, UserRole.ADMIN])
