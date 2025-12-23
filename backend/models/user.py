import datetime as dt
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    wallet_address = Column(String(100), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    access_requests = relationship("AccessRequest", back_populates="user", cascade="all, delete")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete")

