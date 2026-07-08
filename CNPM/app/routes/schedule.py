from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Medication, Schedule
from app.schemas import ScheduleCreate, ScheduleResponse

router = APIRouter(prefix="/schedules", tags=["schedules"])


@router.post("", response_model=ScheduleResponse, status_code=status.HTTP_200_OK)
def create_schedule(schedule: ScheduleCreate, db: Session = Depends(get_db)):
    medication = db.query(Medication).filter(Medication.id == schedule.medication_id).first()
    if not medication:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thuốc không tồn tại",
        )

    db_schedule = Schedule(
        medication_id=schedule.medication_id,
        frequency=schedule.frequency,
        time_to_take=schedule.time_to_take,
    )
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule
