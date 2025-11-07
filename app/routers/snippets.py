from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import crud
import schemas
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/snippets", tags=["Snippets"])


@router.post("/send", response_model=schemas.SnippetResponse, status_code=status.HTTP_201_CREATED)
def send_snippet(
    snippet: schemas.SnippetSend,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a snippet to a mate."""
    # Verify mate relationship exists and is accepted
    mates = crud.get_user_mates(db, user_id=current_user.id)
    mate_ids = [mate.mate_id for mate in mates]
    if snippet.mate_id not in mate_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not your accepted mate"
        )
    
    # Verify book exists and belongs to sender
    book = crud.get_book_by_id(db, book_id=snippet.book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    if book.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only share snippets from your own books"
        )
    
    db_snippet = crud.create_snippet(db=db, snippet=snippet, sender_id=current_user.id)
    return db_snippet


@router.get("/received", response_model=List[schemas.SnippetResponse])
def get_received_snippets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all snippets received by the current user."""
    snippets = crud.get_received_snippets(db, user_id=current_user.id)
    return snippets


@router.get("/sent", response_model=List[schemas.SnippetResponse])
def get_sent_snippets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all snippets sent by the current user."""
    snippets = crud.get_sent_snippets(db, user_id=current_user.id)
    return snippets


@router.delete("/{snippet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_snippet(
    snippet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a snippet."""
    success = crud.delete_snippet(db, snippet_id=snippet_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snippet not found or you don't have permission to delete it"
        )
    return None

