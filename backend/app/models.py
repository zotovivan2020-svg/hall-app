from datetime import date, time

from sqlalchemy import Boolean, Date, ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200), index=True)
    country: Mapped[str | None] = mapped_column(String(100))
    birth_year: Mapped[int | None]

    exhibits: Mapped[list["Exhibit"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )


class Exhibit(Base):
    __tablename__ = "exhibits"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), index=True)
    creation_year: Mapped[int | None]
    category: Mapped[str] = mapped_column(String(100))
    hall: Mapped[str] = mapped_column(String(100), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))

    author: Mapped[Author] = relationship(back_populates="exhibits")


class Visitor(Base):
    __tablename__ = "visitors"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200), index=True)
    phone: Mapped[str | None] = mapped_column(String(30))
    is_discount: Mapped[bool] = mapped_column(Boolean, default=False)

    visits: Mapped[list["Visit"]] = relationship(
        back_populates="visitor",
        cascade="all, delete-orphan",
    )


class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(primary_key=True)
    visit_date: Mapped[date] = mapped_column(Date, index=True)
    entry_time: Mapped[time] = mapped_column(Time)
    exit_time: Mapped[time | None] = mapped_column(Time)
    hall: Mapped[str] = mapped_column(String(100), index=True)
    visitor_id: Mapped[int] = mapped_column(ForeignKey("visitors.id"))

    visitor: Mapped[Visitor] = relationship(back_populates="visits")
