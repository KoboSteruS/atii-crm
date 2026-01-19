"""Роутер для работы с пользователями."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from src.database import get_db
from src.common.deps import get_current_active_user
from src.common.rbac import require_admin
from src.modules.users.models import User
from src.modules.users.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse
)
from src.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "",
    response_model=UserListResponse,
    summary="Получить список пользователей",
    description="Получить список всех пользователей. Доступно только администраторам."
)
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    """Получить список пользователей."""
    service = UserService(db)
    users, total = service.get_all_users(skip=skip, limit=limit)
    return UserListResponse(users=users, total=total)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать пользователя",
    description="Создать нового пользователя. Доступно только администраторам."
)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    """Создать пользователя."""
    service = UserService(db)
    return service.create_user(user_data)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Получить текущего пользователя",
    description="Получить информацию о текущем авторизованном пользователе."
)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Получить текущего пользователя."""
    return current_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя по ID",
    description="Получить информацию о пользователе по его ID. Доступно только администраторам."
)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    """Получить пользователя по ID."""
    service = UserService(db)
    return service.get_user_by_id(user_id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Обновить пользователя",
    description="Обновить данные пользователя. Пользователь может редактировать себя, администратор - всех."
)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить пользователя."""
    service = UserService(db)
    return service.update_user(user_id, user_data, current_user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить пользователя",
    description="Удалить пользователя. Доступно только администраторам."
)
async def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    """Удалить пользователя."""
    service = UserService(db)
    service.delete_user(user_id)
