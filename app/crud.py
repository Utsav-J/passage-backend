from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import List, Optional
import models
import schemas
from utils.auth_utils import hash_password, verify_password


# User CRUD
def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user."""
    hashed_password = hash_password(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        profile_image_url=user.profile_image_url,
        password_hash=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get user by email."""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    """Get user by username."""
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    """Get user by ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()


def search_users(db: Session, query: str, limit: int = 20) -> List[models.User]:
    """Search users by username or email."""
    return db.query(models.User).filter(
        or_(
            models.User.username.ilike(f"%{query}%"),
            models.User.email.ilike(f"%{query}%")
        )
    ).limit(limit).all()


def authenticate_user(db: Session, login: str, password: str) -> Optional[models.User]:
    """Authenticate a user by email or username."""
    # Try email first, then username for convenience.
    user = get_user_by_email(db, login)
    if not user:
        user = get_user_by_username(db, login)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


# Book CRUD
def create_book(db: Session, book: schemas.BookCreate, user_id: int) -> models.Book:
    """Create a new book."""
    db_book = models.Book(
        **book.dict(),
        owner_id=user_id
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def get_user_books(db: Session, user_id: int) -> List[models.Book]:
    """Get all books for a user."""
    return db.query(models.Book).filter(models.Book.owner_id == user_id).all()


def get_book_by_id(db: Session, book_id: int) -> Optional[models.Book]:
    """Get book by ID."""
    return db.query(models.Book).filter(models.Book.id == book_id).first()


def delete_book(db: Session, book_id: int, user_id: int) -> bool:
    """Delete a book (only if user owns it)."""
    book = get_book_by_id(db, book_id)
    if not book or book.owner_id != user_id:
        return False
    db.delete(book)
    db.commit()
    return True


# Mate CRUD
def create_mate_request(db: Session, user_id: int, mate_id: int) -> Optional[models.Mate]:
    """Create a mate request."""
    # Check if relationship already exists
    existing = db.query(models.Mate).filter(
        (models.Mate.user_id == user_id) & (models.Mate.mate_id == mate_id)
    ).first()
    if existing:
        return None
    
    # Create bidirectional relationship (two entries)
    mate1 = models.Mate(user_id=user_id, mate_id=mate_id, status=models.MateStatus.pending)
    mate2 = models.Mate(user_id=mate_id, mate_id=user_id, status=models.MateStatus.pending)
    db.add(mate1)
    db.add(mate2)
    db.commit()
    db.refresh(mate1)
    return mate1


def get_user_mates(db: Session, user_id: int) -> List[models.Mate]:
    """Get all accepted mates for a user."""
    return db.query(models.Mate).options(
        joinedload(models.Mate.mate)
    ).filter(
        (models.Mate.user_id == user_id) & (models.Mate.status == models.MateStatus.accepted)
    ).all()


def get_pending_requests(db: Session, user_id: int) -> List[models.Mate]:
    """Get pending mate requests for a user."""
    return db.query(models.Mate).options(
        joinedload(models.Mate.user)
    ).filter(
        (models.Mate.mate_id == user_id) & (models.Mate.status == models.MateStatus.pending)
    ).all()


def accept_mate_request(db: Session, user_id: int, mate_id: int) -> bool:
    """Accept a mate request (bidirectional)."""
    # Update both directions
    mate1 = db.query(models.Mate).filter(
        (models.Mate.user_id == mate_id) & (models.Mate.mate_id == user_id)
    ).first()
    mate2 = db.query(models.Mate).filter(
        (models.Mate.user_id == user_id) & (models.Mate.mate_id == mate_id)
    ).first()
    
    if not mate1 or not mate2:
        return False
    
    mate1.status = models.MateStatus.accepted
    mate2.status = models.MateStatus.accepted
    db.commit()
    return True


def reject_mate_request(db: Session, user_id: int, mate_id: int) -> bool:
    """Reject a pending mate request (bidirectional deletion)."""
    mate1 = db.query(models.Mate).filter(
        (models.Mate.user_id == mate_id) & (models.Mate.mate_id == user_id)
    ).first()
    mate2 = db.query(models.Mate).filter(
        (models.Mate.user_id == user_id) & (models.Mate.mate_id == mate_id)
    ).first()
    
    if not mate1 or not mate2:
        return False
    
    # Check that at least one is pending
    if mate1.status != models.MateStatus.pending and mate2.status != models.MateStatus.pending:
        return False
    
    db.delete(mate1)
    db.delete(mate2)
    db.commit()
    return True


def remove_mate(db: Session, user_id: int, mate_id: int) -> bool:
    """Remove a mate relationship (bidirectional)."""
    mate1 = db.query(models.Mate).filter(
        (models.Mate.user_id == user_id) & (models.Mate.mate_id == mate_id)
    ).first()
    mate2 = db.query(models.Mate).filter(
        (models.Mate.user_id == mate_id) & (models.Mate.mate_id == user_id)
    ).first()
    
    if not mate1 or not mate2:
        return False
    
    db.delete(mate1)
    db.delete(mate2)
    db.commit()
    return True


# Snippet CRUD
def create_snippet(db: Session, snippet: schemas.SnippetSend, sender_id: int) -> models.Snippet:
    """Create a new snippet."""
    db_snippet = models.Snippet(
        sender_id=sender_id,
        receiver_id=snippet.mate_id,
        book_id=snippet.book_id,
        text=snippet.text,
        note=snippet.note
    )
    db.add(db_snippet)
    db.commit()
    db.refresh(db_snippet)
    # Reload with relationships
    return db.query(models.Snippet).options(
        joinedload(models.Snippet.sender),
        joinedload(models.Snippet.receiver),
        joinedload(models.Snippet.book)
    ).filter(models.Snippet.id == db_snippet.id).first()


def get_received_snippets(db: Session, user_id: int) -> List[models.Snippet]:
    """Get all snippets received by a user."""
    return db.query(models.Snippet).options(
        joinedload(models.Snippet.sender),
        joinedload(models.Snippet.receiver),
        joinedload(models.Snippet.book)
    ).filter(
        models.Snippet.receiver_id == user_id
    ).order_by(models.Snippet.created_at.desc()).all()


def get_sent_snippets(db: Session, user_id: int) -> List[models.Snippet]:
    """Get all snippets sent by a user."""
    return db.query(models.Snippet).options(
        joinedload(models.Snippet.sender),
        joinedload(models.Snippet.receiver),
        joinedload(models.Snippet.book)
    ).filter(
        models.Snippet.sender_id == user_id
    ).order_by(models.Snippet.created_at.desc()).all()


def get_snippet_by_id(db: Session, snippet_id: int) -> Optional[models.Snippet]:
    """Get snippet by ID."""
    return db.query(models.Snippet).filter(models.Snippet.id == snippet_id).first()


def delete_snippet(db: Session, snippet_id: int, user_id: int) -> bool:
    """Delete a snippet (only if user is sender or receiver)."""
    snippet = get_snippet_by_id(db, snippet_id)
    if not snippet or (snippet.sender_id != user_id and snippet.receiver_id != user_id):
        return False
    db.delete(snippet)
    db.commit()
    return True

