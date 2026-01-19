"""Роутер для работы с закрытиями сделок."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from src.database import get_db
from src.common.deps import get_current_active_user
from src.modules.users.models import User
from src.modules.closures.schemas import ClosureCreate, ClosureResponse
from src.modules.closures.service import ClosureService

router = APIRouter(prefix="/companies", tags=["Closures"])


@router.post(
    "/{company_id}/close",
    response_model=ClosureResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Закрыть сделку",
    description="""
    Закрыть сделку (успех или провал).
    
    **Правила:**
    - Компания должна быть назначена на менеджера
    - Нельзя закрыть уже закрытую компанию
    - Менеджер может закрывать только свои компании
    - При закрытии статус компании автоматически меняется на CLOSED
    
    **Результаты:**
    - success: продажа состоялась
    - fail: отказ
    """
)
async def close_company(
    company_id: str,
    closure_data: ClosureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Закрыть сделку."""
    service = ClosureService(db)
    return service.close_company(company_id, closure_data, current_user)


@router.get(
    "/{company_id}/closure",
    response_model=ClosureResponse,
    summary="Получить закрытие по компании",
    description="Получить информацию о закрытии сделки."
)
async def get_closure(
    company_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить закрытие по компании."""
    service = ClosureService(db)
    return service.get_closure_by_company(company_id, current_user)
