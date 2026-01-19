# ATII CRM

**Профессиональная CRM-система для отдела продаж с защитой от дублирования звонков и строгой воронкой.**

## Особенности

- ✅ **Защита от дублей**: компания может быть назначена только одному менеджеру
- ✅ **Строгая воронка**: статусы меняются автоматически на основе действий
- ✅ **Append-only лог**: все действия записываются и не могут быть изменены
- ✅ **JWT авторизация**: access + refresh tokens
- ✅ **RBAC**: admin / lead / manager
- ✅ **Готово под телефонию**: meta-поля для интеграции

## Технологии

### Backend
- **Framework**: FastAPI + SQLAlchemy + Alembic
- **Database**: SQLite (легко мигрировать на PostgreSQL)
- **Auth**: JWT (python-jose + passlib + bcrypt)
- **Logging**: Loguru
- **Docs**: Swagger UI (автоматически)

### Frontend
- **Framework**: React 18 + TypeScript + Vite
- **UI**: Radix UI + Tailwind CSS
- **Icons**: Lucide React
- **State**: React Hooks
- **API**: Fetch API с JWT токенами

## Установка

### 1. Клонировать репозиторий

```bash
git clone <repo-url>
cd ATIICRM
```

### 2. Создать виртуальное окружение

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить переменные окружения

```bash
# Скопировать .env.example в .env
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Отредактировать .env (изменить SECRET_KEY и пароль админа)
```

### 5. Применить миграции

```bash
alembic upgrade head
```

### 6. Запустить приложение

```bash
# Development
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Использование

### Swagger UI

Откройте в браузере: [http://localhost:8000/docs](http://localhost:8000/docs)

### Первый вход

По умолчанию создаётся админ:

- **Email**: `admin@atii.com`
- **Password**: `admin123`

⚠️ **Обязательно смените пароль в продакшене!**

### Frontend

```bash
cd "Admin Panel for CRM"
npm install
npm run dev
```

Откройте в браузере: [http://localhost:5173](http://localhost:5173)

## API Endpoints

### Auth

- `POST /api/v1/auth/login` - Вход (получить токены)
- `POST /api/v1/auth/refresh` - Обновить access token
- `POST /api/v1/auth/logout` - Выход

### Users

- `GET /api/v1/users` - Список пользователей (admin)
- `POST /api/v1/users` - Создать пользователя (admin)
- `GET /api/v1/users/me` - Текущий пользователь
- `PATCH /api/v1/users/{id}` - Обновить пользователя

### Companies

- `GET /api/v1/companies` - Список компаний (фильтры: status, assigned, search)
- `POST /api/v1/companies` - Создать компанию
- `GET /api/v1/companies/{id}` - Карточка компании
- `POST /api/v1/companies/{id}/assign` - Взять компанию в работу
- `POST /api/v1/companies/{id}/unassign` - Снять компанию (lead/admin)

### Activities

- `POST /api/v1/companies/{id}/activities` - Добавить действие (звонок/заметка)
- `GET /api/v1/companies/{id}/activities` - История действий

### Meetings

- `POST /api/v1/companies/{id}/meetings` - Назначить встречу
- `PATCH /api/v1/meetings/{id}` - Обновить встречу (перенос/отмена)

### Closures

- `POST /api/v1/companies/{id}/close` - Закрыть сделку (успех/провал)

## Статусы компаний

1. **new** - Новая компания (свободна)
2. **in_progress** - В работе (назначена менеджеру)
3. **meeting** - Назначена встреча
4. **closed** - Завершена (успех/провал)

## Роли

- **admin** - Полный доступ + управление пользователями
- **lead** - Видит всё, может переназначать компании
- **manager** - Работает только со своими компаниями

## Разработка

### Создать миграцию

```bash
alembic revision --autogenerate -m "описание изменений"
```

### Применить миграции

```bash
alembic upgrade head
```

### Откатить миграцию

```bash
alembic downgrade -1
```

## Структура проекта

```
ATIICRM/
├── src/                        # Backend (FastAPI)
│   ├── main.py                 # Точка входа
│   ├── config.py               # Конфигурация
│   ├── database/               # БД и сессии
│   ├── common/                 # Общие утилиты
│   │   ├── base_model.py       # BaseModel с uuid, timestamps
│   │   ├── deps.py             # Dependencies (auth, db)
│   │   ├── security.py         # JWT, хеширование
│   │   └── rbac.py             # Проверка прав
│   └── modules/
│       ├── auth/               # Аутентификация
│       ├── users/              # Пользователи
│       ├── companies/          # Компании
│       ├── activities/         # Действия (звонки, заметки)
│       ├── meetings/           # Встречи
│       └── closures/           # Закрытие сделок
├── Admin Panel for CRM/        # Frontend (React + Vite)
│   ├── src/
│   │   ├── App.tsx             # Главный компонент
│   │   ├── components/         # React компоненты
│   │   ├── lib/                # API клиент, утилиты
│   │   ├── types/              # TypeScript типы
│   │   └── styles/             # CSS стили
│   ├── package.json
│   └── vite.config.ts
├── alembic/                    # Миграции
├── requirements.txt            # Python зависимости
├── .env                        # Переменные окружения
├── DEPLOY.md                   # Инструкция по деплою
├── CHECKLIST.md                # Чек-лист перед деплоем
└── README.md
```

## Миграция на PostgreSQL

Для продакшена рекомендуется PostgreSQL:

1. Установить `psycopg2-binary`
2. Изменить `DATABASE_URL` в `.env`:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/atii_crm
   ```
3. Применить миграции: `alembic upgrade head`

## Git Commits

```
feat: инициализация проекта ATII CRM
feat: добавлена структура БД (SQLite + Alembic)
feat: реализована JWT-авторизация (access + refresh tokens)
feat: добавлен модуль Users с RBAC (admin/lead/manager)
feat: реализован модуль Companies с защитой от дублей
feat: добавлен append-only лог Activities
feat: реализованы модули Meetings и Closures
feat: настроены CORS и Swagger UI
docs: добавлен README с инструкциями
```

## Лицензия

Proprietary - ATII Company
