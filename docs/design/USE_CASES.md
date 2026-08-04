# USE CASE MODEL & SPECIFICATIONS (REVISED & FINALIZED)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.2.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Alignment Review)  

---

# 1. Requirements Quality Review

| Requirement ID | Correct | Complete | Consistent | Testable | Identified Issue / Quality Note |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **FR-001 User Registration** | Yes | Yes | Yes | Yes | Đã hoàn chỉnh. Validate email, username, password. |
| **FR-002 User Login** | Yes | Yes | Yes | Yes | Hoàn chỉnh. Trả về JWT Access Token. |
| **FR-003 Add Medication** | Yes | Yes | Yes | Yes | Hoàn chỉnh. Validate stock >= 0 (Thuộc phạm vi SRS). |
| **FR-004 Edit Medication** | Yes | Partial | Yes | Yes | API Backend có sẵn, thiếu UI Button trên Frontend. |
| **FR-005 Delete Medication** | Yes | Yes | Yes | Yes | Hoàn chỉnh. CASCADE delete liên quan. |
| **FR-006 Create Schedule** | Yes | Yes | Yes | Yes | Hoàn chỉnh. Validate regex `HH:MM`. |
| **FR-007 Edit/Delete Schedule** | Yes | Partial | Yes | Yes | API Backend có sẵn, thiếu UI Controls trên Frontend. |
| **FR-008 Date Range (Start/End)** | Yes | No | Yes | Yes | Thiếu trường `start_date` và `end_date` trong Model & DB. |
| **FR-009 Log Intake (Taken/Skipped)**| Yes | Yes | Yes | Yes | Hoàn chỉnh. Tự động trừ kho khi Taken. |
| **FR-010 Auto Missed Dose** | Yes | No | Yes | Yes | Chưa triển khai Background Scheduler hoặc Auto-check logic. |
| **FR-011 Adherence Analytics** | Partial | Partial | No | Yes | Thuật toán cũ tính sai do bỏ qua các liều chưa log. |

---

# 2. Requirement Conflict & Concept Disambiguation Analysis

### 2.1 Medication vs. Schedule
* **Phân biệt:** `Medication` là thực thể quản lý thông tin thuốc (Tên, Dạng bào chế, Liều lượng, Tồn kho, Khoảng ngày bắt đầu/kết thúc). `Schedule` là quy tắc thời gian thiết lập cho thuốc đó (ví dụ: `08:00`, `20:00`). Một `Medication` có thể có 1 hoặc nhiều `Schedule`.

### 2.2 Scheduled Dose vs. Intake Log
* **Phân biệt:** 
  * `Scheduled Dose` (Liều dự kiến): Là một ca uống thuốc **được hệ thống kỳ vọng (Derived/Projected)** tại một mốc ngày và giờ cụ thể, được định danh bởi cặp `(schedule_id, scheduled_date)`.
  * `Intake Log` (Nhật ký ghi nhận): Là bản ghi **hành động thực tế (Persistent Entity)** của người dùng đối với ca uống thuốc `(schedule_id, scheduled_date)` (Trạng thái `Taken`, `Skipped`, `Snoozed`, `Missed`). Mỗi ca uống chỉ có duy nhất 1 bản ghi `IntakeLog`.

### 2.3 Medication Active Status vs. Dose Status
* **Phân biệt:**
  * **Medication Status:** Trạng thái của toàn bộ đơn thuốc (`ACTIVE` nếu ngày hiện tại nằm trong khoảng `start_date` -> `end_date`; `INACTIVE` nếu ngoài khoảng).
  * **Dose Status:** Trạng thái của một ca uống thuốc cụ thể trong ngày (`PENDING`, `TAKEN`, `SKIPPED`, `SNOOZED`, `MISSED`).

---

# 3. Actor Model

