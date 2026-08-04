# MEDISAFE PROJECT AUDIT REPORT

**Project Name:** MediSafe — Medication Reminder & Adherence Management System  
**Repository:** https://github.com/duy-le2812/medisafe-clone  
**Audit Date:** 2026-08-04  
**Audit Status:** Completed  

---

## 1. Repository Structure Audit

### 1.1 Summary of File & Folder Organization

| File / Folder | Purpose | Current State | Issues / Notes |
| :--- | :--- | :--- | :--- |
| `app/main.py` | FastAPI Entry Point | **IMPLEMENTED** | Configures CORS, exception handlers, includes routers (`medication`, `schedule`, `log`, `stats`, `auth`). |
| `app/database.py` | DB Connection & Migration | **IMPLEMENTED** | Connects to SQLite (`medisafe.db`) or PostgreSQL. Fallback logic implemented. Dynamic column inspection for light migration. |
| `app/auth.py` | Auth Helpers & JWT | **IMPLEMENTED** | Password hashing (bcrypt) with Python 3.13 compatibility patch, JWT encoding/decoding, `get_current_user` dependency. |
| `app/schemas.py` | Pydantic Request/Response Models | **IMPLEMENTED** | Schemas for Medication, Schedule, IntakeLog, Stats. Serializes datetime to ISO UTC strings. |
| `app/models/` | SQLAlchemy ORM Entities | **IMPLEMENTED** | `user.py`, `medication.py`, `schedule.py`, `intake_log.py`. |
| `app/routes/` | API Endpoints | **IMPLEMENTED** | `auth_routes.py`, `medication.py`, `schedule.py`, `log.py`, `stats.py`. All protected endpoints enforce `current_user`. |
| `app/tests/` | Pytest Unit / Integration Tests | **IMPLEMENTED** | `test_auth.py`, `test_medication.py`, `test_schedule.py`, `test_intake_log.py`, `test_compliance_stats.py`. |
| `frontend/` | React Single Page Application | **IMPLEMENTED** | Built with Vite 6 + React 19 + TailwindCSS + Lucide Icons + React Hot Toast. |
| `frontend/src/App.jsx` | Client Router & Auth Guard | **IMPLEMENTED** | Routes `/login`, `/register`, `/dashboard` with `ProtectedRoute`. |
| `frontend/src/context/AuthContext.jsx` | Auth State Provider | **IMPLEMENTED** | Manages token in `localStorage`, fetches user info via `/api/auth/me`. |
| `frontend/src/api/` | Axios Client & Service Modules | **IMPLEMENTED** | `axiosClient.js`, `authService.js`, `medicationService.js`, `otherServices.js`. Includes request & response interceptors. |
| `frontend/src/pages/Dashboard/` | Main User Dashboard Component | **PARTIALLY IMPLEMENTED** | `Dashboard.jsx` handles overview, medication CRUD, schedule creation, intake logging, compliance view. UI missing Edit Medication, Edit Schedule, and Delete Schedule buttons. |
| `frontend/src/pages/Login/` | Login Screen | **IMPLEMENTED** | `Login.jsx` supports logging in via username or email. |
| `frontend/src/pages/Register/` | User Registration Screen | **IMPLEMENTED** | `Register.jsx` includes client-side validation & error alerts. |
| `archive/` | Legacy Codebase Prototype | **ARCHIVED** | Contains static vanilla HTML/CSS/JS prototype (`archive/frontend/ui/`). Not used in production build. |
| `.github/workflows/` | CI Pipeline Configuration | **IMPLEMENTED** | `python-app.yml` runs pytest on GitHub Actions for Python 3.11. |
| `requirements.txt` | Python Dependencies | **IMPLEMENTED** | FastAPI, uvicorn, sqlalchemy, pytest, httpx, psycopg2-binary, python-dotenv, python-jose, passlib, python-multipart. |

---

## 2. Functional Audit & Status Matrix

