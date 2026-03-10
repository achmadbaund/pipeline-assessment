import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:password@postgres:5432/customer_db"
    )
    flask_api_url: str = os.getenv(
        "FLASK_API_URL",
        "http://mock-server:5000"
    )

    class Config:
        env_file = ".env"


settings = Settings()

# Create SQLAlchemy engine
engine = create_engine(settings.database_url, echo=True)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
