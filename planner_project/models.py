from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Date,
    Text,
    DateTime
)

from datetime import datetime
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    username = Column(String, unique=True, nullable=False)

    password = Column(String, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    categories = relationship(
        "Category",
        back_populates="user",
        cascade="all, delete"
    )

    notes = relationship(
        "Note",
        back_populates="user",
        cascade="all, delete"
    )

    expenses = relationship(
        "Expense",
        back_populates="user",
        cascade="all, delete"
    )

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)

    name = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)

    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="categories")

    notes = relationship(
        "Note",
        back_populates="category",
        cascade="all, delete"
    )

class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True)

    title = Column(String)

    content = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id")
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    category = relationship(
        "Category",
        back_populates="notes"
    )

    user = relationship(
        "User",
        back_populates="notes"
    )

    images = relationship(
        "NoteImage",
        back_populates="note",
        cascade="all, delete"
    )

class NoteImage(Base):
    __tablename__ = "note_images"

    id = Column(Integer, primary_key=True)

    image_path = Column(String)

    note_id = Column(
        Integer,
        ForeignKey("notes.id")
    )

    note = relationship(
        "Note",
        back_populates="images"
    )

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True)

    reason = Column(String)

    amount = Column(Float)

    payment = Column(String)

    date = Column(Date)

    created_at = Column(DateTime, default=datetime.utcnow)

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    user = relationship(
        "User",
        back_populates="expenses"
    )