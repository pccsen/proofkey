import datetime as dt
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from backend.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    access_request_id = Column(Integer, ForeignKey("access_requests.id"), nullable=True)
    event = Column(String(255), nullable=False)
    decision = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")
    access_request = relationship("AccessRequest", back_populates="audit_logs")

