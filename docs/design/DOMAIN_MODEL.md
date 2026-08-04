# DOMAIN MODEL SPECIFICATION (REVISED & CONSISTENT)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.1.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Consistency Review)  

---

# 1. Core Domain Concepts & Entity Classification

```mermaid
classDiagram
    class User {
        +int id
        +string username
        +string email
        +string password_hash
        +string role
        +bool is_active
        +datetime created_at
    }

    class Medication {
        +int id
        +int user_id
        +string name
        +string form
        +string dosage
        +float stock
        +date start_date
        +date end_date
        +bool is_active(target_date)
    }

    class Schedule {
        +int id
        +int user_id
        +int medication_id
        +string frequency
        +string time_to_take
    }

    class ScheduledDose {
        <<Derived / Projected Entity>>
        +int schedule_id
        +date scheduled_date
        +string scheduled_time
        +DoseStatus get_current_status()
    }

    class IntakeLog {
        <<Persistent Entity>>
        +int id
        +int user_id
        +int schedule_id
        +date scheduled_date
        +string status
        +datetime timestamp
    }

    User "1" -- "0..*" Medication : owns
    User "1" -- "0..*" Schedule : configures
    User "1" -- "0..*" IntakeLog : records
    Medication "1" -- "0..*" Schedule : defines
    Schedule "1" -- "0..*" ScheduledDose : projects
    Schedule "1" -- "0..*" IntakeLog : tracks
    ScheduledDose "1" ..> "0..1" IntakeLog : persisted_by
```

---

# 2. Detailed Entity Definitions & Identity Design

### 2.1 Medication (Persistent)
* **Mô tả:** Đại diện cho một loại thuốc trong danh mục cá nhân của người dùng, bao gồm thông tin đơn thuốc, số lượng tồn kho và khoảng thời gian điều trị.
* **Thuộc tính:** `id` (PK), `user_id` (FK), `name`, `form`, `dosage`, `stock`, `start_date`, `end_date`.

### 2.2 Schedule (Persistent)
* **Mô tả:** Quy tắc thiết lập thời điểm uống thuốc trong ngày cho một `Medication` (ví dụ: `08:00`).
* **Thuộc tính:** `id` (PK), `user_id` (FK), `medication_id` (FK), `frequency`, `time_to_take` (`HH:MM`).

### 2.3 ScheduledDose (Derived / Runtime Projected Entity)
* **Mô tả:** Là một **ca uống thuốc kỳ vọng** phát sinh tại một ngày cụ thể dựa trên `Schedule` và khoảng ngày active của `Medication` (`start_date <= scheduled_date <= end_date`).
* **Identity (Định danh duy nhất):**  
  $$\text{Dose Identity} = (\text{schedule\_id}, \text{scheduled\_date})$$
* **Tự nhiên:** **DERIVED (Không lưu bảng riêng trong DB)**. Khi cần xem danh sách liều kỳ vọng trong ngày, hệ thống chiếu (project) dựa trên `schedules` active và join với `intake_logs` theo `(schedule_id, scheduled_date)`.

### 2.4 IntakeLog (Persistent Entity)
* **Mô tả:** Bản ghi lưu trữ trạng thái thực tế và lịch sử thao tác của người dùng cho ca uống thuốc $(\text{schedule\_id}, \text{scheduled\_date})$.
* **Thuộc tính:** `id` (PK), `user_id` (FK), `schedule_id` (FK), `scheduled_date` (Date), `status` (`Taken`, `Skipped`, `Snoozed`, `Missed`), `timestamp` (UTC Datetime).
* **Identity & Uniqueness Rule:** Mỗi ca uống thuốc $(\text{schedule\_id}, \text{scheduled\_date})$ chỉ có duy nhất 1 bản ghi `IntakeLog` chính thức. Khi cập nhật trạng thái (ví dụ: uống bù từ `MISSED -> TAKEN`), hệ thống **UPDATE bản ghi hiện có**, tuyệt đối KHÔNG tạo bản ghi trùng lặp (duplicate log).

---

# 3. Decision Log Review

### 3.1 Decision: `ScheduledDose` is Derived, `IntakeLog` is Persistent (`DD-001`)
* `ScheduledDose` không cần tạo bảng cơ sở dữ liệu riêng nhằm tránh phình to dữ liệu (data bloating) cho các ca uống trong tương lai.
* Trạng thái thực tế được lưu duy nhất ở bảng `intake_logs` với khóa ứng viên duy nhất `(schedule_id, scheduled_date)`.

### 3.2 Decision: `timesPerDay` is Derived (`DD-002`)
* Số lần uống/ngày được tính động: $\text{timesPerDay} = \text{COUNT}(\text{schedules})$.

### 3.3 Decision: Date Range Inclusivity (`DD-003`)
* `start_date <= scheduled_date <= end_date` (Bao gồm cả ngày kết thúc `end_date`).
