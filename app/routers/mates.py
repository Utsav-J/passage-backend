from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import crud
import schemas
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/mates", tags=["Mates"])


@router.get("", response_model=List[schemas.MateResponse])
def get_mates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all accepted mates for the current user."""
    mates = crud.get_user_mates(db, user_id=current_user.id)
    return mates


@router.get("/requests", response_model=List[schemas.MateRequestResponse])
def get_mate_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all pending mate requests received by the current user."""
    requests = crud.get_pending_requests(db, user_id=current_user.id)
    return requests


@router.post("/add/{username}", status_code=status.HTTP_201_CREATED)
def add_mate(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a mate request to another user."""
    if username == current_user.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add yourself as a mate"
        )
    
    mate_user = crud.get_user_by_username(db, username=username)
    if not mate_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    mate_request = crud.create_mate_request(db, user_id=current_user.id, mate_id=mate_user.id)
    if not mate_request:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mate request already exists"
        )
    
    return {"message": "Mate request sent successfully"}


@router.post("/accept/{username}", status_code=status.HTTP_200_OK)
def accept_mate(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Accept a mate request."""
    mate_user = crud.get_user_by_username(db, username=username)
    if not mate_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    success = crud.accept_mate_request(db, user_id=current_user.id, mate_id=mate_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No pending mate request found"
        )
    
    return {"message": "Mate request accepted successfully"}


@router.post("/reject/{username}", status_code=status.HTTP_200_OK)
def reject_mate(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Reject a pending mate request."""
    mate_user = crud.get_user_by_username(db, username=username)
    if not mate_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    success = crud.reject_mate_request(db, user_id=current_user.id, mate_id=mate_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No pending mate request found"
        )
    
    return {"message": "Mate request rejected successfully"}


@router.delete("/remove/{username}", status_code=status.HTTP_204_NO_CONTENT)
def remove_mate(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove a mate."""
    mate_user = crud.get_user_by_username(db, username=username)
    if not mate_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    success = crud.remove_mate(db, user_id=current_user.id, mate_id=mate_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mate relationship not found"
        )
    
    return None

