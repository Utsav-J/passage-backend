from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# User Schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    profile_image_url: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    profile_image_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Book Schemas
class BookCreate(BaseModel):
    title: str
    author: str
    cover_image_url: Optional[str] = None
    progress: float = 0.0


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    cover_image_url: Optional[str]
    owner_id: int
    progress: float
    created_at: datetime

    class Config:
        from_attributes = True


# Mate Schemas
class MateResponse(BaseModel):
    id: int
    user_id: int
    mate_id: int
    status: str
    created_at: datetime
    mate: UserResponse

    class Config:
        from_attributes = True


class MateRequestResponse(BaseModel):
    id: int
    user_id: int
    mate_id: int
    status: str
    created_at: datetime
    user: UserResponse

    class Config:
        from_attributes = True


# Snippet Schemas
class SnippetSend(BaseModel):
    mate_id: int
    book_id: int
    text: str
    note: Optional[str] = None


class SnippetResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    book_id: int
    text: str
    note: Optional[str]
    created_at: datetime
    sender: UserResponse
    receiver: UserResponse
    book: BookResponse

    class Config:
        from_attributes = True


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None

