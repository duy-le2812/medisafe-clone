from datetime import datetime, timezone, date, time, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.models import Schedule, Medication, IntakeLog
from app.schemas import IntakeStatus


def evaluate_missed_doses(
    db: Session,
    target_user_id: Optional[int] = None,
    current_time: Optional[datetime] = None
) -> int:
    """
    Tự động quét và xác định các ca uống thuốc (ScheduledDose) đã quá mốc Grace Period (60 phút)
    mà người dùng chưa ghi nhận.

    Rules:
    - Grace Period = 60 phút kể từ time_to_take.
    - Identity = (schedule_id, scheduled_date).
    - Treatment Period: Medication.start_date <= scheduled_date <= Medication.end_date (Inclusive).
    - Exclusions: Explicitly ignores TAKEN, SKIPPED, MISSED logs.
    - SNOOZED expired: Updates existing IntakeLog from SNOOZED to MISSED.
    - PENDING expired: Creates new IntakeLog with status MISSED.
    - Idempotent: Can be called multiple times without duplicate rows.
    """
    now_utc = current_time or datetime.now(timezone.utc)
    today_date = now_utc.date()

    # Truy vấn tất cả lịch uống active
    query = (
        db.query(Schedule)
        .join(Medication, Schedule.medication_id == Medication.id)
    )
    if target_user_id is not None:
        query = query.filter(Schedule.user_id == target_user_id)

    schedules = query.all()
    missed_count = 0

    for sched in schedules:
        med = sched.medication
        if not med:
            continue

        start_d = med.start_date or today_date
        end_d = med.end_date or today_date

        # Chỉ đánh giá các ngày thuộc Treatment Period và <= ngày hiện tại (không evaluate tương lai)
        eval_start = max(start_d, today_date - timedelta(days=7))
        eval_end = min(end_d, today_date)

        if eval_start > eval_end:
            continue

        try:
            h_str, m_str = sched.time_to_take.split(":")
            h_val, m_val = int(h_str), int(m_str)
        except (ValueError, AttributeError):
            continue

        curr_d = eval_start
        while curr_d <= eval_end:
            # Xây dựng mốc thời gian dự kiến (UTC)
            scheduled_dt = datetime.combine(curr_d, time(h_val, m_val)).replace(tzinfo=timezone.utc)
            deadline = scheduled_dt + timedelta(minutes=60)

            # Nếu thời gian hiện tại đã trôi qua deadline (Grace Period 60m)
            if now_utc > deadline:
                # Kiểm tra bản ghi IntakeLog hiện có cho (schedule_id, scheduled_date)
                existing_log = (
                    db.query(IntakeLog)
                    .filter(
                        IntakeLog.schedule_id == sched.id,
                        IntakeLog.scheduled_date == curr_d
                    )
                    .first()
                )

                if existing_log:
                    # Bỏ qua hoàn toàn các trạng thái kết thúc: Taken, Skipped, Missed
                    if existing_log.status in (
                        IntakeStatus.Taken.value,
                        IntakeStatus.Skipped.value,
                        IntakeStatus.Missed.value
                    ):
                        curr_d += timedelta(days=1)
                        continue
                    
                    # Nếu đang ở trạng thái Snoozed và quá 60m -> Update sang Missed
                    if existing_log.status == IntakeStatus.Snoozed.value:
                        existing_log.status = IntakeStatus.Missed.value
                        existing_log.timestamp = now_utc
                        db.add(existing_log)
                        missed_count += 1
                else:
                    # Chưa có log (PENDING) và đã quá 60m -> Tạo log MISSED mới
                    new_missed_log = IntakeLog(
                        user_id=sched.user_id,
                        schedule_id=sched.id,
                        scheduled_date=curr_d,
                        status=IntakeStatus.Missed.value,
                        timestamp=now_utc
                    )
                    db.add(new_missed_log)
                    missed_count += 1

            curr_d += timedelta(days=1)

    if missed_count > 0:
        db.commit()

    return missed_count
