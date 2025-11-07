from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import crud
import schemas
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/search", response_model=List[schemas.UserResponse])
def search_users(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Search users by username or email."""
    users = crud.search_users(db, query=query)
    return users

