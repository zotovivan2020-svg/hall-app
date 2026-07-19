from datetime import date, time

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AuthorBase(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    country: str | None = Field(default=None, max_length=100)
    birth_year: int | None = Field(default=None, ge=1, le=2100)


class AuthorCreate(AuthorBase):
    pass


class AuthorUpdate(AuthorBase):
    pass


class AuthorRead(ORMModel, AuthorBase):
    id: int


class ExhibitBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    creation_year: int | None = Field(default=None, ge=1, le=2100)
    category: str = Field(min_length=1, max_length=100)
    hall: str = Field(min_length=1, max_length=100)
    author_id: int


class ExhibitCreate(ExhibitBase):
    pass


class ExhibitUpdate(ExhibitBase):
    pass


class ExhibitRead(ORMModel, ExhibitBase):
    id: int
    author: AuthorRead


class VisitorBase(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=30)
    is_discount: bool = False


class VisitorCreate(VisitorBase):
    pass


class VisitorUpdate(VisitorBase):
    pass


class VisitorRead(ORMModel, VisitorBase):
    id: int


class VisitBase(BaseModel):
    visit_date: date
    entry_time: time
    exit_time: time | None = None
    hall: str = Field(min_length=1, max_length=100)
    visitor_id: int


class VisitCreate(VisitBase):
    pass


class VisitUpdate(VisitBase):
    pass


class VisitRead(ORMModel, VisitBase):
    id: int
    visitor: VisitorRead


class HallReport(BaseModel):
    hall: str
    visits_count: int


class CategoryReport(BaseModel):
    category: str
    exhibits_count: int
