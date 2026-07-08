from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class IntakeLog(Base):
    """
    Model cho bảng IntakeLog (Lịch sử phản hồi nhắc nhở)
    """
    __tablename__ = "intake_logs"

    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False, index=True)
    status = Column(String(20), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    schedule = relationship("Schedule", backref="intake_logs")
