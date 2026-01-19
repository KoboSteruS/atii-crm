"""Сервис для работы со встречами (бизнес-логика)."""
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.modules.meetings.models import Meeting, MeetingStatus
from src.modules.meetings.repository import MeetingRepository
from src.modules.meetings.schemas import MeetingCreate, MeetingUpdate
from src.modules.companies.repository import CompanyRepository
from src.modules.companies.models import CompanyStatus
from src.modules.users.models import User, UserRole


class MeetingService:
    """Сервис для работы со встречами."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.repo = MeetingRepository(db)
        self.company_repo = CompanyRepository(db)
        self.db = db
    
    def get_meetings_by_company(
        self,
        company_id: str,
        current_user: User,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Meeting], int]:
        """
        Получить встречи по компании.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Кортеж (список встреч, общее количество)
            
        Raises:
            HTTPException: Если компания не найдена или нет доступа
        """
        company = self.company_repo.get_by_id(company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Компания не найдена"
            )
        
        # Проверка доступа: менеджер видит только свои компании
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет доступа к этой компании"
                )
        
        meetings = self.repo.get_by_company(company_id, skip=skip, limit=limit)
        total = self.repo.count_by_company(company_id)
        
        return meetings, total
    
    def create_meeting(
        self,
        company_id: str,
        meeting_data: MeetingCreate,
        current_user: User
    ) -> Meeting:
        """
        Создать встречу.
        
        Args:
            company_id: ID компании
            meeting_data: Данные встречи
            current_user: Текущий пользователь
            
        Returns:
            Созданная встреча
            
        Raises:
            HTTPException: Если ошибка валидации или нет прав
        """
        # Получаем компанию с блокировкой
        company = self.company_repo.get_by_id_for_update(company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Компания не найдена"
            )
        
        # Проверка: компания должна быть назначена
        if company.assigned_user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя назначить встречу для неназначенной компании"
            )
        
        # Проверка прав: менеджер может назначать встречи только для своих компаний
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав для назначения встречи к этой компании"
                )
        
        # Проверка: нельзя назначить встречу для закрытой компании
        if company.status == CompanyStatus.CLOSED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя назначить встречу для закрытой компании"
            )
        
        # Создание встречи
        meeting = self.repo.create(
            company_id=company_id,
            scheduled_at=meeting_data.scheduled_at,
            format=meeting_data.format
        )
        
        # Обновление статуса компании
        if company.status != CompanyStatus.MEETING:
            company.status = CompanyStatus.MEETING
            self.db.commit()
        
        return meeting
    
    def update_meeting(
        self,
        meeting_id: str,
        meeting_data: MeetingUpdate,
        current_user: User
    ) -> Meeting:
        """
        Обновить встречу.
        
        Args:
            meeting_id: ID встречи
            meeting_data: Данные для обновления
            current_user: Текущий пользователь
            
        Returns:
            Обновлённая встреча
            
        Raises:
            HTTPException: Если нет прав или встреча не найдена
        """
        meeting = self.repo.get_by_id(meeting_id)
        if not meeting:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Встреча не найдена"
            )
        
        company = self.company_repo.get_by_id(meeting.company_id)
        
        # Проверка прав: менеджер может редактировать встречи только для своих компаний
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав для редактирования этой встречи"
                )
        
        # Обновление встречи
        meeting = self.repo.update(
            meeting,
            scheduled_at=meeting_data.scheduled_at,
            format=meeting_data.format,
            status=meeting_data.status
        )
        
        # Пересчёт статуса компании если встреча отменена или проведена
        if meeting_data.status in [MeetingStatus.CANCELED, MeetingStatus.DONE]:
            self._recalculate_company_status(company)
        
        return meeting
    
    def _recalculate_company_status(self, company) -> None:
        """
        Пересчитать статус компании на основе событий.
        
        Args:
            company: Объект компании
        """
        from src.modules.closures.repository import ClosureRepository
        
        closure_repo = ClosureRepository(self.db)
        
        # Проверка closure
        if closure_repo.get_by_company(company.id):
            new_status = CompanyStatus.CLOSED
        # Проверка scheduled meeting
        elif self.repo.has_scheduled_meeting(company.id):
            new_status = CompanyStatus.MEETING
        # Проверка назначения
        elif company.assigned_user_id:
            new_status = CompanyStatus.IN_PROGRESS
        else:
            new_status = CompanyStatus.NEW
        
        # Обновление статуса если изменился
        if company.status != new_status:
            company.status = new_status
            self.db.commit()
