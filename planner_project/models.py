from datetime import datetime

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
from sqlalchemy.orm import relationship

from database import Base


# -------------------------
# User
# -------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    username = Column(
        String,
        unique=True,
        nullable=False
    )

    password = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    # Relationships
    categories = relationship(
        "Category",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    notes = relationship(
        "Note",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    expenses = relationship(
        "Expense",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# -------------------------
# Category
# -------------------------

class Category(Base):
    __tablename__ = "categories"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Relationships
    user = relationship(
        "User",
        back_populates="categories"
    )

    notes = relationship(
        "Note",
        back_populates="category",
        cascade="all, delete-orphan"
    )


# -------------------------
# Note
# -------------------------

class Note(Base):
    __tablename__ = "notes"

    id = Column(
        Integer,
        primary_key=True
    )

    title = Column(
        String,
        nullable=False
    )

    content = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Relationships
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
        cascade="all, delete-orphan"
    )


# -------------------------
# Note Image
# -------------------------

class NoteImage(Base):
    __tablename__ = "note_images"

    id = Column(
        Integer,
        primary_key=True
    )

    image_path = Column(
        String,
        nullable=False
    )

    note_id = Column(
        Integer,
        ForeignKey("notes.id"),
        nullable=False
    )

    note = relationship(
        "Note",
        back_populates="images"
    )


# -------------------------
# Expense
# -------------------------

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(
        Integer,
        primary_key=True
    )

    reason = Column(
        String,
        nullable=False
    )

    amount = Column(
        Float,
        nullable=False
    )

    payment = Column(
        String
    )

    date = Column(
        Date
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Relationship
    user = relationship(
        "User",
        back_populates="expenses"
    )
