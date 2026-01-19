# 🚀 Инструкция по деплою ATII CRM

## ⚠️ ВАЖНО ПЕРЕД ДЕПЛОЕМ

**`.gitignore` уже настроен!** 
- ✅ `node_modules/` (130+ MB) - исключён из git
- ✅ `venv/` - виртуальное окружение Python
- ✅ `*.db` - база данных SQLite
- ✅ `.env` - переменные окружения
- ✅ `__pycache__/` - скомпилированный Python

**На сервере:**
1. Backend: установи зависимости через `pip install -r requirements.txt`
2. Frontend: установи зависимости через `npm install` и собери `npm run build`

## 📋 Что нужно для деплоя

### Backend (FastAPI + SQLite)
- Python 3.11+
- Виртуальное окружение
- SQLite (уже встроен в Python)

### Frontend (React + Vite)
- Node.js 18+
- npm или yarn

---

## 🔧 Подготовка к деплою

### 1. Backend - Настройка переменных окружения

Создай `.env` файл в корне проекта для **production**:

```env
# Application
APP_NAME=ATII CRM
APP_VERSION=1.0.0
DEBUG=False
API_PREFIX=/api/v1

# Database
DATABASE_URL=sqlite:///./atii_crm.db

# JWT - ОБЯЗАТЕЛЬНО СМЕНИ SECRET_KEY!
SECRET_KEY=ваш-супер-секретный-ключ-минимум-32-символа-случайная-строка
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS - укажи домены вашего фронтенда
CORS_ORIGINS=["https://your-domain.com","https://www.your-domain.com"]
CORS_ALLOW_CREDENTIALS=True
CORS_ALLOW_METHODS=["*"]
CORS_ALLOW_HEADERS=["*"]

# Admin - ОБЯЗАТЕЛЬНО СМЕНИ ПАРОЛЬ!
ADMIN_EMAIL=admin@your-domain.com
ADMIN_PASSWORD=очень-сложный-пароль-123
ADMIN_NAME=Admin
```

**⚠️ ВАЖНО:**
- `SECRET_KEY` - сгенерируй случайную строку минимум 32 символа
- `ADMIN_PASSWORD` - смени на сложный пароль
- `DEBUG=False` для продакшена
- `CORS_ORIGINS` - укажи реальные домены фронтенда

### 2. Frontend - Настройка API URL

Frontend автоматически определяет URL backend:
- Если `window.location.hostname === 'localhost'` → `http://localhost:8000/api/v1`
- Иначе → `http://<текущий-хост>:8000/api/v1`

Если нужно изменить, отредактируй `Admin Panel for CRM/src/lib/api.ts`:

```typescript
const API_URL = 'https://your-backend-domain.com/api/v1';
```

---

## 🐳 Вариант 1: Деплой на VPS (Ubuntu/Debian)

### Backend

```bash
# 1. Установи зависимости
sudo apt update
sudo apt install python3.11 python3.11-venv nginx -y

# 2. Клонируй проект
cd /var/www
git clone <your-repo> atii-crm
cd atii-crm

# 3. Создай виртуальное окружение
python3.11 -m venv venv
source venv/bin/activate

# 4. Установи зависимости
pip install -r requirements.txt

# 5. Создай .env файл (см. выше)
nano .env

# 6. Примени миграции
alembic upgrade head

# 7. Создай systemd сервис
sudo nano /etc/systemd/system/atii-crm.service
```

Содержимое `atii-crm.service`:

```ini
[Unit]
Description=ATII CRM Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/atii-crm
Environment="PATH=/var/www/atii-crm/venv/bin"
ExecStart=/var/www/atii-crm/venv/bin/uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# 8. Запусти сервис
sudo systemctl daemon-reload
sudo systemctl enable atii-crm
sudo systemctl start atii-crm
sudo systemctl status atii-crm
```

### Frontend

```bash
# 1. Перейди в папку фронтенда
cd "Admin Panel for CRM"

# 2. Установи зависимости
npm install

# 3. Собери продакшен версию
npm run build

# 4. Скопируй dist в nginx
sudo cp -r dist /var/www/atii-crm-frontend
```

