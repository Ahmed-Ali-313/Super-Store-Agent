from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import config
from src.models import Base

# Create Engine
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)

# Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_database():
    """Creates tables if they don't exist"""
    try:
        Base.metadata.create_all(bind=engine)
        return True
    except Exception as e:
        print(f"Database initialization error: {e}")
        return False

def get_session():
    """Returns a new session instance"""
    return SessionLocal()