# MediSafe — Medication Reminder & Adherence Management System

![Version](https://img.shields.io/badge/version-1.0.0--release-emerald)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688)
![React](https://img.shields.io/badge/React-19-61dafb)
![Build Status](https://img.shields.io/badge/build-passing-brightgreen)

MediSafe là hệ thống quản lý lịch uống thuốc, theo dõi đợt điều trị (Treatment Period), tự động phát hiện ca quên uống (Missed Dose 60-minute Grace Period) và phân tích tỷ lệ tuân thủ điều trị (Compliance Analytics Engine). Dự án phục vụ môn **Công nghệ Phần mềm (Software Engineering)**.

---

## 🛠️ Kiến trúc Hệ thống (System Architecture)

```text
[ React 19 + Vite 6 + TailwindCSS Client ]
                     │ (REST API / JSON / Bearer JWT)
                     ▼
[ FastAPI (Python 3.11+) Web Server ]
                     │ (SQLAlchemy ORM + Dynamic Migrations)
                     ▼
[ Database: SQLite (Local) / PostgreSQL (Production) ]
```

---

## 1. Product Overview

### Product Vision

MediSafe is a medication management system designed to help users
manage their medications, schedules, intake records, and treatment
adherence in a simple and reliable way.

The product aims to reduce missed doses and make medication adherence
easier to monitor through:

- Medication management
- Medication scheduling
- Intake tracking
- Missed-dose detection
- Treatment-period management
- Compliance analytics

### Problem Statement

Medication users may forget doses, take medication at incorrect times,
or have difficulty tracking their adherence over a treatment period.

MediSafe addresses this problem by providing a centralized system
for managing medication information and monitoring medication intake.

---

## 2. Product Vision & MVP

### Product Vision

> To provide a simple and reliable medication management platform
> that helps users organize their treatment, remember medication
> schedules, record intake, and understand their adherence.

### MVP Goal

The MVP focuses on the core medication-adherence workflow:

User
→ Manage Medication
→ Create Schedule
→ Record Intake
→ Detect Missed Dose
→ Monitor Compliance

### MVP Scope

The MVP includes:

- User registration and login
- JWT-based authentication
- Medication management
- Treatment period management
- Medication scheduling
- Intake logging
- Missed-dose detection
- Late intake recording
- Compliance analytics
- User data isolation

### Out of Scope for MVP

The following features are not part of the current MVP:

- Doctor/clinic management
- Online pharmacy integration
- Prescription scanning
- Real-time push notifications
- AI-based medical recommendations
- Wearable device integration
---

## 🎯 Cấu trúc Thư mục Dự án

```text
CNPM/
├── app/                        # Backend Application (FastAPI)
│   ├── auth.py                 # JWT Authentication & Password Hashing
│   ├── database.py             # SQLAlchemy Engine, Session & Migration Checker (init_db)
│   ├── main.py                 # FastAPI Entrypoint & CORS Config
│   ├── models/                 # SQLAlchemy Database Models
│   │   ├── user.py
│   │   ├── medication.py       # Medication model (start_date, end_date)
│   │   ├── schedule.py         # Schedule model (time_to_take, frequency)
│   │   └── intake_log.py       # IntakeLog model (scheduled_date, uq_schedule_scheduled_date)
│   ├── routes/                 # API Endpoint Handlers
│   │   ├── auth_routes.py      # Registration & Login routes
│   │   ├── medication.py       # Medication CRUD
│   │   ├── schedule.py         # Schedule CRUD
│   │   ├── log.py              # Intake Log & Late Intake Upsert
│   │   └── stats.py            # Compliance Analytics Engine
│   ├── schemas.py              # Pydantic Schemas & Validators
│   ├── services/               # Core Business Services
│   │   └── missed_dose_service.py # Automatic 60m Grace Period Missed Dose Evaluator
│   └── tests/                  # Automated Pytest Suite (56 tests)
│       ├── test_auth.py
│       ├── test_medication.py
│       ├── test_schedule.py
│       ├── test_intake_log.py
│       ├── test_compliance_stats.py
│       ├── test_task03_foundation.py
│       └── test_task04_missed_and_compliance.py
├── frontend/                   # Frontend Web Application (React 19 + Vite 6)
│   ├── src/
│   │   ├── api/                # Axios Client & API Services
│   │   ├── context/            # AuthContext (JWT State Management)
│   │   ├── pages/              # Router Pages (Dashboard, Login, Register)
│   │   │   └── Dashboard/
│   │   │       └── Dashboard.jsx # Main Adherence Dashboard & Modals
│   │   └── main.jsx
│   └── package.json
├── docs/                       # Software Engineering Requirements & Design Docs
│   ├── requirements/           # AUDIT.md, SRS.md, TRACEABILITY.md, RISK_REGISTER.md
│   └── design/                 # DOMAIN_MODEL.md, STATE_MODEL.md, BUSINESS_RULES.md, DATA_MODEL.md, etc.
├── requirements.txt            # Python Dependencies
└── pytest.ini                  # Pytest Configuration
```

---

## ⚡ Hướng dẫn Cài đặt & Chạy ứng dụng (Local Development)

### 1. Yêu cầu Tiền đề (Prerequisites)
* **Python**: 3.11 trở lên
* **Node.js**: v18 trở lên (khuyên dùng v20/v22)

---

### 2. Khởi tạo & Chạy Backend Server

```bash
# 1. Cài đặt Python Dependencies
pip install -r requirements.txt

# 2. Chạy FastAPI Server qua Uvicorn
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

* API Interactive Docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

### 3. Khởi tạo & Chạy Frontend Web App

Open a new terminal window:

```bash
# 1. Di chuyển vào thư mục frontend
cd frontend

# 2. Cài đặt Node Dependencies
npm install

# 3. Chạy Vite Development Server
npm run dev
```

* Web App URL: `http://localhost:5173` (hoặc cổng hiển thị bởi Vite)

---

## 🧪 Kiểm thử Tự động (Automated Testing)

### 1. Chạy Backend Test Suite (Pytest)

```bash
# Đảm bảo đứng ở thư mục gốc dự án
pytest
```
* **Kết quả kỳ vọng:** `56 passed in ~8s` (100% Pass Rate).

### 2. Kiểm tra Frontend Build Bundle

```bash
cd frontend
npm run build
```
* **Kết quả kỳ vọng:** `✓ 1845 modules transformed.` (0 Build Errors).

---

## 📋 Các Quy tắc Nghiệp vụ Chính (Core Business Rules)

1. **Treatment Period (Đợt điều trị):** Mỗi loại thuốc sở hữu `start_date` và `end_date` ($\text{start\_date} \le \text{end\_date}$, bao gồm cả ngày kết thúc).
2. **Dose Occurrence Identity:** Mỗi ca uống được định danh duy nhất bởi cặp $(\text{schedule\_id}, \text{scheduled\_date})$ kèm ràng buộc `UNIQUE` trên CSDL.
3. **Auto Missed Dose (60m Grace Period):** Ca uống quá 60 phút kể từ `time_to_take` mà chưa ghi nhận sẽ tự động chuyển sang `MISSED`.
4. **Late Intake (Uống bù):** Cho phép thực hiện uống bù (`MISSED -> TAKEN`), hệ thống sẽ `UPDATE` bản ghi hiện có mà không sinh dòng trùng lặp và trừ 1 tồn kho (`stock`).
5. **Compliance Engine:** Tỷ lệ tuân thủ $\text{Adherence \%} = \frac{\text{Taken}}{\text{Taken} + \text{Skipped} + \text{Missed}} \times 100$. Các ca tương lai và active pending trong mốc 60m hoàn toàn bị loại khỏi mẫu số.
