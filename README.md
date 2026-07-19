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

Проект ожидает PostgreSQL на `localhost:5432`. Параметры подключения задаются
в локальном файле `backend/.env`.

Все команды ниже выполняются из корневой папки скачанного проекта. Её имя и
расположение не имеют значения: это может быть `hall-app` после `git clone`,
`hall-app-main` после распаковки ZIP или любое другое имя.

## 2. Запуск backend

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Файл `.env.example` хранится в Git и содержит структуру необходимых настроек.
Команда `copy` создаёт из него локальный `.env`. После копирования укажите в
`.env` пароль своего PostgreSQL и замените секрет JWT. Сам `.env` намеренно
исключён из Git, чтобы пароли и секреты не попадали в публичный репозиторий.

После первого запуска таблицы и пользователь администратора создаются
автоматически.

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- логин: `admin`
- пароль: `admin`

Пароль администратора и секрет JWT необходимо изменить в `.env` перед
использованием приложения вне учебной локальной среды.

## 3. Запуск frontend

Потребуется Node.js 20 или новее.

```bat
cd frontend
npm install
npm run dev
```

Интерфейс: http://127.0.0.1:5173

## 4. Тесты и покрытие

Тесты используют временную SQLite-базу и не изменяют PostgreSQL:

```bat
cd backend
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
