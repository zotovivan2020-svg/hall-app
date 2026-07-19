import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from . import models, schemas
from .cache import cache
from .config import settings
from .database import Base, SessionLocal, engine, get_db
from .logging_config import setup_logging
from .security import (
    authenticate_user,
    create_access_token,
    get_current_user,
    hash_password,
)


setup_logging()
logger = logging.getLogger("exhibition_api")
cache.default_ttl = settings.cache_ttl_seconds


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        admin = db.scalar(
            select(models.User).where(
                models.User.username == settings.admin_username
            )
        )
        if admin is None:
            db.add(
                models.User(
                    username=settings.admin_username,
                    password_hash=hash_password(settings.admin_password),
                )
            )
            db.commit()
            logger.info("Created initial administrator")
    yield


app = FastAPI(
    title="Exhibition Hall API",
    description=(
        "REST API выставочного зала: авторы, экспонаты, посетители и визиты. "
        "Изменяющие операции защищены JWT-токеном."
    ),
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - started) * 1000
    logger.info(
        "%s %s -> %s (%.1f ms)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.get("/api/health", tags=["system"], summary="Проверить состояние API")
def health():
    """Возвращает признак доступности приложения."""
    return {"status": "ok"}


@app.post(
    "/api/auth/token",
    response_model=schemas.Token,
    tags=["auth"],
    summary="Получить JWT-токен",
)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Проверяет логин и пароль и возвращает JWT Bearer-токен."""
    user = authenticate_user(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )
    return schemas.Token(access_token=create_access_token(user.username))


def require_author(db: Session, author_id: int) -> models.Author:
    author = db.get(models.Author, author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Автор не найден")
    return author


def require_exhibit(db: Session, exhibit_id: int) -> models.Exhibit:
    exhibit = db.scalar(
        select(models.Exhibit)
        .options(selectinload(models.Exhibit.author))
        .where(models.Exhibit.id == exhibit_id)
    )
    if exhibit is None:
        raise HTTPException(status_code=404, detail="Экспонат не найден")
    return exhibit


def require_visitor(db: Session, visitor_id: int) -> models.Visitor:
    visitor = db.get(models.Visitor, visitor_id)
    if visitor is None:
        raise HTTPException(status_code=404, detail="Посетитель не найден")
    return visitor


def require_visit(db: Session, visit_id: int) -> models.Visit:
    visit = db.scalar(
        select(models.Visit)
        .options(selectinload(models.Visit.visitor))
        .where(models.Visit.id == visit_id)
    )
    if visit is None:
        raise HTTPException(status_code=404, detail="Визит не найден")
    return visit


@app.get(
    "/api/authors",
    response_model=list[schemas.AuthorRead],
    tags=["authors"],
    summary="Получить список авторов",
)
def list_authors(
    search: str = Query(default="", max_length=200),
    db: Session = Depends(get_db),
):
    """Возвращает авторов, при необходимости фильтруя их по имени или стране."""
    query = select(models.Author).order_by(models.Author.id)
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                models.Author.full_name.ilike(term),
                models.Author.country.ilike(term),
            )
        )
    return list(db.scalars(query))


@app.get(
    "/api/authors/{author_id}",
    response_model=schemas.AuthorRead,
    tags=["authors"],
    summary="Получить автора",
)
def get_author(author_id: int, db: Session = Depends(get_db)):
    """Возвращает автора по идентификатору."""
    return require_author(db, author_id)


@app.post(
    "/api/authors",
    response_model=schemas.AuthorRead,
    status_code=201,
    tags=["authors"],
    summary="Создать автора",
)
def create_author(
    payload: schemas.AuthorCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Создаёт автора экспонатов."""
    author = models.Author(**payload.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    cache.clear()
    return author


@app.put(
    "/api/authors/{author_id}",
    response_model=schemas.AuthorRead,
    tags=["authors"],
    summary="Изменить автора",
)
def update_author(
    author_id: int,
    payload: schemas.AuthorUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Полностью обновляет данные автора."""
    author = require_author(db, author_id)
    for key, value in payload.model_dump().items():
        setattr(author, key, value)
    db.commit()
    db.refresh(author)
    cache.clear()
    return author


@app.delete(
    "/api/authors/{author_id}",
    status_code=204,
    tags=["authors"],
    summary="Удалить автора",
)
def delete_author(
    author_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Удаляет автора и связанные с ним экспонаты."""
    db.delete(require_author(db, author_id))
    db.commit()
    cache.clear()


@app.get(
    "/api/exhibits",
    response_model=list[schemas.ExhibitRead],
    tags=["exhibits"],
    summary="Получить список экспонатов",
)
def list_exhibits(
    search: str = Query(default="", max_length=200),
    db: Session = Depends(get_db),
):
    """Возвращает экспонаты с авторами и поддерживает текстовый поиск."""
    query = (
        select(models.Exhibit)
        .options(selectinload(models.Exhibit.author))
        .join(models.Author)
        .order_by(models.Exhibit.id)
    )
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                models.Exhibit.title.ilike(term),
                models.Exhibit.category.ilike(term),
                models.Exhibit.hall.ilike(term),
                models.Author.full_name.ilike(term),
            )
        )
    return list(db.scalars(query))


@app.get(
    "/api/exhibits/{exhibit_id}",
    response_model=schemas.ExhibitRead,
    tags=["exhibits"],
    summary="Получить экспонат",
)
def get_exhibit(exhibit_id: int, db: Session = Depends(get_db)):
    """Возвращает экспонат по идентификатору."""
    return require_exhibit(db, exhibit_id)


@app.post(
    "/api/exhibits",
    response_model=schemas.ExhibitRead,
    status_code=201,
    tags=["exhibits"],
    summary="Создать экспонат",
)
def create_exhibit(
    payload: schemas.ExhibitCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Создаёт экспонат и проверяет существование выбранного автора."""
    require_author(db, payload.author_id)
    exhibit = models.Exhibit(**payload.model_dump())
    db.add(exhibit)
    db.commit()
    cache.clear()
    return require_exhibit(db, exhibit.id)


@app.put(
    "/api/exhibits/{exhibit_id}",
    response_model=schemas.ExhibitRead,
    tags=["exhibits"],
    summary="Изменить экспонат",
)
def update_exhibit(
    exhibit_id: int,
    payload: schemas.ExhibitUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Полностью обновляет сведения об экспонате."""
    exhibit = require_exhibit(db, exhibit_id)
    require_author(db, payload.author_id)
    for key, value in payload.model_dump().items():
        setattr(exhibit, key, value)
    db.commit()
    cache.clear()
    return require_exhibit(db, exhibit_id)


@app.delete(
    "/api/exhibits/{exhibit_id}",
    status_code=204,
    tags=["exhibits"],
    summary="Удалить экспонат",
)
def delete_exhibit(
    exhibit_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Удаляет экспонат."""
    db.delete(require_exhibit(db, exhibit_id))
    db.commit()
    cache.clear()


@app.get(
    "/api/visitors",
    response_model=list[schemas.VisitorRead],
    tags=["visitors"],
    summary="Получить список посетителей",
)
def list_visitors(
    search: str = Query(default="", max_length=200),
    db: Session = Depends(get_db),
):
    """Возвращает посетителей с поиском по имени и телефону."""
    query = select(models.Visitor).order_by(models.Visitor.id)
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                models.Visitor.full_name.ilike(term),
                models.Visitor.phone.ilike(term),
            )
        )
    return list(db.scalars(query))


@app.get(
    "/api/visitors/{visitor_id}",
    response_model=schemas.VisitorRead,
    tags=["visitors"],
    summary="Получить посетителя",
)
def get_visitor(visitor_id: int, db: Session = Depends(get_db)):
    """Возвращает посетителя по идентификатору."""
    return require_visitor(db, visitor_id)


@app.post(
    "/api/visitors",
    response_model=schemas.VisitorRead,
    status_code=201,
    tags=["visitors"],
    summary="Создать посетителя",
)
def create_visitor(
    payload: schemas.VisitorCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Создаёт посетителя."""
    visitor = models.Visitor(**payload.model_dump())
    db.add(visitor)
    db.commit()
    db.refresh(visitor)
    cache.clear()
    return visitor


@app.put(
    "/api/visitors/{visitor_id}",
    response_model=schemas.VisitorRead,
    tags=["visitors"],
    summary="Изменить посетителя",
)
def update_visitor(
    visitor_id: int,
    payload: schemas.VisitorUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Полностью обновляет сведения о посетителе."""
    visitor = require_visitor(db, visitor_id)
    for key, value in payload.model_dump().items():
        setattr(visitor, key, value)
    db.commit()
    db.refresh(visitor)
    cache.clear()
    return visitor


@app.delete(
    "/api/visitors/{visitor_id}",
    status_code=204,
    tags=["visitors"],
    summary="Удалить посетителя",
)
def delete_visitor(
    visitor_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Удаляет посетителя и его визиты."""
    db.delete(require_visitor(db, visitor_id))
    db.commit()
    cache.clear()


@app.get(
    "/api/visits",
    response_model=list[schemas.VisitRead],
    tags=["visits"],
    summary="Получить список визитов",
)
def list_visits(
    search: str = Query(default="", max_length=200),
    db: Session = Depends(get_db),
):
    """Возвращает визиты с посетителями и поиском по имени или залу."""
    query = (
        select(models.Visit)
        .options(selectinload(models.Visit.visitor))
        .join(models.Visitor)
        .order_by(models.Visit.id)
    )
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                models.Visit.hall.ilike(term),
                models.Visitor.full_name.ilike(term),
            )
        )
    return list(db.scalars(query))


@app.get(
    "/api/visits/{visit_id}",
    response_model=schemas.VisitRead,
    tags=["visits"],
    summary="Получить визит",
)
def get_visit(visit_id: int, db: Session = Depends(get_db)):
    """Возвращает визит по идентификатору."""
    return require_visit(db, visit_id)


@app.post(
    "/api/visits",
    response_model=schemas.VisitRead,
    status_code=201,
    tags=["visits"],
    summary="Создать визит",
)
def create_visit(
    payload: schemas.VisitCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Создаёт визит и проверяет существование посетителя."""
    require_visitor(db, payload.visitor_id)
    visit = models.Visit(**payload.model_dump())
    db.add(visit)
    db.commit()
    cache.clear()
    return require_visit(db, visit.id)


@app.put(
    "/api/visits/{visit_id}",
    response_model=schemas.VisitRead,
    tags=["visits"],
    summary="Изменить визит",
)
def update_visit(
    visit_id: int,
    payload: schemas.VisitUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Полностью обновляет сведения о визите."""
    visit = require_visit(db, visit_id)
    require_visitor(db, payload.visitor_id)
    for key, value in payload.model_dump().items():
        setattr(visit, key, value)
    db.commit()
    cache.clear()
    return require_visit(db, visit_id)


@app.delete(
    "/api/visits/{visit_id}",
    status_code=204,
    tags=["visits"],
    summary="Удалить визит",
)
def delete_visit(
    visit_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    """Удаляет визит."""
    db.delete(require_visit(db, visit_id))
    db.commit()
    cache.clear()


@app.get(
    "/api/reports/visits-by-hall",
    response_model=list[schemas.HallReport],
    tags=["reports"],
    summary="Количество визитов по залам",
)
def visits_by_hall(db: Session = Depends(get_db)):
    """Возвращает кэшируемый отчёт о количестве визитов по залам."""
    cache_key = "report:visits-by-hall"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    rows = db.execute(
        select(models.Visit.hall, func.count(models.Visit.id).label("visits_count"))
        .group_by(models.Visit.hall)
        .order_by(func.count(models.Visit.id).desc())
    ).mappings()
    result = [dict(row) for row in rows]
    cache.set(cache_key, result)
    return result


@app.get(
    "/api/reports/exhibits-by-category",
    response_model=list[schemas.CategoryReport],
    tags=["reports"],
    summary="Количество экспонатов по категориям",
)
def exhibits_by_category(db: Session = Depends(get_db)):
    """Возвращает кэшируемый отчёт о количестве экспонатов по категориям."""
    cache_key = "report:exhibits-by-category"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    rows = db.execute(
        select(
            models.Exhibit.category,
            func.count(models.Exhibit.id).label("exhibits_count"),
        )
        .group_by(models.Exhibit.category)
        .order_by(func.count(models.Exhibit.id).desc())
    ).mappings()
    result = [dict(row) for row in rows]
    cache.set(cache_key, result)
    return result
