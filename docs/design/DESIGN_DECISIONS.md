# ARCHITECTURAL & BUSINESS DESIGN DECISIONS LOG (REVISED & FINALIZED)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.2.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Alignment Review)  

---

## Decision Log Summary Table

| Decision ID | Topic / Issue | Options Evaluated | Chosen Decision | Rationale | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **DD-001** | **Separation of Domain Entities** | Option 1: Merge Schedule & Log into Medication.<br/>Option 2: Separate Medication, Schedule, ScheduledDose, and IntakeLog. | **Option 2: Separate Entities** | Đảm bảo nguyên lý Single Responsibility. `ScheduledDose` là derived projected entity, `IntakeLog` là persistent record. | **APPROVED** |
| **DD-002** | **Representation of `timesPerDay`** | Option A: Calculated dynamically (`COUNT(schedules)`).<br/>Option B: Explicit stored field `Medication.timesPerDay`. | **Option A: Derived Count** | Tránh dư thừa dữ liệu (redundancy) và loại bỏ rủi ro không nhất quán dữ liệu giữa DB và logic. | **APPROVED** |
| **DD-003** | **Date Range Inclusivity** | Option A: `end_date` Exclusive.<br/>Option B: `end_date` Inclusive. | **Option B: Inclusive End Date** | Phù hợp với tư duy thực tế của bệnh nhân: Đơn thuốc uống từ ngày 01 đến 05 bao gồm cả ngày 05. | **APPROVED** |
| **DD-004** | **Fixed Grace Period Snooze Behavior** | Option A: Explicit `snooze_until` DB column.<br/>Option B: Fixed 60-minute Grace Period based on `time_to_take` without extra DB column. | **Option B: Fixed 60m Grace Period** | Đơn giản hóa kiến trúc DB, không cần lưu cột `snooze_until`. Trạng thái `SNOOZED` tuân theo mốc 60 phút Grace Period kể từ `time_to_take`. | **APPROVED** |
| **DD-005** | **Adherence Denominator Formula** | Option A: Logged entries only (`Taken/Total Logs`).<br/>Option B: Expected Doses in period (`Taken/Expected`). | **Option B: Expected Doses** | Khắc phục lỗ hổng thuật toán cũ, đảm bảo tính tuân thủ phản ánh trung thực kết quả y tế. `Expected = Taken + Skipped + Missed`. | **APPROVED** |
| **DD-006** | **Dose State Transitions** | Option A: Allow arbitrary state edits.<br/>Option B: Enforce State Machine with Late Intake exception. | **Option B: State Machine Enforcing** | Ngăn chặn gian lận/sai lệch tồn kho, chỉ mở ngoại lệ `MISSED -> TAKEN` cho phép uống bù. | **APPROVED** |
| **DD-007** | **Client Token Persistence** | Option A: In-memory state only.<br/>Option B: Browser `localStorage`. | **Option B: LocalStorage Persistence** | Giữ trạng thái đăng nhập cho SPA Client qua các lần refresh trang. | **APPROVED** |
| **DD-008** | **Timezone Standardization** | Option A: Store Local Time in DB.<br/>Option B: Store UTC ISO Strings in DB, format Local Time at Client. | **Option B: UTC Storage + Client Format** | Đảm bảo tính di động, nhất quán dữ liệu lịch sử và chống chênh lệch mốc ngày khi chạy server ở các múi giờ khác nhau. | **APPROVED** |
| **DD-009** | **Dose Identity & Single Log Update** | Option A: Append new log row on every action.<br/>Option B: Unique Constraint `(schedule_id, scheduled_date)` and UPDATE existing log. | **Option B: Unique Identity & Update** | Ngăn chặn tạo log trùng lặp cho cùng một ca uống thuốc. Thao tác uống bù `MISSED -> TAKEN` thực hiện UPDATE bản ghi hiện có. | **APPROVED** |
| **DD-010** | **Stock Management Scope Traceability** | Option A: Exclude Stock.<br/>Option B: Retain Stock as explicit SRS requirement (`FR-003`, `FR-009`). | **Option B: Retain Stock Scope** | Stock là yêu cầu chính thức có trong SRS và source code hiện tại, theo dõi tồn kho thuốc để cảnh báo hết thuốc khi uống. | **APPROVED** |
| **DD-011** | **Missed Scheduler Terminal Exclusions** | Option A: Query all rows indiscriminately.<br/>Option B: Explicitly filter out `TAKEN`, `SKIPPED`, `MISSED`. | **Option B: Explicit Terminal Filter** | Đảm bảo Missed Scheduler không bao giờ ghi đè hoặc thay đổi các ca uống thuốc đã kết thúc thành công hoặc đã xử lý. | **APPROVED** |
