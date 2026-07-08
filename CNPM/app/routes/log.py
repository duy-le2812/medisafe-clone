from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Schedule, IntakeLog
from app.schemas import IntakeLogCreate, IntakeLogResponse

router = APIRouter(prefix="/logs", tags=["logs"])


@router.post("", response_model=IntakeLogResponse, status_code=status.HTTP_200_OK)
def create_intake_log(log: IntakeLogCreate, db: Session = Depends(get_db)):
    schedule = db.query(Schedule).filter(Schedule.id == log.schedule_id).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lịch uống không tồn tại",
        )

    db_log = IntakeLog(
        schedule_id=log.schedule_id,
        status=log.status.value,
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log
