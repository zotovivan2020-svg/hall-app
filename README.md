# Информационная система выставочного зала

Учебное веб-приложение по техническому заданию практики:

- backend: Python, FastAPI, SQLAlchemy;
- frontend: React и Vite;
- СУБД: PostgreSQL;
- аутентификация: JWT;
- кэш: собственный in-memory TTL-кэш;
- документация API: Swagger/OpenAPI;
- тесты: pytest с обязательным покрытием не ниже 80%.

## Функции

- CRUD для авторов, экспонатов, посетителей и визитов;
- поиск по основным сущностям;
- отчёты по посещаемости залов и категориям экспонатов;
- JWT-защита изменяющих операций;
- логирование HTTP-запросов;
- кэширование отчётов.

## 1. Подготовка PostgreSQL

Запустите службу PostgreSQL. В `psql` выполните:

```sql
CREATE DATABASE exhibition_practice;
```

По умолчанию проект ожидает PostgreSQL на `localhost:5432`, пользователя
`postgres` и пароль `1111`. Настройки можно изменить в `backend/.env`.

## 2. Запуск backend

```bat
cd /d D:\PRACTICE\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

После первого запуска таблицы и пользователь администратора создаются
автоматически.

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- логин: `admin`
- пароль: `admin`

Пароль и секрет JWT необходимо изменить в `.env` перед публикацией.

## 3. Запуск frontend

Потребуется Node.js 20 или новее.

```bat
cd /d D:\PRACTICE\frontend
npm install
npm run dev
```

Интерфейс: http://127.0.0.1:5173

## 4. Тесты и покрытие

Тесты используют временную SQLite-базу и не изменяют PostgreSQL:

```bat
cd /d D:\PRACTICE\backend
.venv\Scripts\activate
pytest
```

Параметры в `pytest.ini` автоматически формируют отчёт покрытия и завершают
проверку ошибкой, если покрытие ниже 80%.

## 5. Git

В репозиторий не включаются `.venv`, `node_modules`, `.env`, отчёты покрытия,
бинарные файлы и сборка frontend. Предлагаемая атомарная история:

```text
chore: initialize project structure and dependencies
feat: implement FastAPI models and JWT authentication
feat: add CRUD API, caching, logging and Swagger descriptions
test: cover authentication and CRUD API
feat: add React administration interface
docs: add setup guide, architecture and AI prompts
```

Перед отправкой на GitHub необходимо выполнить эти коммиты поэтапно либо
разделить текущие изменения в соответствии с приведёнными группами.

## Документация

- `docs/architecture.md` — устройство приложения;
- `docs/testing.md` — тестирование и покрытие;
- `prompts/prompts.md` — список промптов к AI-агенту.
