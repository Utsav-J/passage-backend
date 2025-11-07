from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import crud
import schemas
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/my", response_model=List[schemas.BookResponse])
def get_my_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all books for the current user."""
    books = crud.get_user_books(db, user_id=current_user.id)
    return books


@router.post("/add", response_model=schemas.BookResponse, status_code=status.HTTP_201_CREATED)
def add_book(
    book: schemas.BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a new book."""
    db_book = crud.create_book(db=db, book=book, user_id=current_user.id)
    return db_book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a book."""
    success = crud.delete_book(db, book_id=book_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found or you don't have permission to delete it"
        )
    return None

