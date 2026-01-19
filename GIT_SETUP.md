# 🔧 Настройка Git и первый коммит

## ✅ `.gitignore` уже настроен!

Следующие файлы **НЕ будут** загружены в репозиторий:

### Backend
- `venv/` - виртуальное окружение (установи на сервере)
- `__pycache__/`, `*.pyc` - скомпилированный Python
- `atii_crm.db` - база данных SQLite (создай на сервере)
- `.env` - секретные переменные (создай на сервере)

### Frontend
- `node_modules/` - **130+ MB зависимостей** (установи на сервере через `npm install`)
- `dist/` - собранные файлы (собери на сервере через `npm run build`)
- `.env.local` - локальные переменные

### Прочее
- `.vscode/`, `.idea/` - настройки редакторов
- `*.log` - логи
- `.DS_Store`, `Thumbs.db` - системные файлы OS

---

## 🚀 Первый коммит

### 1. Инициализация репозитория

```bash
git init
git add .
git commit -m "feat: initial commit - ATII CRM with dark theme"
```

### 2. Подключение к GitHub

```bash
# Создай репозиторий на GitHub, затем:
git remote add origin https://github.com/your-username/atii-crm.git
git branch -M main
git push -u origin main
```

### 3. Или подключение к GitLab/Bitbucket

```bash
git remote add origin https://gitlab.com/your-username/atii-crm.git
# или
git remote add origin https://bitbucket.org/your-username/atii-crm.git

git branch -M main
git push -u origin main
```

---

## 📦 Что будет в репозитории

### Backend (~100 KB)
```
src/
  ├── main.py
  ├── config.py
  ├── database/
  ├── common/
  └── modules/
alembic/
  └── versions/
requirements.txt
.env.example
README.md
```

### Frontend (~500 KB без node_modules)
```
Admin Panel for CRM/
  ├── src/
  ├── index.html
  ├── package.json
  └── vite.config.ts
```

### Документация
```
README.md
DEPLOY.md
CHECKLIST.md
GIT_COMMITS.md (будет создан)
```

**Итого:** ~5-10 MB вместо 150+ MB! 🎉

---

## 🔄 Workflow

### Разработка

```bash
# 1. Внеси изменения
git status

# 2. Добавь файлы
git add .

# 3. Закоммить
git commit -m "feat: add new feature"

# 4. Запуш
git push
```

### На сервере после git pull

```bash
# Backend
pip install -r requirements.txt
alembic upgrade head

# Frontend
cd "Admin Panel for CRM"
npm install
npm run build
```

---

## 📝 Git Commits Convention

Используй Conventional Commits:

- `feat:` - новая функция
- `fix:` - исправление бага
- `docs:` - изменения в документации
- `style:` - форматирование, стили
- `refactor:` - рефакторинг кода
- `test:` - добавление тестов
- `chore:` - обновление зависимостей, конфигурации

### Примеры:

```bash
git commit -m "feat: add company deletion for admins"
git commit -m "fix: resolve modal overflow issue"
git commit -m "style: apply dark theme with neon effects"
git commit -m "docs: update deployment instructions"
```

---

## ⚠️ Важные команды

### Проверка что игнорируется

```bash
git status --ignored
git check-ignore -v node_modules
```

### Если случайно добавил node_modules

```bash
# Удалить из индекса (но не с диска)
git rm -r --cached "Admin Panel for CRM/node_modules"
git commit -m "chore: remove node_modules from git"
```

### Очистка истории (если уже запушил node_modules)

```bash
# ⚠️ ВНИМАНИЕ: перепишет историю!
git filter-branch --force --index-filter \
  "git rm -r --cached --ignore-unmatch 'Admin Panel for CRM/node_modules'" \
  --prune-empty --tag-name-filter cat -- --all

git push origin --force --all
```

---

## 🎯 Готово!

Теперь твой репозиторий будет легким и быстрым! 🚀

**node_modules (130 MB)** будет установлен на сервере через `npm install` за ~1-2 минуты вместо часов загрузки в git!
