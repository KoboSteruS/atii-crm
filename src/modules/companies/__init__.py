"""Модуль управления компаниями."""
from src.modules.companies.models import Company, CompanyStatus
from src.modules.companies.router import router

__all__ = ["Company", "CompanyStatus", "router"]
