"""Роутер для работы с действиями."""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from src.database import get_db
from src.common.deps import get_current_active_user
from src.modules.users.models import User
from src.modules.activities.schemas import (
    ActivityCreate,
    ActivityResponse,
    ActivityListResponse
)
from src.modules.activities.service import ActivityService

router = APIRouter(prefix="/companies", tags=["Activities"])


@router.get(
    "/{company_id}/activities",
    response_model=ActivityListResponse,
    summary="Получить действия по компании",
    description="""
    Получить историю действий (звонки, заметки, письма) по компании.
    
    ⚠️ Append-only лог: записи нельзя редактировать или удалять.
    """
)
async def get_activities(
    company_id: str,
    skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное количество записей"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить действия по компании."""
    service = ActivityService(db)
    activities, total = service.get_activities_by_company(
        company_id=company_id,
        current_user=current_user,
        skip=skip,
        limit=limit
    )
    return ActivityListResponse(activities=activities, total=total)


@router.post(
    "/{company_id}/activities",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить действие",
    description="""
    Добавить действие (звонок, заметку, письмо) к компании.
    
    **Логика:**
    - Если компания свободна - автоматически назначается на текущего менеджера
    - Для звонков (type=call) обязательно указать outcome
    - Статус компании пересчитывается автоматически
    
    **Для звонков:**
    - outcome: результат звонка (no_answer, busy, callback, connected, wrong_number, not_interested)
    - meta: можно передать call_id, duration, recording_url для интеграции с телефонией
    """
)
async def create_activity(
    company_id: str,
    activity_data: ActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Добавить действие."""
    service = ActivityService(db)
    return service.create_activity(company_id, activity_data, current_user)
