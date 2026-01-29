from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import config
from src.models import Base

# Create Engine with optimized connection pooling
engine = create_engine(
    config.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,              # Maintain 10 connections
    max_overflow=20,           # Allow up to 20 additional connections
    pool_recycle=3600,         # Recycle connections after 1 hour
    pool_timeout=30,           # Wait max 30 seconds for connection
    connect_args={
        "connect_timeout": 5   # MySQL connection timeout
    },
    echo=False                 # Disable SQL logging for better performance
)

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
    """Get a new database session"""
    return SessionLocal()

def get_db():
    """Database dependency for FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()