"""Роутер для работы с компаниями."""
from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from src.database import get_db
from src.common.deps import get_current_active_user
from src.common.rbac import require_admin
from src.modules.users.models import User
from src.modules.companies.models import CompanyStatus
from src.modules.companies.schemas import (
    CompanyCreate,
    CompanyUpdate,
    CompanyResponse,
    CompanyListResponse,
    AssignRequest,
    UnassignRequest
)
from src.modules.companies.service import CompanyService
from src.modules.auth.schemas import MessageResponse

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get(
    "",
    response_model=CompanyListResponse,
    summary="Получить список компаний",
    description="""
    Получить список компаний с фильтрами.
    
    Фильтры:
    - **status**: фильтр по статусу (new, in_progress, meeting, closed)
    - **assigned**: фильтр по назначению (me - мои, null - свободные, user_id - конкретного менеджера)
    - **search**: поиск по названию
    
    Менеджеры видят только свои компании + свободные.
    Lead и Admin видят все компании.
    """
)
async def get_companies(
    skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное количество записей"),
    status: Optional[CompanyStatus] = Query(None, description="Фильтр по статусу"),
    assigned: Optional[str] = Query(None, description="Фильтр по назначению (me|null|user_id)"),
    search: Optional[str] = Query(None, description="Поиск по названию"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список компаний."""
    service = CompanyService(db)
    companies, total = service.get_all_companies(
        current_user=current_user,
        skip=skip,
        limit=limit,
        status_filter=status,
        assigned=assigned,
        search=search
    )
    return CompanyListResponse(companies=companies, total=total)


@router.post(
    "",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать компанию",
    description="Создать новую компанию. Доступно всем авторизованным пользователям."
)
async def create_company(
    company_data: CompanyCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user)
):
    """Создать компанию."""
    service = CompanyService(db)
    return service.create_company(company_data)


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Получить компанию по ID",
    description="Получить информацию о компании. Менеджеры видят только свои компании."
)
async def get_company(
    company_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить компанию по ID."""
    service = CompanyService(db)
    return service.get_company_by_id(company_id, current_user)


@router.patch(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Обновить компанию",
    description="Обновить данные компании. Менеджеры могут редактировать только свои компании."
)
async def update_company(
    company_id: str,
    company_data: CompanyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить компанию."""
    service = CompanyService(db)
    return service.update_company(company_id, company_data, current_user)


@router.post(
    "/{company_id}/assign",
    response_model=CompanyResponse,
    summary="Взять компанию в работу",
    description="""
    Назначить компанию текущему менеджеру (взять в работу).
    
    **ЗАЩИТА ОТ ДУБЛЕЙ**: атомарная операция с блокировкой.
    Если компания уже занята - вернётся ошибка 409 Conflict.
    """
)
async def assign_company(
    company_id: str,
    assign_data: AssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Взять компанию в работу."""
    service = CompanyService(db)
    return service.assign_company(company_id, current_user)


@router.post(
    "/{company_id}/unassign",
    response_model=CompanyResponse,
    summary="Снять компанию с менеджера",
    description="Снять компанию с менеджера. Доступно только lead и admin. Требуется указать причину."
)
async def unassign_company(
    company_id: str,
    unassign_data: UnassignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Снять компанию с менеджера."""
    service = CompanyService(db)
    return service.unassign_company(company_id, unassign_data.reason, current_user)


@router.delete(
    "/{company_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить компанию",
    description="Удалить компанию. Доступно только администраторам."
)
async def delete_company(
    company_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Удалить компанию."""
    service = CompanyService(db)
    service.delete_company(company_id, current_user)
