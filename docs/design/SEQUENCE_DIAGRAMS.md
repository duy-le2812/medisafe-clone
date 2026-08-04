# SEQUENCE DIAGRAMS SPECIFICATION (REVISED & FINALIZED)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.2.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Alignment Review)  

---

# 1. Add Medication Sequence Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as ACT-001: Patient
    participant FE as React Frontend (Dashboard)
    participant API as FastAPI Router (/api/medications)
    participant Auth as Auth Dependency (get_current_user)
    participant DB as Database (SQLAlchemy / SQLite)

    User->>FE: Fills Add Medication Form & clicks "Save"
    FE->>API: POST /api/medications (JSON body + Bearer Token)
    API->>Auth: Verify JWT Token
    Auth-->>API: Returns Valid User Object (id = current_user.id)
    
    API->>API: Validate input (stock >= 0, start_date <= end_date)
    alt Validation Fails
        API-->>FE: 422 Unprocessable Entity (Error details)
        FE-->>User: Displays error notification toast
    else Validation Succeeds
        API->>DB: INSERT INTO medications (name, form, dosage, stock, start_date, end_date, user_id)
        DB-->>API: Returns DB Medication record with generated ID
        API-->>FE: 201 Created (MedicationResponse JSON)
        FE->>FE: Update Local Medications State
        FE-->>User: Displays success toast & updates list
    end
```

---

# 2. Record Intake (Mark Taken / Late Intake Update) Sequence Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as ACT-001: Patient
    participant FE as React Frontend
    participant API as FastAPI Router (/api/logs)
    participant Auth as Auth Dependency
    participant DB as Database (SQLAlchemy)

    User->>FE: Clicks "Mark as Taken" for (schedule_id, scheduled_date)
    FE->>API: POST /api/logs {schedule_id: 5, scheduled_date: "2026-08-04", status: "Taken"}
    API->>Auth: Verify JWT Token & Ownership
    Auth-->>API: Authorized User

    API->>DB: BEGIN TRANSACTION
    API->>DB: SELECT * FROM medications WHERE id = schedule.medication_id FOR UPDATE
    DB-->>API: Returns Medication Record (stock = S)

    alt Stock is Less than 1 (stock < 1.0)
        API->>DB: ROLLBACK TRANSACTION
        API-->>FE: 400 Bad Request ("Số lượng thuốc trong kho không đủ")
        FE-->>User: Displays error toast ("Kho đã hết thuốc!")
    else Stock Available (stock >= 1.0)
        API->>DB: SELECT * FROM intake_logs WHERE schedule_id = 5 AND scheduled_date = '2026-08-04'
        alt Log Already Exists (status was "Missed" or "Snoozed")
            API->>DB: UPDATE intake_logs SET status = 'Taken', timestamp = UTC NOW() WHERE id = existing_log.id
        else No Log Exists Yet
            API->>DB: INSERT INTO intake_logs (user_id, schedule_id, scheduled_date, status = 'Taken', timestamp = UTC NOW())
        end
        API->>DB: UPDATE medications SET stock = stock - 1.0 WHERE id = med_id
        API->>DB: COMMIT TRANSACTION
        DB-->>API: Success Response (IntakeLogResponse JSON)
        FE->>FE: Refresh Logs & Adherence State
        FE-->>User: Displays "Nhật ký đã được ghi nhận!" & updates UI
    end
```

---

# 3. Missed Dose Automatic Evaluation Sequence Flow (With Explicit Filtering)

```mermaid
sequenceDiagram
    autonumber
    participant System as System Scheduler / Runtime Evaluator
    participant Service as Compliance & Schedule Service
    participant DB as Database (SQLAlchemy)

    Note over System, DB: Automated Background Process (runs periodically)
    System->>Service: Trigger EvaluateMissedDoses()
    Service->>DB: Query Active Schedules where start_date <= TODAY <= end_date
    DB-->>Service: Returns List of Active Schedules

    loop For Each Active Schedule
        Service->>Service: Check IF Current Time >= time_to_take + 60 mins Grace Period
        opt Grace Period Expired (Current Time >= time_to_take + 60m)
            Service->>DB: SELECT * FROM intake_logs WHERE schedule_id = S.id AND scheduled_date = TODAY
            DB-->>Service: Log Record (if any)
            
            alt Existing Log has status IN ('Taken', 'Skipped', 'Missed')
                Service->>Service: EXPLICITLY SKIP (Do Nothing for Terminal States)
            else Existing Log has status 'Snoozed'
                Service->>DB: UPDATE intake_logs SET status = 'Missed', timestamp = UTC NOW() WHERE id = log.id
            else No Log Exists Yet (PENDING)
                Service->>DB: INSERT INTO intake_logs (user_id, schedule_id, scheduled_date, status = 'Missed', timestamp = UTC NOW())
            end
        end
    end

    Service-->>System: Evaluation Complete
```
