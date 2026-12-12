from datetime import datetime
from enum import Enum
from typing import Optional, List

# Standard library import for SQL abstraction; assuming SQLAlchemy exists in environment
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SqlEnum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    """Base class for all database models."""
    pass

class UserRole(str, Enum):
    """Enumeration of user roles within the Homekaro platform."""
    ADMIN = "ADMIN"
    OWNER = "OWNER"
    TECHNICIAN = "TECHNICIAN"

class User(Base):
    """Model representing a user, potentially an Admin, Owner, or Technician."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    role: Mapped[UserRole] = mapped_column(SqlEnum(UserRole), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bookings: Mapped[List["Booking"]] = relationship("Booking", back_populates="owner")
    assigned_reports: Mapped[List["Report"]] = relationship("Report", back_populates="technician")

class Booking(Base):
    """Model representing a service request/booking created by an Owner."""
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    city: Mapped[str] = mapped_column(String(50), nullable=False)  # 'Patna' or 'Noida'
    building_category: Mapped[str] = mapped_column(String(50), nullable=False)
    location_address: Mapped[str] = mapped_column(String(255), nullable=False)
    defect_description: Mapped[str] = mapped_column(String(1000), nullable=False)
    calculated_fee: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    owner: Mapped[User] = relationship("User", back_populates="bookings")
    health_card: Mapped[Optional["HealthCard"]] = relationship("HealthCard", back_populates="booking", uselist=False)
    report: Mapped[Optional["Report"]] = relationship("Report", back_populates="booking", uselist=False)

class HealthCard(Base):
    """Model representing a health card published by Admin with a configurable metric."""
    __tablename__ = "health_cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(Integer, ForeignKey("bookings.id"), nullable=False, unique=True)
    condition_index: Mapped[float] = mapped_column(Float, nullable=False)  # Configurable value
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="Generated")
    published_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    booking: Mapped[Booking] = relationship("Booking", back_populates="health_card")

class Report(Base):
    """Model representing an inspection report submitted by a Technician."""
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(Integer, ForeignKey("bookings.id"), nullable=False, unique=True)
    technician_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    findings: Mapped[str] = mapped_column(String(2000), nullable=False)
    recommendations: Mapped[str] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    booking: Mapped[Booking] = relationship("Booking", back_populates="report")
    technician: Mapped[User] = relationship("User", back_populates="assigned_reports")