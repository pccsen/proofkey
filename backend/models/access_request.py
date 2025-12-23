import datetime as dt
import enum
from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from backend.database import Base


class AccessStatus(str, enum.Enum):
    pending = "pending"
    allowed = "allowed"
    denied = "denied"


class AccessRequest(Base):
    __tablename__ = "access_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(50), nullable=False)
    service = Column(String(100), nullable=False)
    ttl_seconds = Column(Integer, nullable=False)
    status = Column(Enum(AccessStatus), default=AccessStatus.pending, nullable=False)
    pou_hash = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)

    user = relationship("User", back_populates="access_requests")
    audit_logs = relationship("AuditLog", back_populates="access_request", cascade="all, delete")

    @staticmethod
    def compute_expiry(ttl_seconds: int) -> dt.datetime:
        return dt.datetime.utcnow() + dt.timedelta(seconds=ttl_seconds)

