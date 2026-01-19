"""Сервис для работы с компаниями (бизнес-логика)."""
from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.modules.companies.models import Company, CompanyStatus
from src.modules.companies.repository import CompanyRepository
from src.modules.companies.schemas import CompanyCreate, CompanyUpdate
from src.modules.users.models import User, UserRole


class CompanyService:
    """Сервис для работы с компаниями."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия БД
        """
        self.repo = CompanyRepository(db)
        self.db = db
    
    def get_company_by_id(self, company_id: str, current_user: User) -> Company:
        """
        Получить компанию по ID.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь
            
        Returns:
            Объект компании
            
        Raises:
            HTTPException: Если компания не найдена или нет доступа
        """
        company = self.repo.get_by_id(company_id)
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
        
        return company
    
    def get_all_companies(
        self,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
        status_filter: Optional[CompanyStatus] = None,
        assigned: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[Company], int]:
        """
        Получить список компаний с фильтрами.
        
        Args:
            current_user: Текущий пользователь
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            status_filter: Фильтр по статусу
            assigned: Фильтр по назначению (me|null|user_id)
            search: Поиск по названию
            
        Returns:
            Кортеж (список компаний, общее количество)
        """
        assigned_user_id = None
        include_unassigned = False
        
        # Обработка фильтра assigned
        if assigned == "me":
            assigned_user_id = current_user.id
        elif assigned == "null":
            include_unassigned = True
        elif assigned:
            assigned_user_id = assigned
        
        # Менеджер видит только свои компании + свободные
        if current_user.role == UserRole.MANAGER:
            assigned_user_id = current_user.id
            include_unassigned = True
        
        companies = self.repo.get_all(
            skip=skip,
            limit=limit,
            status=status_filter,
            assigned_user_id=assigned_user_id,
            search=search,
            include_unassigned=include_unassigned
        )
        
        total = self.repo.count(
            status=status_filter,
            assigned_user_id=assigned_user_id,
            search=search,
            include_unassigned=include_unassigned
        )
        
        return companies, total
    
    def create_company(self, company_data: CompanyCreate) -> Company:
        """
        Создать компанию.
        
        Args:
            company_data: Данные компании
            
        Returns:
            Созданная компания
        """
        return self.repo.create(
            name=company_data.name,
            industry=company_data.industry,
            source=company_data.source,
            notes=company_data.notes
        )
    
    def update_company(
        self,
        company_id: str,
        company_data: CompanyUpdate,
        current_user: User
    ) -> Company:
        """
        Обновить компанию.
        
        Args:
            company_id: ID компании
            company_data: Данные для обновления
            current_user: Текущий пользователь
            
        Returns:
            Обновлённая компания
            
        Raises:
            HTTPException: Если нет прав или компания не найдена
        """
        company = self.get_company_by_id(company_id, current_user)
        
        # Менеджер может редактировать только свои компании
        if current_user.role == UserRole.MANAGER:
            if company.assigned_user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав для редактирования этой компании"
                )
        
        return self.repo.update(
            company,
            name=company_data.name,
            industry=company_data.industry,
            source=company_data.source,
            notes=company_data.notes
        )
    
    def assign_company(self, company_id: str, current_user: User) -> Company:
        """
        Назначить компанию менеджеру (взять в работу).
        
        КРИТИЧНО: защита от дублей - атомарная операция с блокировкой.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь (менеджер)
            
        Returns:
            Назначенная компания
            
        Raises:
            HTTPException: Если компания уже занята или закрыта
        """
        # Получаем компанию с блокировкой FOR UPDATE
        company = self.repo.get_by_id_for_update(company_id)
        
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Компания не найдена"
            )
        
        # Проверка: компания должна быть свободна
        if company.assigned_user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Компания уже назначена другому менеджеру"
            )
        
        # Проверка: нельзя взять закрытую компанию
        if company.status == CompanyStatus.CLOSED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя взять закрытую компанию"
            )
        
        # Назначаем компанию
        return self.repo.assign(company, current_user.id)
    
    def unassign_company(
        self,
        company_id: str,
        reason: str,
        current_user: User
    ) -> Company:
        """
        Снять компанию с менеджера.
        
        Args:
            company_id: ID компании
            reason: Причина снятия
            current_user: Текущий пользователь (lead/admin)
            
        Returns:
            Снятая компания
            
        Raises:
            HTTPException: Если нет прав или компания не назначена
        """
        # Только lead и admin могут снимать компании
        if current_user.role not in [UserRole.LEAD, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для снятия компании"
            )
        
        company = self.repo.get_by_id_for_update(company_id)
        
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Компания не найдена"
            )
        
        if company.assigned_user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Компания не назначена"
            )
        
        # TODO: Логировать причину снятия в activities
        
        return self.repo.unassign(company)
    
    def delete_company(self, company_id: str, current_user: User) -> None:
        """
        Удалить компанию.
        
        Args:
            company_id: ID компании
            current_user: Текущий пользователь
            
        Raises:
            HTTPException: Если нет прав или компания не найдена
        """
        # Только admin может удалять
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Только администратор может удалять компании"
            )
        
        company = self.repo.get_by_id(company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Компания не найдена"
            )
        
        self.repo.delete(company)
