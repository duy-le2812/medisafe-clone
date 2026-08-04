import pytest
from datetime import datetime, timezone, date, time, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models import User, Medication, Schedule, IntakeLog
from app.auth import get_current_user
from app.services.missed_dose_service import evaluate_missed_doses

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


def override_get_current_user():
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            user = User(id=1, username="testuser", email="test@example.com", password_hash="hash", is_active=True)
            db.add(user)
            db.commit()
            db.refresh(user)
        return user
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_teardown():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    user1 = User(id=1, username="testuser", email="test@example.com", password_hash="hash", is_active=True)
    user2 = User(id=2, username="otheruser", email="other@example.com", password_hash="hash", is_active=True)
    db.add_all([user1, user2])
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


class TestTask04MissedAndCompliance:

    def test_01_before_grace_period(self):
        """Test 01: Giờ uống 08:00, thời gian hiện tại 08:30 -> Chưa quá Grace Period 60m -> NOT MISSED"""
        db = TestingSessionLocal()
        try:
            curr_t = datetime(2026, 8, 4, 8, 30, tzinfo=timezone.utc)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_t.date(), end_date=curr_t.date() + timedelta(days=5))
            db.add(med)
            db.commit()
            db.refresh(med)

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            missed_count = evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            assert missed_count == 0
            log_count = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id).count()
            assert log_count == 0
        finally:
            db.close()

    def test_02_after_grace_period(self):
        """Test 02: Giờ uống 08:00, thời gian hiện tại 09:01 -> Đã quá 60m Grace Period -> MISSED (tạo đúng 1 IntakeLog)"""
        db = TestingSessionLocal()
        try:
            curr_t = datetime(2026, 8, 4, 9, 1, tzinfo=timezone.utc)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_t.date(), end_date=curr_t.date() + timedelta(days=5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            missed_count = evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            assert missed_count == 1
            log = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id, IntakeLog.scheduled_date == curr_t.date()).first()
            assert log is not None
            assert log.status == "Missed"
        finally:
            db.close()

    def test_03_snoozed_to_missed(self):
        """Test 03: Status hiện tại là SNOOZED, quá Grace Period 60m -> Status chuyển thành MISSED trên cùng bản ghi log"""
        db = TestingSessionLocal()
        try:
            curr_t = datetime(2026, 8, 4, 9, 5, tzinfo=timezone.utc)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_t.date(), end_date=curr_t.date() + timedelta(days=5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            snooze_log = IntakeLog(user_id=1, schedule_id=sched.id, scheduled_date=curr_t.date(),
                                   status="Snoozed", timestamp=datetime(2026, 8, 4, 8, 15, tzinfo=timezone.utc))
            db.add(snooze_log)
            db.commit()
            original_log_id = snooze_log.id

            evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            db.refresh(snooze_log)
            assert snooze_log.id == original_log_id
            assert snooze_log.status == "Missed"
            assert db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id).count() == 1
        finally:
            db.close()

    def test_04_taken_is_not_overwritten(self):
        """Test 04: Log TAKEN không bị đè bởi Missed Dose Evaluation"""
        db = TestingSessionLocal()
        try:
            curr_t = datetime(2026, 8, 4, 9, 30, tzinfo=timezone.utc)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_t.date(), end_date=curr_t.date() + timedelta(days=5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            taken_log = IntakeLog(user_id=1, schedule_id=sched.id, scheduled_date=curr_t.date(),
                                  status="Taken", timestamp=datetime(2026, 8, 4, 8, 5, tzinfo=timezone.utc))
            db.add(taken_log)
            db.commit()

            evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            db.refresh(taken_log)
            assert taken_log.status == "Taken"
        finally:
            db.close()

    def test_05_skipped_is_not_overwritten(self):
        """Test 05: Log SKIPPED không bị đè bởi Missed Dose Evaluation"""
        db = TestingSessionLocal()
        try:
            curr_t = datetime(2026, 8, 4, 9, 30, tzinfo=timezone.utc)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_t.date(), end_date=curr_t.date() + timedelta(days=5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            skipped_log = IntakeLog(user_id=1, schedule_id=sched.id, scheduled_date=curr_t.date(),
                                    status="Skipped", timestamp=datetime(2026, 8, 4, 8, 5, tzinfo=timezone.utc))
            db.add(skipped_log)
            db.commit()

            evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            db.refresh(skipped_log)
            assert skipped_log.status == "Skipped"
        finally:
            db.close()

    def test_06_missed_is_idempotent(self):
        """Test 06: Missed Dose Evaluation chạy 3 lần liên tiếp -> Chỉ giữ duy nhất 1 IntakeLog với status MISSED"""
        db = TestingSessionLocal()
        try:
            curr_d = date(2026, 8, 4)
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=curr_d, end_date=curr_d + timedelta(days=5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            evaluate_missed_doses(db, target_user_id=1, current_time=datetime(2026, 8, 4, 9, 1, tzinfo=timezone.utc))
            evaluate_missed_doses(db, target_user_id=1, current_time=datetime(2026, 8, 4, 9, 2, tzinfo=timezone.utc))
            evaluate_missed_doses(db, target_user_id=1, current_time=datetime(2026, 8, 4, 9, 3, tzinfo=timezone.utc))

            logs = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id, IntakeLog.scheduled_date == curr_d).all()
            assert len(logs) == 1
            assert logs[0].status == "Missed"
        finally:
            db.close()

    def test_07_end_date_inclusive(self):
        """Test 07: end_date được bao gồm (05/08 eligible; 06/08 ignored)"""
        db = TestingSessionLocal()
        try:
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=date(2026, 8, 1), end_date=date(2026, 8, 5))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="08:00")
            db.add(sched)
            db.commit()

            # Đánh giá lúc 2026-08-06 10:00
            evaluate_missed_doses(db, target_user_id=1, current_time=datetime(2026, 8, 6, 10, 0, tzinfo=timezone.utc))

            log_05 = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id, IntakeLog.scheduled_date == date(2026, 8, 5)).first()
            assert log_05 is not None

            log_06 = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id, IntakeLog.scheduled_date == date(2026, 8, 6)).first()
            assert log_06 is None
        finally:
            db.close()

    def test_08_future_dose_excluded(self):
        """Test 08: Ca uống thuộc tương lai không bị đánh dấu MISSED"""
        db = TestingSessionLocal()
        try:
            med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10, user_id=1,
                             start_date=date.today(), end_date=date.today() + timedelta(days=10))
            db.add(med)
            db.commit()

            sched = Schedule(user_id=1, medication_id=med.id, frequency="Mỗi ngày", time_to_take="23:59")
            db.add(sched)
            db.commit()

            curr_t = datetime.combine(date.today(), time(12, 0)).replace(tzinfo=timezone.utc)
            evaluate_missed_doses(db, target_user_id=1, current_time=curr_t)

            log = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id, IntakeLog.scheduled_date == date.today()).first()
            assert log is None
        finally:
            db.close()

    def test_09_compliance_all_taken(self):
        """Test 09: Compliance 5 Taken, 0 Skipped, 0 Missed -> 100%"""
        d_start = date.today() - timedelta(days=5)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": d_end.isoformat()
        })
        med_id = med_res.json()["id"]
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_id, "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        for i in range(1, 6):
            d_str = (date.today() - timedelta(days=i)).isoformat()
            client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": d_str, "status": "Taken"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        assert res.json()["taken_percentage"] == 100.0

    def test_10_compliance_mixed(self):
        """Test 10: Compliance 3 Taken, 1 Skipped, 1 Missed -> 60.0%"""
        d_start = date.today() - timedelta(days=5)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": d_end.isoformat()
        })
        med_id = med_res.json()["id"]
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_id, "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        # 3 Taken
        for i in range(1, 4):
            client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=i)).isoformat(), "status": "Taken"})
        # 1 Skipped
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=4)).isoformat(), "status": "Skipped"})
        # 1 Missed
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=5)).isoformat(), "status": "Missed"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        data = res.json()
        assert data["taken_percentage"] == 60.0
        assert data["skipped_percentage"] == 20.0

    def test_11_compliance_only_skipped(self):
        """Test 11: Compliance 0 Taken, 5 Skipped, 0 Missed -> 0% taken, 100% skipped"""
        d_start = date.today() - timedelta(days=5)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": d_end.isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        for i in range(1, 6):
            client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=i)).isoformat(), "status": "Skipped"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        data = res.json()
        assert data["taken_percentage"] == 0.0
        assert data["skipped_percentage"] == 100.0

    def test_12_compliance_only_missed(self):
        """Test 12: Compliance 0 Taken, 0 Skipped, 5 Missed -> 0% taken, 0% skipped"""
        d_start = date.today() - timedelta(days=5)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": d_end.isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        for i in range(1, 6):
            client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=i)).isoformat(), "status": "Missed"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        data = res.json()
        assert data["taken_percentage"] == 0.0
        assert data["skipped_percentage"] == 0.0

    def test_13_snoozed_pending_excluded(self):
        """Test 13: SNOOZED đang active trong khung 60m Grace Period được loại khỏi mẫu số compliance"""
        d_start = date.today() - timedelta(days=2)
        d_end = date.today()

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": (date.today() + timedelta(days=10)).isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "23:59"
        }).json()["id"]

        # 2 Taken quá khứ (days -2 và -1)
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=1)).isoformat(), "status": "Taken"})
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=2)).isoformat(), "status": "Taken"})

        # Snoozed cho hôm nay lúc 23:59 (chưa hết 60m deadline)
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": date.today().isoformat(), "status": "Snoozed"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        # Mẫu số chỉ tính 2 ca Taken quá khứ = 100%
        assert res.json()["taken_percentage"] == 100.0

    def test_14_snoozed_to_missed_counted(self):
        """Test 14: SNOOZED quá 60m chuyển thành MISSED và được tính vào mẫu số compliance (2 Taken, 1 Missed -> 66.67%)"""
        d_start = date.today() - timedelta(days=3)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": (date.today() + timedelta(days=10)).isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "00:01"
        }).json()["id"]

        # 2 Taken quá khứ
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=1)).isoformat(), "status": "Taken"})
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=2)).isoformat(), "status": "Taken"})

        # 1 Missed quá khứ
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": (date.today() - timedelta(days=3)).isoformat(), "status": "Missed"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        assert res.json()["taken_percentage"] == 66.67

    def test_15_empty_expected_dose(self):
        """Test 15: Expected Doses = 0 -> Trả về 0% không gây lỗi division by zero"""
        res = client.get("/api/stats/compliance")
        assert res.status_code == 200
        data = res.json()
        assert data["taken_percentage"] == 0.0
        assert data["skipped_percentage"] == 0.0

    def test_16_treatment_period_boundary(self):
        """Test 16: Treatment Period start_date & end_date được tôn trọng trong compliance"""
        d_start = date.today() - timedelta(days=2)
        d_end = date.today() - timedelta(days=1)

        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": d_start.isoformat(),
            "end_date": d_end.isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": d_end.isoformat(), "status": "Taken"})

        res = client.get(f"/api/stats/compliance?start_date={d_start.isoformat()}&end_date={d_end.isoformat()}")
        assert res.status_code == 200
        assert res.json()["taken_percentage"] == 50.0

    def test_17_analytics_date_range(self):
        """Test 17: Query params start_date & end_date chỉ lọc đúng các liều trong khoảng truy vấn"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": (date.today() - timedelta(days=10)).isoformat(),
            "end_date": (date.today() + timedelta(days=10)).isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        d1 = (date.today() - timedelta(days=1)).isoformat()
        d2 = (date.today() - timedelta(days=2)).isoformat()
        d5 = (date.today() - timedelta(days=5)).isoformat()

        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": d1, "status": "Taken"})
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": d2, "status": "Taken"})
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": d5, "status": "Missed"})

        # Query range d2 -> d1 (2 ngày, 2 Taken)
        res_filtered = client.get(f"/api/stats/compliance?start_date={d2}&end_date={d1}")
        assert res_filtered.status_code == 200
        assert res_filtered.json()["taken_percentage"] == 100.0

    def test_18_user_isolation(self):
        """Test 18: User A không thể nhìn thấy compliance hoặc doses của User B"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol User 1", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": (date.today() - timedelta(days=5)).isoformat(),
            "end_date": date.today().isoformat()
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]
        client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": date.today().isoformat(), "status": "Taken"})

        # User 2 login
        def override_get_user2():
            db = TestingSessionLocal()
            u = db.query(User).filter(User.id == 2).first()
            db.close()
            return u

        app.dependency_overrides[get_current_user] = override_get_user2

        res_user2 = client.get("/api/stats/compliance")
        assert res_user2.status_code == 200
        assert res_user2.json()["taken_percentage"] == 0.0

        # Restore
        app.dependency_overrides[get_current_user] = override_get_current_user
