"""Сервис для работы с закрытиями сделок (бизнес-логика)."""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.modules.closures.models import Closure
from src.modules.closures.repository import ClosureRepository
from src.modules.closures.schemas import ClosureCreate
from src.modules.companies.repository import CompanyRepository
from src.modules.companies.models import CompanyStatus
from src.modules.users.models import User, UserRole


class ClosureService:
    """Сервис для работы с закрытиями сделок."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.repo = ClosureRepository(db)
        self.company_repo = CompanyRepository(db)
        self.db = db
    
    def close_company(
        self,
        company_id: str,
        closure_data: ClosureCreate,
        current_user: User
    ) -> Closure:
        """
        Закрыть сделку.
        
        Args:
            company_id: ID компании
            closure_data: Данные закрытия
            current_user: Текущий пользователь
            
        Returns:
            Созданное закрытие
            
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
                detail="Нельзя закрыть неназначенную компанию"
            )
        
        # Проверка прав: менеджер может закрывать только свои компании
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав для закрытия этой компании"
                )
        
        # Проверка: компания уже закрыта?
        existing_closure = self.repo.get_by_company(company_id)
        if existing_closure:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Компания уже закрыта"
            )
        
        try:
            # Создание закрытия
            closure = self.repo.create(
                company_id=company_id,
                result=closure_data.result,
                reason=closure_data.reason
            )
            
            # Обновление статуса компании
            company.status = CompanyStatus.CLOSED
            self.db.commit()
            
            return closure
            
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Компания уже закрыта"
            )
    
    def get_closure_by_company(self, company_id: str, current_user: User) -> Closure:
        """
        Получить закрытие по компании.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь
            
        Returns:
            Объект закрытия
            
        Raises:
            HTTPException: Если закрытие не найдено или нет доступа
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
        
        closure = self.repo.get_by_company(company_id)
        if not closure:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Закрытие не найдено (компания не закрыта)"
            )
        
        return closure
