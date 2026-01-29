from sqlalchemy import Column, Integer, String, Float, Text, DateTime, func, Index, JSON
from sqlalchemy.orm import declarative_base
import json

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    brand = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)  # Grocery, Skincare, Electronics
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)
    
    # Location fields
    location_aisle = Column(String(10), nullable=False)
    location_shelf = Column(String(10), nullable=False)
    location_section = Column(String(10), nullable=False)
    
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Indexes for performance
    __table_args__ = (
        Index('idx_category', 'category'),
        Index('idx_brand', 'brand'),
        Index('idx_name', 'name'),
    )

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "name": self.name,
            "brand": self.brand,
            "category": self.category,
            "price": self.price,
            "stock_quantity": 0 if self.stock_quantity is None else int(self.stock_quantity),
            "location": f"Aisle {self.location_aisle}, Shelf {self.location_shelf}, Section {self.location_section}",
            "description": self.description
        }


class User(Base):
    """User model for storing customer and admin credentials"""
    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=True, index=True)  # Optional for customers
    password_hash = Column(String(255), nullable=False)  # Supports bcrypt (60 chars) and legacy SHA-256
    role = Column(String(20), nullable=False)  # 'customer' or 'admin'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class UserSession(Base):
    """Stores conversation history for each user session"""
    __tablename__ = 'user_sessions'

    session_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)
    user_email = Column(String(255), nullable=False)
    user_role = Column(String(20), nullable=False)
    conversation_history = Column(JSON, nullable=True, default=list)
    actions_performed = Column(JSON, nullable=True, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def to_dict(self):
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "user_email": self.user_email,
            "user_role": self.user_role,
            "conversation_history": self.conversation_history or [],
            "actions_performed": self.actions_performed or [],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }