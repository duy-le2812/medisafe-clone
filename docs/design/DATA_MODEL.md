# LOGICAL & PHYSICAL DATA MODEL SPECIFICATION (REVISED & CONSISTENT)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.1.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Consistency Review)  

---

# 1. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ MEDICATIONS : "owns (1:N)"
    USERS ||--o{ SCHEDULES : "configures (1:N)"
    USERS ||--o{ INTAKE_LOGS : "records (1:N)"
    MEDICATIONS ||--o{ SCHEDULES : "defines (1:N)"
    SCHEDULES ||--o{ INTAKE_LOGS : "tracks (1:N)"

    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        string role
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    MEDICATIONS {
        int id PK
        int user_id FK
        string name
        string form
        string dosage
        float stock
        date start_date
        date end_date
        datetime created_at
        datetime updated_at
    }

    SCHEDULES {
        int id PK
        int user_id FK
        int medication_id FK
        string frequency
        string time_to_take
        datetime created_at
        datetime updated_at
    }

    INTAKE_LOGS {
        int id PK
        int user_id FK
        int schedule_id FK
        date scheduled_date "Candidate Key Part"
        string status "Taken, Skipped, Snoozed, Missed"
        datetime timestamp
    }
```

---

# 2. Data Dictionary

### 2.1 Table: `users`
| Field Name | Data Type | PK/FK | Nullable | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | PK | No | Auto-increment | Primary key người dùng |
| `username` | String(100) | UK | No | N/A | Tên đăng nhập (Unique) |
| `email` | String(255) | UK | No | N/A | Địa chỉ email (Unique) |
| `password_hash` | String(255) | - | No | N/A | Chuỗi mật khẩu hash bằng bcrypt |
| `role` | String(50) | - | No | `'user'` | Phân quyền vai trò |
| `is_active` | Boolean | - | No | `True` | Trạng thái kích hoạt tài khoản |
| `created_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian tạo tài khoản |
| `updated_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian cập nhật gần nhất |

### 2.2 Table: `medications`
| Field Name | Data Type | PK/FK | Nullable | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | PK | No | Auto-increment | Primary key thuốc |
| `user_id` | Integer | FK | Yes | N/A | Foreign key tham chiếu `users.id` (CASCADE) |
| `name` | String(255) | - | No | N/A | Tên thuốc (ví dụ: Panadol) |
| `form` | String(100) | - | No | N/A | Dạng bào chế (Viên, Nước, Kem) |
| `dosage` | String(100) | - | No | N/A | Liều lượng (500mg, 2 viên) |
| `stock` | Float | - | No | `0.0` | Số lượng tồn kho ($\ge 0$, thuộc SRS scope) |
| `start_date` | Date | - | Yes | `Current Date`| Ngày bắt đầu đợt uống thuốc |
| `end_date` | Date | - | Yes | `+30 Days` | Ngày kết thúc đợt uống thuốc |
| `created_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian tạo |
| `updated_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian cập nhật |

### 2.3 Table: `schedules`
| Field Name | Data Type | PK/FK | Nullable | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | PK | No | Auto-increment | Primary key lịch |
| `user_id` | Integer | FK | Yes | N/A | Foreign key tham chiếu `users.id` (CASCADE) |
| `medication_id` | Integer | FK | No | N/A | Foreign key tham chiếu `medications.id` (CASCADE)|
| `frequency` | String(50) | - | No | N/A | Tần suất (Mỗi ngày, 2 ngày/lần) |
| `time_to_take` | String(5) | - | No | N/A | Giờ uống chuẩn `HH:MM` (Regex validated) |
| `created_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian tạo |
| `updated_at` | DateTime(TZ)| - | Yes | `NOW()` | Mốc thời gian cập nhật |

### 2.4 Table: `intake_logs`
| Field Name | Data Type | PK/FK | Nullable | Default | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `id` | Integer | PK | No | Auto-increment | Primary key nhật ký |
| `user_id` | Integer | FK | Yes | N/A | Foreign key tham chiếu `users.id` (CASCADE) |
| `schedule_id` | Integer | FK | No | N/A | Foreign key tham chiếu `schedules.id` (CASCADE) |
| `scheduled_date` | Date | - | No | `Current Date`| Ngày của ca uống (`YYYY-MM-DD`). Kết hợp với `schedule_id` tạo Unique Constraint. |
| `status` | String(20) | - | No | N/A | Trạng thái: `Taken`, `Skipped`, `Snoozed`, `Missed` |
| `timestamp` | DateTime(TZ)| - | No | `UTC NOW()`| Mốc thời gian thực hiện thao tác |

---

# 3. Data Integrity & Constraint Rules

1. **Unique Constraint for Dose Identity:**
   * `UNIQUE(schedule_id, scheduled_date)` trên bảng `intake_logs` nhằm đảm bảo mỗi ca uống thuốc chỉ có duy nhất 1 bản ghi lịch sử, chống trùng lặp dữ liệu.
2. **Foreign Key Cascade Deletion:**
   * `medications.user_id` $\rightarrow$ `users.id` (`ON DELETE CASCADE`).
   * `schedules.medication_id` $\rightarrow$ `medications.id` (`ON DELETE CASCADE`).
   * `intake_logs.schedule_id` $\rightarrow$ `schedules.id` (`ON DELETE CASCADE`).
3. **Check Constraints:**
   * `CHECK (stock >= 0)` trên bảng `medications`.
   * `CHECK (end_date >= start_date)` trên bảng `medications`.
4. **Database Indexes:**
   * Index trên `users.username` và `users.email`.
   * Index trên `medications.user_id` và `medications.name`.
   * Index trên `schedules.user_id` và `schedules.medication_id`.
   * Unique Index trên `intake_logs.(schedule_id, scheduled_date)`.
