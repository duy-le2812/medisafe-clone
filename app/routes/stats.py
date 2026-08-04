from datetime import datetime, timedelta, timezone, date, time
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Schedule, Medication, IntakeLog, User
from app.auth import get_current_user
from app.schemas import ComplianceStatsResponse, IntakeStatus
from app.services.missed_dose_service import evaluate_missed_doses

router = APIRouter(
    prefix="/stats",
    tags=["stats"],
    dependencies=[Depends(get_current_user)]
)


@router.get("/compliance", response_model=ComplianceStatsResponse, status_code=status.HTTP_200_OK)
def get_compliance_stats(
    start_date: Optional[date] = Query(None, description="Ngày bắt đầu thống kê (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Ngày kết thúc thống kê (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Tính toán tỷ lệ tuân thủ uống thuốc (Adherence Rate) chính xác dựa trên số liều kỳ vọng (Expected Doses).

    Formula:
    Compliance % = (Taken Doses / Expected Doses) * 100
    Where Expected Doses = Taken + Skipped + Missed

    Exclusions:
    - Future doses & Active PENDING / SNOOZED doses (chưa quá 60m Grace Period) bị loại khỏi mẫu số.
    """
    now_utc = datetime.now(timezone.utc)
    today_d = now_utc.date()

    # Tự động đánh giá các ca uống thuốc quá hạn cho người dùng hiện tại
    evaluate_missed_doses(db, target_user_id=current_user.id, current_time=now_utc)

    # Mặc định khoảng ngày thống kê là 7 ngày gần nhất
    q_end = end_date or today_d
    q_start = start_date or (q_end - timedelta(days=7))

    if q_start > q_end:
        return ComplianceStatsResponse(taken_percentage=0.0, skipped_percentage=0.0)

    schedules = (
        db.query(Schedule)
        .join(Medication, Schedule.medication_id == Medication.id)
        .filter(Schedule.user_id == current_user.id)
        .all()
    )

    taken_count = 0
    skipped_count = 0
    missed_count = 0
    expected_count = 0

    for sched in schedules:
        med = sched.medication
        if not med:
            continue

        start_d = med.start_date or today_d
        end_d = med.end_date or today_d

        # Khoảng ngày đánh giá = Giao giữa Query Period, Treatment Period và <= today
        eval_start = max(q_start, start_d)
        eval_end = min(q_end, end_d, today_d)

        if eval_start > eval_end:
            continue

        try:
            h_str, m_str = sched.time_to_take.split(":")
            h_val, m_val = int(h_str), int(m_str)
        except (ValueError, AttributeError):
            continue

        curr_d = eval_start
        while curr_d <= eval_end:
            scheduled_dt = datetime.combine(curr_d, time(h_val, m_val)).replace(tzinfo=timezone.utc)
            deadline = scheduled_dt + timedelta(minutes=60)

            # Loại bỏ ca uống thuộc tương lai (Scheduled datetime > now_utc)
            if scheduled_dt > now_utc:
                curr_d += timedelta(days=1)
                continue

            existing_log = (
                db.query(IntakeLog)
                .filter(
                    IntakeLog.schedule_id == sched.id,
                    IntakeLog.scheduled_date == curr_d,
                    IntakeLog.user_id == current_user.id
                )
                .first()
            )

            if existing_log:
                if existing_log.status == IntakeStatus.Taken.value:
                    taken_count += 1
                    expected_count += 1
                elif existing_log.status == IntakeStatus.Skipped.value:
                    skipped_count += 1
                    expected_count += 1
                elif existing_log.status == IntakeStatus.Missed.value:
                    missed_count += 1
                    expected_count += 1
                elif existing_log.status == IntakeStatus.Snoozed.value:
                    # Nếu Snoozed nhưng đã quá 60m -> Tính là Missed
                    if now_utc > deadline:
                        missed_count += 1
                        expected_count += 1
                    # Nếu Snoozed vẫn nằm trong 60m -> Bỏ qua (Excluded from denominator)
            else:
                # Nếu chưa có log nhưng đã quá 60m -> Tính là Missed
                if now_utc > deadline:
                    missed_count += 1
                    expected_count += 1
                # Nếu chưa có log và chưa quá 60m (Active Pending) -> Bỏ qua

            curr_d += timedelta(days=1)

    if expected_count == 0:
        return ComplianceStatsResponse(taken_percentage=0.0, skipped_percentage=0.0)

    taken_percentage = round((taken_count / expected_count) * 100, 2)
    skipped_percentage = round((skipped_count / expected_count) * 100, 2)

    return ComplianceStatsResponse(
        taken_percentage=taken_percentage,
        skipped_percentage=skipped_percentage,
    )
