"""Репозиторий для работы с компаниями."""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from src.modules.companies.models import Company, CompanyStatus


class CompanyRepository:
    """Репозиторий для работы с компаниями в БД."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия БД
        """
        self.db = db
    
    def get_by_id(self, company_id: str) -> Optional[Company]:
        """
        Получить компанию по ID.
        
        Args:
            company_id: ID компании
            
        Returns:
            Объект компании или None
        """
        return self.db.query(Company).filter(Company.id == company_id).first()
    
    def get_by_id_for_update(self, company_id: str) -> Optional[Company]:
        """
        Получить компанию по ID с блокировкой для обновления.
        
        Args:
            company_id: ID компании
            
        Returns:
            Объект компании или None
        """
        return self.db.query(Company).filter(Company.id == company_id).with_for_update().first()
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[CompanyStatus] = None,
        assigned_user_id: Optional[str] = None,
        search: Optional[str] = None,
        include_unassigned: bool = False
    ) -> List[Company]:
        """
        Получить список компаний с фильтрами.
        
        Args:
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей
            status: Фильтр по статусу
            assigned_user_id: Фильтр по назначенному менеджеру
            search: Поиск по названию
            include_unassigned: Включить неназначенные компании
            
        Returns:
            Список компаний
        """
        query = self.db.query(Company)
        
        # Фильтр по статусу
        if status:
            query = query.filter(Company.status == status)
        
        # Фильтр по менеджеру
        if assigned_user_id:
            if include_unassigned:
                query = query.filter(
                    or_(
                        Company.assigned_user_id == assigned_user_id,
                        Company.assigned_user_id.is_(None)
                    )
                )
            else:
                query = query.filter(Company.assigned_user_id == assigned_user_id)
        elif include_unassigned:
            query = query.filter(Company.assigned_user_id.is_(None))
        
        # Поиск по названию
        if search:
            query = query.filter(Company.name.ilike(f"%{search}%"))
        
        return query.order_by(Company.created_at.desc()).offset(skip).limit(limit).all()
    
    def count(
        self,
        status: Optional[CompanyStatus] = None,
        assigned_user_id: Optional[str] = None,
        search: Optional[str] = None,
        include_unassigned: bool = False
    ) -> int:
        """
        Подсчитать количество компаний с фильтрами.
        
        Args:
            status: Фильтр по статусу
            assigned_user_id: Фильтр по назначенному менеджеру
            search: Поиск по названию
            include_unassigned: Включить неназначенные компании
            
        Returns:
            Количество компаний
        """
        query = self.db.query(Company)
        
        if status:
            query = query.filter(Company.status == status)
        
        if assigned_user_id:
            if include_unassigned:
                query = query.filter(
                    or_(
                        Company.assigned_user_id == assigned_user_id,
                        Company.assigned_user_id.is_(None)
                    )
                )
            else:
                query = query.filter(Company.assigned_user_id == assigned_user_id)
        elif include_unassigned:
            query = query.filter(Company.assigned_user_id.is_(None))
        
        if search:
            query = query.filter(Company.name.ilike(f"%{search}%"))
        
        return query.count()
    
    def create(
        self,
        name: str,
        industry: Optional[str] = None,
        source: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Company:
        """
        Создать компанию.
        
        Args:
            name: Название
            industry: Отрасль
            source: Источник
            notes: Заметки
            
        Returns:
            Созданная компания
        """
        company = Company(
            name=name,
            industry=industry,
            source=source,
            notes=notes,
            status=CompanyStatus.NEW
        )
        self.db.add(company)
        self.db.commit()
        self.db.refresh(company)
        return company
    
    def update(self, company: Company, **kwargs) -> Company:
        """
        Обновить компанию.
        
        Args:
            company: Объект компании
            **kwargs: Поля для обновления
            
        Returns:
            Обновлённая компания
        """
        for key, value in kwargs.items():
            if value is not None:
                setattr(company, key, value)
        
        # Увеличиваем версию для оптимистической блокировки
        company.lock_version += 1
        
        self.db.commit()
        self.db.refresh(company)
        return company
    
    def assign(self, company: Company, user_id: str) -> Company:
        """
        Назначить компанию менеджеру.
        
        Args:
            company: Объект компании
            user_id: ID менеджера
            
        Returns:
            Обновлённая компания
        """
        company.assigned_user_id = user_id
        company.status = CompanyStatus.IN_PROGRESS
        company.lock_version += 1
        
        self.db.commit()
        self.db.refresh(company)
        return company
    
    def unassign(self, company: Company) -> Company:
        """
        Снять компанию с менеджера.
        
        Args:
            company: Объект компании
            
        Returns:
            Обновлённая компания
        """
        company.assigned_user_id = None
        company.status = CompanyStatus.NEW
        company.lock_version += 1
        
        self.db.commit()
        self.db.refresh(company)
        return company
    
    def delete(self, company: Company) -> None:
        """
        Удалить компанию.
        
        Args:
            company: Объект компании
        """
        self.db.delete(company)
        self.db.commit()