| ID | Feature | UI | Logic | Data | Status | Evidence |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **FR-AUTH-01** | Register Account | Yes | Yes | Yes | **IMPLEMENTED** | `Register.jsx`, `auth_routes.py:register`, `test_auth.py` |
| **FR-AUTH-02** | User Login (JWT) | Yes | Yes | Yes | **IMPLEMENTED** | `Login.jsx`, `auth_routes.py:login`, `auth.py` |
| **FR-AUTH-03** | Auth Persistence | Yes | Yes | Yes | **IMPLEMENTED** | `AuthContext.jsx`, token stored in `localStorage`, verified via `GET /api/auth/me` |
| **FR-MED-01** | Add Medication | Yes | Yes | Yes | **IMPLEMENTED** | Form in `Dashboard.jsx`, `POST /api/medications` |
| **FR-MED-02** | View Medication List | Yes | Yes | Yes | **IMPLEMENTED** | Card list in `Dashboard.jsx`, `GET /api/medications` |
| **FR-MED-03** | Edit Medication | No | Yes | Yes | **PARTIALLY IMPLEMENTED** | API `PUT /api/medications/{id}` exists, but UI edit button/form is missing in `Dashboard.jsx` |
| **FR-MED-04** | Delete Medication | Yes | Yes | Yes | **IMPLEMENTED** | Delete button in `Dashboard.jsx`, `DELETE /api/medications/{id}` |
| **FR-MED-05** | Stock Decrement on Intake | N/A | Yes | Yes | **IMPLEMENTED** | `log.py` decrements `Medication.stock` by 1 when status is `"Taken"` |
| **FR-MED-06** | Medication Date Range (Start/End Date) | No | No | No | **NOT IMPLEMENTED** | Models and UI completely lack `start_date` and `end_date` fields |
| **FR-SCH-01** | Create Schedule | Yes | Yes | Yes | **IMPLEMENTED** | Dropdown in `Dashboard.jsx`, `POST /api/schedules` (regex validation `HH:MM`) |
| **FR-SCH-02** | List Schedules | Yes | Yes | Yes | **IMPLEMENTED** | Schedules tab in `Dashboard.jsx`, `GET /api/schedules` |
| **FR-SCH-03** | Edit / Delete Schedule | No | Yes | Yes | **PARTIALLY IMPLEMENTED** | APIs `PUT` & `DELETE` exist in `schedule.py`, but UI action controls missing |
| **FR-TRK-01** | Log Dose (Taken / Skipped / Snoozed) | Yes | Yes | Yes | **IMPLEMENTED** | `Dashboard.jsx` log form, `POST /api/logs` |
| **FR-TRK-02** | Automatic Missed Dose Detection | No | No | No | **NOT IMPLEMENTED** | No background scheduler or real-time check. Missed status is absent in enum |
| **FR-TRK-03** | Pending Doses for Today | Partial | No | No | **PARTIALLY IMPLEMENTED** | Overview shows total schedules count as today's count; no time-based status check |
| **FR-STA-01** | 7-Day Compliance Rate | Yes | Partial | Yes | **PARTIALLY IMPLEMENTED** | `stats.py` calculates percentage only over manually logged items, ignoring unrecorded doses |

---

## 3. Business Logic Audit

### 3.1 Medication Schedule Validation
* **Current State:** `ScheduleCreate` schema enforces regex `^([01]\d|2[0-3]):([0-5]\d)$` for `time_to_take`. `frequency` is an unconstrained string (e.g. `"Mỗi ngày"`).
* **Defect:** No business rule checks if the number of scheduled times matches a `timesPerDay` configuration because `timesPerDay` is not present in the data model.

### 3.2 Medication Validity Period (Start Date / End Date)
* **Current State:** Neither `Medication` nor `Schedule` models track `start_date` or `end_date`.
* **Impact:** Once a medication or schedule is created, it remains active indefinitely. Future or expired prescriptions cannot be managed.

### 3.3 Intake Logging & Stock Management
* **Current State:** When logging a dose as `Taken`, backend checks if `medication.stock < 1`. If `< 1`, returns HTTP 400 (`"Số lượng thuốc trong kho không đủ"`). Otherwise, decrements stock by 1 (`stock = max(0, stock - 1)`).
* **Defect:** Multiple dose logs can be created for the same schedule at the exact same timestamp. Duplicate log submission is not constrained.

### 3.4 Missed Dose Logic
* **Current State:** **NOT IMPLEMENTED**.
* **Defect:** The system relies 100% on manual user entry. If a user forgets to take medicine at 08:00, the system does not mark it as `"Missed"` or notify the user.

### 3.5 Compliance Calculation Flaw
* **Current State:**  
  $$\text{Taken \%} = \frac{\text{Taken Logs}}{\text{Total Logs in 7 Days}} \times 100$$
* **Flaw Scenario:** If a user has 3 scheduled doses per day (21 doses expected in 7 days), but only logs 1 dose as `Taken` and ignores the other 20 doses, `Total Logs` = 1. The adherence calculation yields $1/1 = 100\%$, which is mathematically misleading and clinically invalid.

---

## 4. Data Model Audit

### 4.1 Schema Definitions

#### Entity: `User` (`users` table)
| Field | Type | Nullable | Unique | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | No | Yes (PK) | Auto-increment | Primary Key |
| `username` | String(100) | No | Yes | N/A | User handle |
| `email` | String(255) | No | Yes | N/A | Email address |
| `password_hash` | String(255) | No | No | N/A | Bcrypt hashed password |
| `role` | String(50) | No | No | `'user'` | Access control role |
| `is_active` | Boolean | No | No | `True` | Account active state |
| `created_at` | DateTime(TZ) | Yes | No | `func.now()` | Creation timestamp |
| `updated_at` | DateTime(TZ) | Yes | No | `func.now()` | Last update timestamp |

