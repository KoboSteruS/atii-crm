"""Репозиторий для работы со встречами."""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from src.modules.meetings.models import Meeting, MeetingFormat, MeetingStatus


class MeetingRepository:
    """Репозиторий для работы со встречами в БД."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def get_by_id(self, meeting_id: str) -> Optional[Meeting]:
        """
        Получить встречу по ID.
        
        Args:
            meeting_id: ID встречи
            
        Returns:
            Объект встречи или None
        """
        return self.db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    def get_by_company(
        self,
        company_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Meeting]:
        """
        Получить встречи по компании.
        
        Args:
            company_id: ID компании
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            
        Returns:
            Список встреч
        """
        return (
            self.db.query(Meeting)
            .filter(Meeting.company_id == company_id)
            .order_by(Meeting.scheduled_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def count_by_company(self, company_id: str) -> int:
        """
        Подсчитать количество встреч по компании.
        
        Args:
            company_id: ID компании
            
        Returns:
            Количество встреч
        """
        return self.db.query(Meeting).filter(Meeting.company_id == company_id).count()
    
    def has_scheduled_meeting(self, company_id: str) -> bool:
        """
        Проверить наличие запланированной встречи.
        
        Args:
            company_id: ID компании
            
        Returns:
            True если есть запланированная встреча
        """
        return (
            self.db.query(Meeting)
            .filter(
                Meeting.company_id == company_id,
                Meeting.status == MeetingStatus.SCHEDULED
            )
            .count() > 0
        )
    
    def create(
        self,
        company_id: str,
        scheduled_at: datetime,
        format: MeetingFormat
    ) -> Meeting:
        """
        Создать встречу.
        
        Args:
            company_id: ID компании
            scheduled_at: Дата и время встречи
            format: Формат встречи
            
        Returns:
            Созданная встреча
        """
        meeting = Meeting(
            company_id=company_id,
            scheduled_at=scheduled_at,
            format=format,
            status=MeetingStatus.SCHEDULED
        )
        self.db.add(meeting)
        self.db.commit()
        self.db.refresh(meeting)
        return meeting
    
    def update(self, meeting: Meeting, **kwargs) -> Meeting:
        """
        Обновить встречу.
        
        Args:
            meeting: Объект встречи
            **kwargs: Поля для обновления
            
        Returns:
            Обновлённая встреча
        """
        for key, value in kwargs.items():
            if value is not None:
                setattr(meeting, key, value)
        
        self.db.commit()
        self.db.refresh(meeting)
        return meeting
    
    def delete(self, meeting: Meeting) -> None:
        """
        Удалить встречу.
        
        Args:
            meeting: Объект встречи
        """
        self.db.delete(meeting)
        self.db.commit()
