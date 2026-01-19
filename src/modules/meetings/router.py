"""Роутер для работы со встречами."""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from src.database import get_db
from src.common.deps import get_current_active_user
from src.modules.users.models import User
from src.modules.meetings.schemas import (
    MeetingCreate,
    MeetingUpdate,
    MeetingResponse,
    MeetingListResponse
)
from src.modules.meetings.service import MeetingService

router = APIRouter(prefix="/companies", tags=["Meetings"])


@router.get(
    "/{company_id}/meetings",
    response_model=MeetingListResponse,
    summary="Получить встречи по компании",
    description="Получить список встреч по компании."
)
async def get_meetings(
    company_id: str,
    skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное количество записей"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить встречи по компании."""
    service = MeetingService(db)
    meetings, total = service.get_meetings_by_company(
        company_id=company_id,
        current_user=current_user,
        skip=skip,
        limit=limit
    )
    return MeetingListResponse(meetings=meetings, total=total)


@router.post(
    "/{company_id}/meetings",
    response_model=MeetingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Назначить встречу",
    description="""
    Назначить встречу для компании.
    
    **Правила:**
    - Компания должна быть назначена на менеджера
    - Нельзя назначить встречу для закрытой компании
    - Дата встречи должна быть в будущем
    - При создании встречи статус компании автоматически меняется на MEETING
    """
)
async def create_meeting(
    company_id: str,
    meeting_data: MeetingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Назначить встречу."""
    service = MeetingService(db)
    return service.create_meeting(company_id, meeting_data, current_user)


@router.patch(
    "/meetings/{meeting_id}",
    response_model=MeetingResponse,
    summary="Обновить встречу",
    description="""
    Обновить встречу (перенос, отмена, отметка о проведении).
    
    **Статусы:**
    - scheduled: запланирована
    - done: проведена
    - canceled: отменена
    
    При изменении статуса на done/canceled статус компании пересчитывается.
    """
)
async def update_meeting(
    meeting_id: str,
    meeting_data: MeetingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить встречу."""
    service = MeetingService(db)
    return service.update_meeting(meeting_id, meeting_data, current_user)