| Actor ID | Actor Name | Description | Responsibilities |
| :--- | :--- | :--- | :--- |
| **ACT-001** | **Patient / Personal User** | Người dùng cá nhân sử dụng ứng dụng MediSafe trên trình duyệt web. | - Quản lý tài khoản cá nhân.<br/>- Quản lý danh mục thuốc và tồn kho.<br/>- Thiết lập lịch uống thuốc.<br/>- Ghi nhận hành động uống thuốc hàng ngày.<br/>- Xem báo cáo tỷ lệ tuân thủ điều trị. |
| **ACT-002** | **System Scheduler (Automated)** | Tiến trình tự động chạy ngầm trên hệ thống server (Future Component). | - Tự động quét và phát hiện các ca uống thuốc quá hạn `(schedule_id, scheduled_date)`. Bỏ qua các ca đã `TAKEN`, `SKIPPED`, `MISSED`.<br/>- Đánh dấu/Cập nhật trạng thái `MISSED` cho các ca quá 60 phút Grace Period. |

---

# 4. Use Case Specifications (Updated with Exclusions & Fixed Grace Period)

### UC-010: Record Medication Intake (Mark Taken / Skip / Snooze)
* **Primary Actor:** ACT-001 Patient
* **Goal:** Ghi nhận hoặc cập nhật hành động thực tế đối với ca uống thuốc `(schedule_id, scheduled_date)`.
* **Preconditions:** Lịch uống thuốc active trong ngày `scheduled_date`.
* **Main Success Flow (Mark Taken - UC-011):**
  1. Người dùng chọn ca uống thuốc `(schedule_id, scheduled_date)` và bấm nút "Đã uống" (`Taken`).
  2. Backend kiểm tra tồn kho của thuốc tương ứng: $stock \ge 1.0$.
  3. Backend kiểm tra bản ghi `intake_log` theo cặp `(schedule_id, scheduled_date)`:
     * Nếu **chưa có log**: Tạo mới `intake_log` với status `"Taken"`.
     * Nếu **đã có log** (ví dụ: đang ở status `"Missed"` hoặc `"Snoozed"`): **UPDATE bản ghi hiện có** sang status `"Taken"`, cập nhật timestamp (Không tạo log trùng lặp).
  4. Backend giảm tồn kho đi 1 (`stock = stock - 1.0`).
  5. Hệ thống cập nhật chỉ số Tuân thủ và Tồn kho trên Dashboard.
* **Alternative Flows:**
  * **3a. Skip Dose (UC-012):** Người dùng chọn "Bỏ qua". Backend ghi/cập nhật log status `"Skipped"`, không trừ tồn kho.
  * **3b. Snooze Dose (UC-013):** Người dùng chọn "Tạm hoãn". Backend ghi/cập nhật log status `"Snoozed"`. **Tạm hoãn dựa trên Fixed 60-minute Grace Period kể từ `time_to_take` (Không cần lưu `snooze_until`).**
* **Exception Flows:**
  * **2a. Tồn kho không đủ (stock < 1.0):** Backend từ chối ghi nhận `Taken`, trả về lỗi HTTP 400 (`"Số lượng thuốc trong kho không đủ (đã hết)."`).

---

### UC-014: Determine Missed Dose
* **Primary Actor:** ACT-002 System Scheduler
* **Goal:** Tự động phát hiện các ca uống thuốc đã quá mốc 60 phút Grace Period mà không được ghi nhận.
* **Preconditions:** Đến mốc giờ kiểm tra định kỳ của hệ thống server.
* **Main Success Flow:**
  1. Scheduler quét toàn bộ ca uống thuốc `(schedule_id, scheduled_date)` dự kiến trong ngày.
  2. **BẮT BUỘC BỎ QUA (EXPLICITLY SKIP):** Kiểm tra trạng thái hiện tại của ca uống. Nếu ca uống đã có `intake_log` ở một trong các trạng thái kết thúc (`"Taken"`, `"Skipped"`, `"Missed"`), Scheduler **bỏ qua hoàn toàn và không can thiệp**.
  3. So sánh `Thời gian hiện tại` với `time_to_take + 60 minutes Grace Period`.
  4. Đối với các ca chưa có log (`PENDING`) hoặc đang ở trạng thái `"Snoozed"` khi quá mốc 60 phút Grace Period, Scheduler tự động ghi/cập nhật bản ghi `intake_log` `(schedule_id, scheduled_date)` thành status `"Missed"`.
  5. Cập nhật tỷ lệ tuân thủ.
