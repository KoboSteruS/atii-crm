"""Репозиторий для работы с закрытиями сделок."""
from typing import Optional
from sqlalchemy.orm import Session
from src.modules.closures.models import Closure, CloseResult


class ClosureRepository:
    """Репозиторий для работы с закрытиями в БД."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def get_by_company(self, company_id: str) -> Optional[Closure]:
        """
        Получить закрытие по компании.
        
        Args:
            company_id: ID компании
            
        Returns:
            Объект закрытия или None
        """
        return self.db.query(Closure).filter(Closure.company_id == company_id).first()
    
    def create(
        self,
        company_id: str,
        result: CloseResult,
        reason: str = None
    ) -> Closure:
        """
        Создать закрытие.
        
        Args:
            company_id: ID компании
            result: Результат
            reason: Причина
            
        Returns:
            Созданное закрытие
        """
        closure = Closure(
            company_id=company_id,
            result=result,
            reason=reason
        )
        self.db.add(closure)
        self.db.commit()
        self.db.refresh(closure)
        return closure
    
    def delete(self, closure: Closure) -> None:
        """
        Удалить закрытие (для переоткрытия сделки).
        
        Args:
            closure: Объект закрытия
        """
        self.db.delete(closure)
        self.db.commit()
