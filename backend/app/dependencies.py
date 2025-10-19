"""
FastAPI dependency injection functions
"""
from sqlalchemy.orm import Session
from app.database import SessionLocal


def get_db():
    """
    Dependency function to get database session
    Ensures proper session cleanup after request
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
