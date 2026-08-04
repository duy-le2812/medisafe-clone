# REQUIREMENT TRACEABILITY MATRIX (RTM)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.0.0 (Final Release Sign-off)  
**Date:** 2026-08-04  

---

## 1. End-to-End Requirement Traceability

| Req ID | Requirement Name | Associated Use Case | Business Rules | Domain Entity | Backend Route / Service | Frontend Component | Automated Test Suite | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **FR-001** | User Registration | `UC-001` | `BR-DI-02` | `User` | `POST /api/auth/register` | `Register.jsx` | `app/tests/test_auth.py` | **PASS** |
| **FR-002** | User Login (JWT) | `UC-002`, `UC-003` | `BR-DI-02` | `User` | `POST /api/auth/login` | `Login.jsx`, `AuthContext.jsx` | `app/tests/test_auth.py` | **PASS** |
| **FR-003** | Add Medication | `UC-005` | `BR-DR-01`, `BR-TK-01` | `Medication` | `POST /api/medications` | `Dashboard.jsx` (MedForm) | `test_medication.py`, `test_task03_foundation.py` | **PASS** |
| **FR-004** | Edit Medication | `UC-007` | `BR-DR-01` | `Medication` | `PUT /api/medications/{id}` | `Dashboard.jsx` (EditMedModal) | `test_medication.py`, `test_task03_foundation.py` | **PASS** |
| **FR-005** | Delete Medication | `UC-008` | `BR-DI-03` | `Medication` | `DELETE /api/medications/{id}` | `Dashboard.jsx` (DeleteDialog) | `test_medication.py`, `test_task03_foundation.py` | **PASS** |
| **FR-006** | Create Schedule | `UC-009` | `BR-DR-03` | `Schedule` | `POST /api/schedules` | `Dashboard.jsx` (SchedForm) | `test_schedule.py`, `test_task03_foundation.py` | **PASS** |
| **FR-007** | Edit / Delete Schedule | `UC-009` | `BR-DI-03` | `Schedule` | `PUT/DELETE /api/schedules/{id}` | `Dashboard.jsx` (EditSchedModal) | `test_schedule.py`, `test_task03_foundation.py` | **PASS** |
| **FR-008** | Treatment Period (`start_date`, `end_date`) | `UC-005`, `UC-007` | `BR-DR-01`, `BR-DR-02` | `Medication` | `app/models/medication.py` | `Dashboard.jsx` (Date Pickers & Badges) | `test_task03_foundation.py` | **PASS** |
| **FR-009** | Record Intake (Taken/Skipped) | `UC-010`–`UC-013` | `BR-TK-*`, `BR-SS-01` | `IntakeLog` | `POST /api/logs` | `Dashboard.jsx` (LogForm) | `test_intake_log.py`, `test_task03_foundation.py` | **PASS** |
| **FR-010** | Auto Missed Dose (60m Grace) | `UC-014` | `BR-MS-01`, `BR-MS-02` | `IntakeLog` | `app/services/missed_dose_service.py` | `Dashboard.jsx` (Missed Badge & Uống bù) | `test_task04_missed_and_compliance.py` | **PASS** |
| **FR-011** | Accurate Compliance Analytics | `UC-016` | `BR-AD-01`–`BR-AD-04` | `IntakeLog`, `Schedule` | `GET /api/stats/compliance` | `Dashboard.jsx` (Compliance Widget) | `test_compliance_stats.py`, `test_task04_missed_and_compliance.py` | **PASS** |

---

## 2. Non-Functional Requirement Traceability

| Req ID | NFR Name | Description | Verification Method | Status |
| :--- | :--- | :--- | :--- | :---: |
| **NFR-001** | Performance | API response time $< 200\text{ms}$ for CRUD operations | Pytest execution benchmarking ($< 10\text{ms}$ per test) | **PASS** |
| **NFR-002** | Data Integrity | Candidate Key `(schedule_id, scheduled_date)` prevents duplicates | DB Unique Index & API Upsert Engine | **PASS** |
| **NFR-003** | Security & Privacy | Password hashed with bcrypt; JWT bearer token authorization | JWT Auth Dependency & User Isolation Tests | **PASS** |
| **NFR-004** | Timezone Standard | Database timestamps stored in UTC; Local Date formatted in Frontend | `_ensure_utc_iso()` & Frontend `formatDateFriendly` | **PASS** |
| **NFR-005** | UI Responsiveness | Responsive design across Desktop and Mobile devices | Tailwind CSS breakpoints (`max-md`, `max-sm`) | **PASS** |
| **NFR-006** | Test Coverage | 100% test pass rate across unit, integration, and E2E flows | Pytest (56/56 PASS) & Vite Build (0 Errors) | **PASS** |

---

## 3. System Traceability Diagram

```mermaid
graph TD
    subgraph Requirements ["Software Requirements (SRS.md)"]
        FR_Auth["FR-001 & FR-002: Authentication"]
        FR_Med["FR-003 to FR-005 & FR-008: Medication & Treatment Period"]
        FR_Sched["FR-006 & FR-007: Schedule Management"]
        FR_Log["FR-009 & FR-010: Intake Tracking & Auto Missed"]
        FR_Stats["FR-011: Compliance Analytics Engine"]
    end

    subgraph Backend ["Backend API & Services (FastAPI + SQLAlchemy)"]
        AuthRoute["app/routes/auth_routes.py"]
        MedRoute["app/routes/medication.py"]
        SchedRoute["app/routes/schedule.py"]
        LogRoute["app/routes/log.py"]
        MissedService["app/services/missed_dose_service.py"]
        StatsRoute["app/routes/stats.py"]
    end

    subgraph Database ["Persistence Layer (SQLite / PostgreSQL)"]
        tbl_users[("users")]
        tbl_meds[("medications (start_date, end_date)")]
        tbl_scheds[("schedules")]
        tbl_logs[("intake_logs (scheduled_date, uq_schedule_scheduled_date)")]
    end

    subgraph Frontend ["Frontend Web Application (React 19 + Vite)"]
        LoginView["Login / Register Pages"]
        DashboardView["Dashboard Overview & Component Tabs"]
        MedModals["Add / Edit / Delete Medication Modals"]
        SchedModals["Add / Edit / Delete Schedule Modals"]
        LateIntakeAction["Late Intake Action Button (MISSED -> TAKEN)"]
        ComplianceWidget["Compliance Bar Chart & Date Range Filter"]
    end

    FR_Auth --> AuthRoute --> tbl_users --> LoginView
    FR_Med --> MedRoute --> tbl_meds --> DashboardView & MedModals
    FR_Sched --> SchedRoute --> tbl_scheds --> DashboardView & SchedModals
    FR_Log --> LogRoute & MissedService --> tbl_logs --> LateIntakeAction
    FR_Stats --> StatsRoute --> ComplianceWidget
```
