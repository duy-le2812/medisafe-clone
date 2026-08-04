import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models import User, Medication, Schedule, IntakeLog
from app.auth import get_current_user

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


class TestTask03Foundation:

    def test_01_valid_treatment_period(self):
        """Test 1: Tạo thuốc với start_date <= end_date hợp lệ -> Success"""
        payload = {
            "name": "Amoxicillin",
            "form": "Viên nén",
            "dosage": "500mg",
            "stock": 30.0,
            "start_date": "2026-08-01",
            "end_date": "2026-08-05"
        }
        res = client.post("/api/medications", json=payload)
        assert res.status_code == 201
        data = res.json()
        assert data["start_date"] == "2026-08-01"
        assert data["end_date"] == "2026-08-05"

    def test_02_invalid_treatment_period(self):
        """Test 2: start_date > end_date -> Rejected (422)"""
        payload = {
            "name": "Amoxicillin",
            "form": "Viên nén",
            "dosage": "500mg",
            "stock": 30.0,
            "start_date": "2026-08-05",
            "end_date": "2026-08-01"
        }
        res = client.post("/api/medications", json=payload)
        assert res.status_code == 422

    def test_03_end_date_inclusive(self):
        """Test 3: Log vào ngày end_date được chấp nhận; log sau end_date bị từ chối (400)"""
        # Tạo thuốc start 2026-08-01 đến 2026-08-05
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-05"
        })
        med_id = med_res.json()["id"]

        sched_res = client.post("/api/schedules", json={
            "medication_id": med_id, "frequency": "Mỗi ngày", "time_to_take": "08:00"
        })
        sched_id = sched_res.json()["id"]

        # Log đúng ngày end_date (2026-08-05) -> Allowed
        res_end = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-05", "status": "Taken"
        })
        assert res_end.status_code == 201

        # Log sau ngày end_date (2026-08-06) -> Rejected 400
        res_after = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-06", "status": "Taken"
        })
        assert res_after.status_code == 400
        assert "vượt quá ngày kết thúc" in res_after.json()["detail"]

    def test_04_intake_log_scheduled_date(self):
        """Test 4: scheduled_date được lưu trữ & trả về chính xác trong IntakeLog response"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        sched_res = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        })

        log_res = client.post("/api/logs", json={
            "schedule_id": sched_res.json()["id"],
            "scheduled_date": "2026-08-04",
            "status": "Taken"
        })
        assert log_res.status_code == 201
        data = log_res.json()
        assert data["scheduled_date"] == "2026-08-04"

    def test_05_duplicate_dose_prevention(self):
        """Test 5: Tạo 2 log cho cùng 1 (schedule_id, scheduled_date) -> Cập nhật log hiện có, tổng số bản ghi không tăng"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        # Log 1: Snoozed
        res1 = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Snoozed"
        })
        assert res1.status_code == 201
        log_id1 = res1.json()["id"]

        # Log 2: Taken cho cùng ngày 2026-08-04
        res2 = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"
        })
        assert res2.status_code == 201
        log_id2 = res2.json()["id"]

        # Id bản ghi trùng nhau (cập nhật)
        assert log_id1 == log_id2

        # Tổng số log trong DB cho user = 1
        all_logs = client.get("/api/logs").json()
        assert len(all_logs) == 1
        assert all_logs[0]["status"] == "Taken"

    def test_06_different_dates_allowed(self):
        """Test 6: Đặt log cho 2 ngày khác nhau -> Tạo 2 bản ghi riêng biệt"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        res1 = client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"})
        res2 = client.post("/api/logs", json={"schedule_id": sched_id, "scheduled_date": "2026-08-05", "status": "Taken"})

        assert res1.status_code == 201
        assert res2.status_code == 201
        assert res1.json()["id"] != res2.json()["id"]

        all_logs = client.get("/api/logs").json()
        assert len(all_logs) == 2

    def test_07_missed_to_taken_late_intake(self):
        """Test 7: Chuyển status từ MISSED -> TAKEN (Uống bù) -> UPDATE bản ghi cũ, giảm stock 1 lần"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10.0,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        med_id = med_res.json()["id"]
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_id, "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        # Log ban đầu là Missed
        res_missed = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Missed"
        })
        assert res_missed.status_code == 201
        assert res_missed.json()["status"] == "Missed"

        # Tồn kho ban đầu vẫn là 10.0
        med_before = client.get(f"/api/medications/{med_id}").json()
        assert med_before["stock"] == 10.0

        # Người dùng uống bù -> Chuyển sang Taken
        res_taken = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"
        })
        assert res_taken.status_code == 201
        assert res_taken.json()["id"] == res_missed.json()["id"]
        assert res_taken.json()["status"] == "Taken"

        # Tồn kho giảm xuống 9.0
        med_after = client.get(f"/api/medications/{med_id}").json()
        assert med_after["stock"] == 9.0

        # Log Taken lần nữa cho cùng ngày -> Không trừ tồn kho thêm lần nào nữa (vẫn là 9.0)
        client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"
        })
        med_repeat = client.get(f"/api/medications/{med_id}").json()
        assert med_repeat["stock"] == 9.0

    def test_08_user_isolation(self):
        """Test 8: User B không thể tạo log hoặc đọc dữ liệu thuộc về User A"""
        # User 1 tạo thuốc & lịch
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        sched_id = client.post("/api/schedules", json={
            "medication_id": med_res.json()["id"], "frequency": "Mỗi ngày", "time_to_take": "08:00"
        }).json()["id"]

        # Override user thành User 2
        def override_get_user2():
            db = TestingSessionLocal()
            u = db.query(User).filter(User.id == 2).first()
            db.close()
            return u

        app.dependency_overrides[get_current_user] = override_get_user2

        # User 2 cố gắng tạo log cho Schedule của User 1 -> Rejected (404)
        bad_log = client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"
        })
        assert bad_log.status_code == 404

        # Restore override user thành User 1
        app.dependency_overrides[get_current_user] = override_get_current_user

    def test_09_cascade_deletion(self):
        """Test 9: Xóa Medication -> Tự động xóa Schedules và IntakeLogs tương ứng"""
        med_res = client.post("/api/medications", json={
            "name": "Panadol", "form": "Viên", "dosage": "500mg", "stock": 10,
            "start_date": "2026-08-01", "end_date": "2026-08-30"
        })
        med_id = med_res.json()["id"]

        sched_res = client.post("/api/schedules", json={
            "medication_id": med_id, "frequency": "Mỗi ngày", "time_to_take": "08:00"
        })
        sched_id = sched_res.json()["id"]

        client.post("/api/logs", json={
            "schedule_id": sched_id, "scheduled_date": "2026-08-04", "status": "Taken"
        })

        # Xóa Medication
        del_res = client.delete(f"/api/medications/{med_id}")
        assert del_res.status_code == 204

        # Kiểm tra Schedule và Log đã bị xóa khỏi DB
        db = TestingSessionLocal()
        try:
            sched_count = db.query(Schedule).filter(Schedule.id == sched_id).count()
            log_count = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched_id).count()
            assert sched_count == 0
            assert log_count == 0
        finally:
            db.close()
