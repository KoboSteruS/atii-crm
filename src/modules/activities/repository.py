"""Репозиторий для работы с действиями."""
from typing import List
from sqlalchemy.orm import Session
from src.modules.activities.models import Activity, ActivityType, CallOutcome


class ActivityRepository:
    """
    Репозиторий для работы с действиями в БД.
    
    ⚠️ ВАЖНО: Append-only - нет методов update и delete!
    """
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def get_by_company(
        self,
        company_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Activity]:
        """
        Получить действия по компании.
        
        Args:
            company_id: ID компании
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Список действий
        """
        return (
            self.db.query(Activity)
            .filter(Activity.company_id == company_id)
            .order_by(Activity.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def count_by_company(self, company_id: str) -> int:
        """
        Подсчитать количество действий по компании.
        
        Args:
            company_id: ID компании
            
        Returns:
            Количество действий
        """
        return self.db.query(Activity).filter(Activity.company_id == company_id).count()
    
    def create(
        self,
        company_id: str,
        user_id: str,
        type: ActivityType,
        outcome: CallOutcome = None,
        comment: str = None,
        meta: dict = None
    ) -> Activity:
        """
        Создать действие.
        
        Args:
            company_id: ID компании
            user_id: ID пользователя
            type: Тип действия
            outcome: Результат (для звонков)
            comment: Комментарий
            meta: Метаданные
            
        Returns:
            Созданное действие
        """
        activity = Activity(
            company_id=company_id,
            user_id=user_id,
            type=type,
            outcome=outcome,
            comment=comment,
            meta=meta or {}
        )
        self.db.add(activity)
        self.db.commit()
        self.db.refresh(activity)
        return activity
    
    def has_any_activity(self, company_id: str) -> bool:
        """
        Проверить наличие хотя бы одного действия по компании.
        
        Args:
            company_id: ID компании
            
        Returns:
            True если есть хотя бы одно действие
        """
        return self.db.query(Activity).filter(Activity.company_id == company_id).count() > 0
