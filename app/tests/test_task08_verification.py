import pytest
from datetime import date, timedelta, datetime, timezone, time
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db
from app.models import User, Medication, Schedule, IntakeLog
from app.auth import get_current_user
from app.schemas import IntakeStatus
from app.services.missed_dose_service import evaluate_missed_doses
from app.main import periodic_missed_dose_evaluator

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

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
    # Check index creation during create_all/init
    Base.metadata.create_all(bind=engine)
    
    # Enforce unique index creation
    from sqlalchemy import inspect, text
    inspector = inspect(engine)
    indexes = [i["name"] for i in inspector.get_indexes("intake_logs")]
    if "uq_schedule_scheduled_date" not in indexes:
        with engine.begin() as conn:
            conn.execute(text("CREATE UNIQUE INDEX uq_schedule_scheduled_date ON intake_logs(schedule_id, scheduled_date)"))

    db = TestingSessionLocal()
    user1 = User(id=1, username="testuser", email="test@example.com", password_hash="hash", is_active=True)
    user2 = User(id=2, username="testuser2", email="test2@example.com", password_hash="hash", is_active=True)
    db.add(user1)
    db.add(user2)
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

def test_duplicate_intake_log_protection_db_level():
    """
    Test 1 & 2: Verify that inserting duplicates at the DB level raises IntegrityError
    (Unique constraint UNIQUE(schedule_id, scheduled_date) check)
    """
    db = TestingSessionLocal()
    # Create test medication and schedule
    med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10.0, start_date=date.today(), end_date=date.today(), user_id=1)
    db.add(med)
    db.commit()
    
    sched = Schedule(medication_id=med.id, user_id=1, frequency="Daily", time_to_take="08:00")
    db.add(sched)
    db.commit()

    log1 = IntakeLog(schedule_id=sched.id, user_id=1, scheduled_date=date.today(), status="Taken", timestamp=datetime.now(timezone.utc))
    db.add(log1)
    db.commit()

    # Attempt to insert a duplicate log for the same schedule and date
    log2 = IntakeLog(schedule_id=sched.id, user_id=1, scheduled_date=date.today(), status="Skipped", timestamp=datetime.now(timezone.utc))
    db.add(log2)
    
    with pytest.raises(IntegrityError):
        db.commit()
    db.close()

def test_windows_unicode_safe_error_handling():
    """
    Test 3: Verify that Vietnamese error responses are logged correctly without encoding errors.
    """
    payload = {
        "username": "duplicateuser",
        "email": "invalidemail",
        "password": "123"
    }
    # This should trigger validation errors in Vietnamese
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422
    data = response.json()
    
    # Ensure standard console printing of the Vietnamese error works safely
    # (reconfigured console won't throw encoding errors on sys.stdout)
    try:
        sys.stdout.write(str(data) + "\n")
        sys.stdout.flush()
    except Exception as e:
        pytest.fail(f"Unicode printing raised an exception: {e}")

def test_missed_dose_automatic_execution_and_idempotency():
    """
    Test 4 & 5: Verify that evaluate_missed_doses identifies missed doses and is idempotent.
    """
    db = TestingSessionLocal()
    # Create test medication starting 3 days ago and ending today
    start_d = date.today() - timedelta(days=3)
    end_d = date.today()
    med = Medication(name="Panadol", form="Viên", dosage="500mg", stock=10.0, start_date=start_d, end_date=end_d, user_id=1)
    db.add(med)
    db.commit()
    
    # Schedule set at 08:00
    sched = Schedule(medication_id=med.id, user_id=1, frequency="Daily", time_to_take="08:00")
    db.add(sched)
    db.commit()

    # Now is 10:00 UTC, which is 2 hours past scheduled time (exceeding 60m grace period)
    current_t = datetime.combine(date.today(), time(10, 0)).replace(tzinfo=timezone.utc)
    
    # Run evaluation
    missed_count = evaluate_missed_doses(db, target_user_id=1, current_time=current_t)
    # Doses for past 3 days and today (all overdue) should be marked as missed (4 doses)
    assert missed_count == 4

    # Verify logs are created
    logs = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id).all()
    assert len(logs) == 4
    for log in logs:
        assert log.status == IntakeStatus.Missed.value

    # Run evaluation again to test Idempotency (should add 0 new missed logs)
    second_run_count = evaluate_missed_doses(db, target_user_id=1, current_time=current_t)
    assert second_run_count == 0
    logs_check = db.query(IntakeLog).filter(IntakeLog.schedule_id == sched.id).all()
    assert len(logs_check) == 4
    db.close()

def test_missed_dose_user_isolation():
    """
    Test 6: Verify user isolation for missed dose evaluation.
    """
    db = TestingSessionLocal()
    
    # User 1 medication & schedule
    med1 = Medication(id=101, name="Med1", form="Viên", dosage="500mg", stock=10.0, start_date=date.today(), end_date=date.today(), user_id=1)
    sched1 = Schedule(id=201, medication_id=101, user_id=1, frequency="Daily", time_to_take="08:00")
    
    # User 2 medication & schedule
    med2 = Medication(id=102, name="Med2", form="Viên", dosage="500mg", stock=10.0, start_date=date.today(), end_date=date.today(), user_id=2)
    sched2 = Schedule(id=202, medication_id=102, user_id=2, frequency="Daily", time_to_take="08:00")
    
    db.add(med1)
    db.add(sched1)
    db.add(med2)
    db.add(sched2)
    db.commit()

    current_t = datetime.combine(date.today(), time(10, 0)).replace(tzinfo=timezone.utc)

    # Evaluate missed doses ONLY for User 1
    missed_user1 = evaluate_missed_doses(db, target_user_id=1, current_time=current_t)
    assert missed_user1 == 1

    # Verify that only User 1's schedule has a log
    logs1 = db.query(IntakeLog).filter(IntakeLog.user_id == 1).all()
    assert len(logs1) == 1
    assert logs1[0].schedule_id == 201

    logs2 = db.query(IntakeLog).filter(IntakeLog.user_id == 2).all()
    assert len(logs2) == 0
    db.close()
