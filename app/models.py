from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base


class MateStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    profile_image_url = Column(String, nullable=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    books = relationship("Book", back_populates="owner", cascade="all, delete-orphan")
    sent_snippets = relationship("Snippet", foreign_keys="Snippet.sender_id", back_populates="sender")
    received_snippets = relationship("Snippet", foreign_keys="Snippet.receiver_id", back_populates="receiver")
    mates_as_user = relationship("Mate", foreign_keys="Mate.user_id", back_populates="user")
    mates_as_mate = relationship("Mate", foreign_keys="Mate.mate_id", back_populates="mate")


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    cover_image_url = Column(String, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    progress = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    owner = relationship("User", back_populates="books")
    snippets = relationship("Snippet", back_populates="book", cascade="all, delete-orphan")


class Mate(Base):
    __tablename__ = "mates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mate_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(MateStatus), default=MateStatus.pending, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="mates_as_user")
    mate = relationship("User", foreign_keys=[mate_id], back_populates="mates_as_mate")


class Snippet(Base):
    __tablename__ = "snippets"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    text = Column(String, nullable=False)
    note = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_snippets")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_snippets")
    book = relationship("Book", back_populates="snippets")

