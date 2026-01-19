"""Схемы Pydantic для компаний."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from src.modules.companies.models import CompanyStatus


class CompanyBase(BaseModel):
    """Базовая схема компании."""
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Название компании",
        examples=["ООО Рога и Копыта"]
    )
    industry: Optional[str] = Field(
        None,
        max_length=255,
        description="Отрасль",
        examples=["IT", "Производство", "Торговля"]
    )
    source: Optional[str] = Field(
        None,
        max_length=255,
        description="Источник лида",
        examples=["Холодный звонок", "Сайт", "Рекомендация"]
    )
    notes: Optional[str] = Field(
        None,
        description="Дополнительные заметки"
    )
    
    # Контактная информация компании
    phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Телефон компании",
        examples=["+7 (495) 123-45-67"]
    )
    email: Optional[str] = Field(
        None,
        max_length=255,
        description="Email компании",
        examples=["info@company.ru"]
    )
    website: Optional[str] = Field(
        None,
        max_length=255,
        description="Сайт компании",
        examples=["https://company.ru"]
    )
    address: Optional[str] = Field(
        None,
        description="Адрес компании",
        examples=["г. Москва, ул. Ленина, д. 1"]
    )
    
    # Контактное лицо (ЛПР)
    contact_person_name: Optional[str] = Field(
        None,
        max_length=255,
        description="ФИО контактного лица (ЛПР)",
        examples=["Иванов Иван Иванович"]
    )
    contact_person_position: Optional[str] = Field(
        None,
        max_length=255,
        description="Должность контактного лица",
        examples=["Генеральный директор", "Коммерческий директор"]
    )
    contact_person_phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Телефон контактного лица",
        examples=["+7 (916) 123-45-67"]
    )
    contact_person_email: Optional[str] = Field(
        None,
        max_length=255,
        description="Email контактного лица",
        examples=["ivanov@company.ru"]
    )
    
    # Цель работы
    purpose: Optional[str] = Field(
        None,
        description="Цель звонка/работы с компанией (что предлагаем, какой продукт/услуга)",
        examples=["Предложить внедрение CRM-системы", "Продажа оборудования"]
    )


class CompanyCreate(CompanyBase):
    """Схема создания компании."""
    pass


class CompanyUpdate(BaseModel):
    """Схема обновления компании."""
    
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Название компании"
    )
    industry: Optional[str] = Field(
        None,
        max_length=255,
        description="Отрасль"
    )
    source: Optional[str] = Field(
        None,
        max_length=255,
        description="Источник лида"
    )
    notes: Optional[str] = Field(
        None,
        description="Дополнительные заметки"
    )
    phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Телефон компании"
    )
    email: Optional[str] = Field(
        None,
        max_length=255,
        description="Email компании"
    )
    website: Optional[str] = Field(
        None,
        max_length=255,
        description="Сайт компании"
    )
    address: Optional[str] = Field(
        None,
        description="Адрес компании"
    )
    contact_person_name: Optional[str] = Field(
        None,
        max_length=255,
        description="ФИО контактного лица"
    )
    contact_person_position: Optional[str] = Field(
        None,
        max_length=255,
        description="Должность контактного лица"
    )
    contact_person_phone: Optional[str] = Field(
        None,
        max_length=50,
        description="Телефон контактного лица"
    )
    contact_person_email: Optional[str] = Field(
        None,
        max_length=255,
        description="Email контактного лица"
    )
    purpose: Optional[str] = Field(
        None,
        description="Цель работы с компанией"
    )


class CompanyResponse(CompanyBase):
    """Схема ответа с данными компании."""
    
    id: str = Field(..., description="ID компании")
    assigned_user_id: Optional[str] = Field(None, description="ID назначенного менеджера")
    status: CompanyStatus = Field(..., description="Статус в воронке")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    
    model_config = ConfigDict(from_attributes=True)


class CompanyListResponse(BaseModel):
    """Схема списка компаний."""
    
    companies: list[CompanyResponse] = Field(..., description="Список компаний")
    total: int = Field(..., description="Общее количество")


class AssignRequest(BaseModel):
    """Схема запроса на назначение компании."""
    
    reason: Optional[str] = Field(
        None,
        description="Причина назначения (опционально)"
    )


class UnassignRequest(BaseModel):
    """Схема запроса на снятие компании."""
    
    reason: str = Field(
        ...,
        min_length=1,
        description="Причина снятия (обязательно для lead/admin)"
    )
