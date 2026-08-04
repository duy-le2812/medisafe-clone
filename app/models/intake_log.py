from datetime import datetime, timezone, date
from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class IntakeLog(Base):

    __tablename__ = "intake_logs"
    __table_args__ = (
        UniqueConstraint("schedule_id", "scheduled_date", name="uq_schedule_scheduled_date"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduled_date = Column(Date, nullable=False, server_default=func.current_date(), index=True)
    status = Column(String(20), nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # ORM Relationships
    user = relationship("User", back_populates="intake_logs")
    schedule = relationship("Schedule", back_populates="intake_logs")
