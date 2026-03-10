from sqlalchemy import Column, String, Float, DateTime, Numeric
from sqlalchemy.sql import func
from datetime import datetime
import uuid

from database import Base


class Customer(Base):
    """Customer model matching the required database schema"""
    __tablename__ = "customers"

    # Primary key as customer_id (per assessment requirements)
    customer_id = Column(String(50), primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(20))
    address = Column(String, nullable=False)
    date_of_birth = Column(String, nullable=False)
    account_balance = Column(Numeric(precision=15, scale=2), nullable=False)
    created_at = Column(DateTime, nullable=False)

    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "customer_id": self.customer_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "date_of_birth": self.date_of_birth,
            "account_balance": float(self.account_balance),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
