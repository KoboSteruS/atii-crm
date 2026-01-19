"""Главный файл приложения FastAPI."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import time
from src.config import settings
from src.database import engine, Base, SessionLocal
from src.common.security import hash_password

# Импорт роутеров
from src.modules.auth.router import router as auth_router
from src.modules.users.router import router as users_router
from src.modules.companies.router import router as companies_router
from src.modules.activities.router import router as activities_router
from src.modules.meetings.router import router as meetings_router
from src.modules.closures.router import router as closures_router

# Создание приложения
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    **ATII CRM** - профессиональная CRM-система для отдела продаж.
    
    ## Особенности
    
    - ✅ **Защита от дублей**: компания может быть назначена только одному менеджеру
    - ✅ **Строгая воронка**: статусы меняются автоматически на основе действий
    - ✅ **Append-only лог**: все действия записываются и не могут быть изменены
    - ✅ **JWT авторизация**: access + refresh tokens
    - ✅ **RBAC**: admin / lead / manager
    - ✅ **Готово под телефонию**: meta-поля для интеграции
    
    ## Роли
    
    - **admin**: полный доступ + управление пользователями
    - **lead**: видит всё, может переназначать компании
    - **manager**: работает только со своими компаниями
    
    ## Статусы компаний
    
    1. **new** - новая компания (свободна)
    2. **in_progress** - в работе (назначена менеджеру)
    3. **meeting** - назначена встреча
    4. **closed** - завершена (успех/провал)
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Middleware для логирования всех запросов
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Логируем входящий запрос
    logger.info(f"🔵 [{request.method}] {request.url.path}")
    if request.query_params:
        logger.info(f"   Query: {dict(request.query_params)}")
    
    # Выполняем запрос
    response = await call_next(request)
    
    # Логируем результат
    process_time = time.time() - start_time
    status_emoji = "✅" if response.status_code < 400 else "❌"
    logger.info(f"{status_emoji} [{request.method}] {request.url.path} - {response.status_code} ({process_time:.3f}s)")
    
    return response

# CORS (разрешаем всё для dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешаем все источники
    allow_credentials=False,  # Должно быть False когда allow_origins = ["*"]
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(users_router, prefix=settings.API_PREFIX)
app.include_router(companies_router, prefix=settings.API_PREFIX)
app.include_router(activities_router, prefix=settings.API_PREFIX)
app.include_router(meetings_router, prefix=settings.API_PREFIX)
app.include_router(closures_router, prefix=settings.API_PREFIX)


@app.on_event("startup")
async def startup_event():
    """Действия при запуске приложения."""
    logger.info(f"🚀 Запуск {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"📊 База данных: {settings.DATABASE_URL}")
    logger.info(f"🔒 CORS origins: {settings.CORS_ORIGINS}")
    
    # Создание таблиц (для разработки, в продакшене использовать Alembic)
    # Base.metadata.create_all(bind=engine)
    
    # Создание админа если его нет
    create_admin_if_not_exists()


@app.on_event("shutdown")
async def shutdown_event():
    """Действия при остановке приложения."""
    logger.info(f"🛑 Остановка {settings.APP_NAME}")


@app.get("/", tags=["Health"])
async def root():
    """Корневой эндпоинт (проверка работы API)."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Проверка здоровья приложения."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


def create_admin_if_not_exists():
    """Создание админа при первом запуске."""
    from src.modules.users.models import User, UserRole
    
    db = SessionLocal()
    try:
        # Проверка существования админа
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
        
        if not admin:
            logger.info("👤 Создание администратора...")
            admin = User(
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                name=settings.ADMIN_NAME,
                role=UserRole.ADMIN
            )
            db.add(admin)
            db.commit()
            logger.success(f"✅ Администратор создан: {settings.ADMIN_EMAIL}")
            logger.warning(f"⚠️  Пароль: {settings.ADMIN_PASSWORD} (смените в продакшене!)")
        else:
            logger.info(f"👤 Администратор уже существует: {settings.ADMIN_EMAIL}")
    
    except Exception as e:
        logger.error(f"❌ Ошибка при создании администратора: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