#### Entity: `Medication` (`medications` table)
| Field | Type | Nullable | Foreign Key | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | No | N/A (PK) | Auto-increment | Primary Key |
| `user_id` | Integer | Yes | `users.id` (CASCADE) | N/A | Owner User ID |
| `name` | String(255) | No | N/A | N/A | Medication name |
| `form` | String(100) | No | N/A | N/A | Form (Viên, Nước, etc.) |
| `dosage` | String(100) | No | N/A | N/A | Strength (e.g. 500mg) |
| `stock` | Float | No | N/A | `0.0` | Remaining stock (>= 0) |
| `created_at` | DateTime(TZ) | Yes | N/A | `func.now()` | Creation timestamp |
| `updated_at` | DateTime(TZ) | Yes | N/A | `func.now()` | Last update timestamp |

#### Entity: `Schedule` (`schedules` table)
| Field | Type | Nullable | Foreign Key | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | No | N/A (PK) | Auto-increment | Primary Key |
| `user_id` | Integer | Yes | `users.id` (CASCADE) | N/A | Owner User ID |
| `medication_id` | Integer | No | `medications.id` (CASCADE) | N/A | Target Medication ID |
| `frequency` | String(50) | No | N/A | N/A | Frequency description |
| `time_to_take` | String(5) | No | N/A | N/A | Time string (`HH:MM`) |
| `created_at` | DateTime(TZ) | Yes | N/A | `func.now()` | Creation timestamp |
| `updated_at` | DateTime(TZ) | Yes | N/A | `func.now()` | Last update timestamp |

#### Entity: `IntakeLog` (`intake_logs` table)
| Field | Type | Nullable | Foreign Key | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | No | N/A (PK) | Auto-increment | Primary Key |
| `user_id` | Integer | Yes | `users.id` (CASCADE) | N/A | Owner User ID |
| `schedule_id` | Integer | No | `schedules.id` (CASCADE) | N/A | Target Schedule ID |
| `status` | String(20) | No | N/A | N/A | `Taken`, `Skipped`, `Snoozed` |
| `timestamp` | DateTime(TZ) | No | N/A | `now(UTC)` | Action timestamp |

---

## 5. Storage & Persistence Audit

* **Backend Storage:** Uses SQLAlchemy ORM. Default connection string is SQLite (`sqlite:///./medisafe.db`). Connection fallback logic switches seamlessly if PostgreSQL is configured in `.env`.
* **Frontend Storage:** Uses browser `localStorage` strictly for persisting `access_token` across page refreshes.
* **Assessment:** Suitable for the current academic project scope. Database schema management currently uses simple table reflection inspection in `init_db()`. No Alembic migration tool is configured yet.

---

## 6. Time & Timezone Audit

* **Severity:** **HIGH**
* **Finding:**
  1. `IntakeLog.timestamp` is stored as UTC (`datetime.now(timezone.utc)`).
  2. `Schedule.time_to_take` is stored as a naive String (`"08:00"`).
  3. Querying 7-day stats uses `datetime.now(timezone.utc) - timedelta(days=7)`.
* **Risk / Impact:** Users in timezone `UTC+7` (Vietnam) logging doses past 17:00 UTC (00:00 UTC+7) will have timestamps recorded under the previous UTC calendar date. Comparing naive string time `"08:00"` with UTC timestamps without timezone offset causes offset bugs.

---

## 7. Security Audit

* **Authentication & Authorization:** Implemented via OAuth2 Bearer tokens with JWT (HS256). All API endpoints enforce user isolation (`filter(Model.user_id == current_user.id)`).
* **Password Storage:** Uses `passlib[bcrypt]` with custom Python 3.13 compatibility wrapper for password length truncation at 72 bytes.
* **Secret Key Safety:** `app/auth.py` raises explicit `RuntimeError` on startup if `SECRET_KEY` is missing from `.env`.
* **CORS:** Configured via `CORS_ORIGINS` environment variable in `app/main.py`.

---

## 8. Development & Testing Audit

* **Automated Tests:** 5 backend test suites in `app/tests/` using `pytest`.
  * `test_auth.py`: 100% pass (Registration, Login, Duplicate checks, Password hashing).
  * `test_medication.py`: 100% pass (CRUD, stock check, validation).
  * `test_schedule.py`: 100% pass (Schedule creation & regex format).
  * `test_intake_log.py`: 100% pass (Log creation, stock deduction).
  * `test_compliance_stats.py`: 100% pass (Compliance percentage).
* **Frontend Tests:** **NOT IMPLEMENTED**. No unit tests (Vitest/Jest) or E2E tests (Cypress/Playwright).
* **CI/CD Pipeline:** GitHub Actions workflow `.github/workflows/python-app.yml` builds Python 3.11 environment and runs `pytest` automatically.
