# DOSE STATE MACHINE MODEL (REVISED & FINALIZED)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.2.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Alignment Review)  

---

# 1. Dose State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> PENDING : Scheduled Dose Projected for Today (schedule_id, scheduled_date)

    PENDING --> TAKEN : User clicks "Mark as Taken" (within 60m Grace Period)
    PENDING --> SKIPPED : User explicitly clicks "Skip"
    PENDING --> SNOOZED : User clicks "Snooze" (remains in 60m Grace Window)
    PENDING --> MISSED : Time + 60m Grace Period Expires without action

    SNOOZED --> TAKEN : User clicks "Mark as Taken" (within 60m Grace Period)
    SNOOZED --> SKIPPED : User clicks "Skip" (within 60m Grace Period)
    SNOOZED --> MISSED : Time + 60m Grace Period Expires without action

    MISSED --> TAKEN : Late Intake Confirmation (Updates existing occurrence record)

    TAKEN --> [*] : Terminal State (Explicitly Ignored by Missed Scheduler)
    SKIPPED --> [*] : Terminal State (Explicitly Ignored by Missed Scheduler)
    MISSED --> [*] : Terminal State (Explicitly Ignored by Missed Scheduler)
```

---

# 2. Dose Identity & State Scope

Mọi trạng thái dose được áp dụng duy nhất cho một ca uống cụ thể được định danh bởi:
$$\text{Dose Occurrence Identity} = (\text{schedule\_id}, \text{scheduled\_date})$$

| State Name | Type | Description | Missed Scheduler Behavior | Stock Impact |
| :--- | :--- | :--- | :--- | :--- |
| **PENDING** | Initial / Virtual | Ca uống thuốc đang chờ đến giờ hoặc trong khung giờ 60 phút Grace Period. | Đánh dấu `MISSED` nếu đã quá `time_to_take + 60m`. | Không trừ |
| **SNOOZED** | Transient | Người dùng bấm tạm hoãn. Hoạt động dựa trên **Fixed 60-minute Grace Period (Không lưu `snooze_until`)**. | Đánh dấu `MISSED` nếu đã quá `time_to_take + 60m`. | Không trừ |
| **TAKEN** | Terminal | Người dùng xác nhận đã uống thuốc thành công. | **Bỏ qua hoàn toàn (Explicitly Ignored)**. | **Trừ 1 tồn kho** |
| **SKIPPED** | Terminal | Người dùng chủ động chọn bỏ qua ca uống thuốc. | **Bỏ qua hoàn toàn (Explicitly Ignored)**. | Không trừ |
| **MISSED** | Terminal (Revocable) | Tự động đánh dấu khi quá `time_to_take + 60m`. | **Bỏ qua hoàn toàn (Explicitly Ignored)**. | Không trừ |

---

# 3. Transition Rules & Specification Updates

### 3.1 Snooze Behavior: Fixed 60-Minute Grace Period (`DD-004`)
* Trạng thái `SNOOZED` ghi nhận ca uống được hoãn lại nhưng vẫn nằm trong khung giờ đệm.
* **Đơn giản hóa thiết kế:** Không cần lưu thêm cột `snooze_until` trong cơ sở dữ liệu. Mọi ca uống ở trạng thái `SNOOZED` đều tuân theo mốc đánh giá chung: $\text{time\_to\_take} + 60\text{ minutes}$.
* Khi thời gian trôi qua mốc `time_to_take + 60 minutes`, nếu ca uống vẫn đang là `SNOOZED`, Missed Scheduler tự động chuyển thành `MISSED`.

### 3.2 Missed Scheduler Explicit Exclusion Rule (`BR-MS-02`)
* Missed Scheduler khi quét DB **bắt buộc loại trừ (explicit filter)** tất cả các bản ghi `intake_logs` có trạng thái:
  * `"Taken"`
  * `"Skipped"`
  * `"Missed"`
* Scheduler **chỉ cập nhật** các ca uống chưa có log (`PENDING`) hoặc các ca đang là `"Snoozed"` nhưng đã quá mốc 60 phút Grace Period.

### 3.3 Late Intake Update: `MISSED -> TAKEN` (`BR-MS-04`)
* Khi người dùng thực hiện Uống bù cho ca `MISSED`, hệ thống **UPDATE** duy nhất bản ghi `intake_log` hiện có của cặp `(schedule_id, scheduled_date)` từ `"Missed"` sang `"Taken"`, cập nhật `timestamp` và trừ 1 tồn kho.