### Nginx конфигурация

```bash
sudo nano /etc/nginx/sites-available/atii-crm
```

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    # Frontend
    location / {
        root /var/www/atii-crm-frontend;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Активируй конфиг
sudo ln -s /etc/nginx/sites-available/atii-crm /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### SSL (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

## 🪟 Вариант 2: Деплой на Windows Server

### Backend

```powershell
# 1. Создай виртуальное окружение
python -m venv venv
venv\Scripts\activate

# 2. Установи зависимости
pip install -r requirements.txt

# 3. Создай .env файл

# 4. Примени миграции
alembic upgrade head

# 5. Запусти через NSSM (Non-Sucking Service Manager)
# Скачай: https://nssm.cc/download
nssm install ATII-CRM "C:\path\to\venv\Scripts\uvicorn.exe" "src.main:app --host 0.0.0.0 --port 8000 --workers 4"
nssm set ATII-CRM AppDirectory "C:\path\to\project"
nssm start ATII-CRM
```

### Frontend

```powershell
cd "Admin Panel for CRM"
npm install
npm run build
# Скопируй dist в IIS или используй nginx для Windows
```

---

## ☁️ Вариант 3: Деплой на Heroku/Railway/Render

### Backend (Render/Railway)

1. Создай `Procfile`:
```
web: uvicorn src.main:app --host 0.0.0.0 --port $PORT
```

2. Добавь переменные окружения в панели управления

3. Деплой через Git

### Frontend (Vercel/Netlify)

1. Подключи репозиторий
2. Build command: `npm run build`
3. Publish directory: `dist`
4. Укажи переменную окружения `VITE_API_URL=https://your-backend.com/api/v1`

---

## 🔒 Безопасность

### Обязательно:
- ✅ Смени `SECRET_KEY` на случайную строку
- ✅ Смени `ADMIN_PASSWORD` на сложный пароль
- ✅ Установи `DEBUG=False` в продакшене
- ✅ Настрой CORS только на нужные домены
- ✅ Используй HTTPS (SSL сертификат)
- ✅ Настрой firewall (открой только 80, 443 порты)
- ✅ Регулярно делай бэкапы БД (`atii_crm.db`)

### Рекомендуется:
- 🔐 Используй PostgreSQL вместо SQLite для прода
- 🔐 Настрой rate limiting
- 🔐 Используй fail2ban
- 🔐 Регулярно обновляй зависимости

---

## 📊 Мониторинг

### Логи Backend

```bash
# Systemd
sudo journalctl -u atii-crm -f

# Файлы логов (если настроил)
tail -f /var/log/atii-crm.log
```

### Проверка работоспособности

```bash
# Backend API
curl http://localhost:8000/api/v1/docs

# Frontend
curl http://localhost:80
```

---

## 🔄 Обновление

### Backend

```bash
cd /var/www/atii-crm
git pull
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
sudo systemctl restart atii-crm
```

### Frontend

```bash
cd "Admin Panel for CRM"
git pull
npm install
npm run build
sudo cp -r dist/* /var/www/atii-crm-frontend/
```

---

## 🆘 Troubleshooting

### Backend не запускается
```bash
# Проверь логи
sudo journalctl -u atii-crm -n 50

# Проверь порт
sudo netstat -tulpn | grep 8000

# Проверь .env файл
cat .env
```

### Frontend не подключается к Backend
- Проверь CORS настройки в `.env`
- Проверь API_URL в `api.ts`
- Проверь что backend запущен: `curl http://localhost:8000/api/v1/docs`

### База данных не создаётся
```bash
# Удали старую БД и пересоздай
rm atii_crm.db
alembic upgrade head
```

---

## 📞 Поддержка

Если возникли проблемы:
1. Проверь логи backend и frontend
2. Убедись что все переменные окружения настроены
3. Проверь что порты открыты и не заняты
4. Проверь права доступа к файлам и папкам

**Готово! CRM развёрнута и работает! 🎉**
