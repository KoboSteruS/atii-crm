"""Сервис для работы с действиями (бизнес-логика)."""
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.modules.activities.models import Activity, ActivityType
from src.modules.activities.repository import ActivityRepository
from src.modules.activities.schemas import ActivityCreate
from src.modules.companies.repository import CompanyRepository
from src.modules.companies.models import CompanyStatus
from src.modules.users.models import User, UserRole


class ActivityService:
    """Сервис для работы с действиями."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.repo = ActivityRepository(db)
        self.company_repo = CompanyRepository(db)
        self.db = db
    
    def get_activities_by_company(
        self,
        company_id: str,
        current_user: User,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Activity], int]:
        """
        Получить действия по компании.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Кортеж (список действий, общее количество)
            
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
        
        activities = self.repo.get_by_company(company_id, skip=skip, limit=limit)
        total = self.repo.count_by_company(company_id)
        
        return activities, total
    
    def create_activity(
        self,
        company_id: str,
        activity_data: ActivityCreate,
        current_user: User
    ) -> Activity:
        """
        Создать действие.
        
        Логика:
        1. Проверка существования компании
        2. Если компания свободна (не назначена) - автоматически назначить на текущего менеджера
        3. Проверка прав (менеджер может добавлять действия только к своим компаниям)
        4. Валидация: для type=call обязательно указать outcome
        5. Создание действия
        6. Пересчёт статуса компании
        
        Args:
            company_id: ID компании
            activity_data: Данные действия
            current_user: Текущий пользователь
            
        Returns:
            Созданное действие
            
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
        
        # Если компания свободна - автоматически назначаем на текущего менеджера
        if company.assigned_user_id is None:
            if company.status == CompanyStatus.CLOSED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Нельзя добавлять действия к закрытой компании"
                )
            company = self.company_repo.assign(company, current_user.id)
        
        # Проверка прав: менеджер может добавлять действия только к своим компаниям
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав для добавления действий к этой компании"
                )
        
        # Валидация: для звонков обязательно указать outcome
        if activity_data.type == ActivityType.CALL and activity_data.outcome is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Для звонков обязательно указать результат (outcome)"
            )
        
        # Создание действия
        activity = self.repo.create(
            company_id=company_id,
            user_id=current_user.id,
            type=activity_data.type,
            outcome=activity_data.outcome,
            comment=activity_data.comment,
            meta=activity_data.meta
        )
        
        # Пересчёт статуса компании
        self._recalculate_company_status(company)
        
        return activity
    
    def _recalculate_company_status(self, company) -> None:
        """
        Пересчитать статус компании на основе событий.
        
        Правило приоритета:
        1. Если есть closure -> closed
        2. Если есть scheduled meeting -> meeting
        3. Если assigned_user_id != null -> in_progress
        4. Иначе -> new
        
        Args:
            company: Объект компании
        """
        # Импорт здесь, чтобы избежать циклических зависимостей
        from src.modules.closures.repository import ClosureRepository
        from src.modules.meetings.repository import MeetingRepository
        
        closure_repo = ClosureRepository(self.db)
        meeting_repo = MeetingRepository(self.db)
        
        # Проверка closure
        if closure_repo.get_by_company(company.id):
            new_status = CompanyStatus.CLOSED
        # Проверка scheduled meeting
        elif meeting_repo.has_scheduled_meeting(company.id):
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
