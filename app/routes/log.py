from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone, date

from app.database import get_db
from app.models import Schedule, IntakeLog, Medication, User
from app.auth import get_current_user
from app.schemas import IntakeLogCreate, IntakeLogResponse, IntakeStatus

router = APIRouter(
    prefix="/logs",
    tags=["logs"],
    dependencies=[Depends(get_current_user)]
)


@router.get("", response_model=List[IntakeLogResponse])
def list_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(IntakeLog)
        .filter(IntakeLog.user_id == current_user.id)
        .order_by(IntakeLog.scheduled_date.desc(), IntakeLog.timestamp.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.post("", response_model=IntakeLogResponse, status_code=status.HTTP_201_CREATED)
def create_intake_log(
    log: IntakeLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    scheduled_d = log.scheduled_date or date.today()

    # Đảm bảo schedule thuộc về user hiện tại
    schedule = (
        db.query(Schedule)
        .filter(Schedule.id == log.schedule_id, Schedule.user_id == current_user.id)
        .first()
    )
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lịch uống không tồn tại",
        )

    # Đảm bảo scheduled_date nằm trong khoảng đợt điều trị (start_date <= scheduled_date <= end_date)
    medication = (
        db.query(Medication)
        .filter(Medication.id == schedule.medication_id, Medication.user_id == current_user.id)
        .first()
    )
    if medication:
        if medication.start_date and scheduled_d < medication.start_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ngày uống {scheduled_d} nằm trước ngày bắt đầu đợt điều trị ({medication.start_date})."
            )
        if medication.end_date and scheduled_d > medication.end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ngày uống {scheduled_d} vượt quá ngày kết thúc đợt điều trị ({medication.end_date})."
            )

    # Kiểm tra bản ghi IntakeLog đã tồn tại cho (schedule_id, scheduled_date)
    existing_log = (
        db.query(IntakeLog)
        .filter(
            IntakeLog.schedule_id == log.schedule_id,
            IntakeLog.scheduled_date == scheduled_d,
            IntakeLog.user_id == current_user.id
        )
        .first()
    )

    # Xử lý khấu trừ tồn kho nếu status là Taken và trước đó chưa ở trạng thái Taken
    if log.status == IntakeStatus.Taken:
        is_already_taken = existing_log and existing_log.status == IntakeStatus.Taken.value
        if not is_already_taken:
            med_to_update = (
                db.query(Medication)
                .filter(Medication.id == schedule.medication_id, Medication.user_id == current_user.id)
                .with_for_update()
                .first()
            )
            if med_to_update:
                if med_to_update.stock < 1:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Số lượng thuốc trong kho không đủ (đã hết).",
                    )
                med_to_update.stock = round(max(0.0, med_to_update.stock - 1), 2)
                db.add(med_to_update)

    # Thao tác Single Record Persistence (Upsert)
    if existing_log:
        existing_log.status = log.status.value
        existing_log.timestamp = datetime.now(timezone.utc)
        db.add(existing_log)
        db.commit()
        db.refresh(existing_log)
        return existing_log
    else:
        db_log = IntakeLog(
            schedule_id=log.schedule_id,
            user_id=current_user.id,
            scheduled_date=scheduled_d,
            status=log.status.value,
            timestamp=datetime.now(timezone.utc),
        )
        db.add(db_log)
        db.commit()
        db.refresh(db_log)
        return db_log


@router.get("/{log_id}", response_model=IntakeLogResponse)
def get_intake_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    log = (
        db.query(IntakeLog)
        .filter(IntakeLog.id == log_id, IntakeLog.user_id == current_user.id)
        .first()
    )
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nhật ký uống thuốc không tồn tại",
        )
    return log


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_intake_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    log = (
        db.query(IntakeLog)
        .filter(IntakeLog.id == log_id, IntakeLog.user_id == current_user.id)
        .first()
    )
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nhật ký uống thuốc không tồn tại",
        )

    db.delete(log)
    db.commit()
