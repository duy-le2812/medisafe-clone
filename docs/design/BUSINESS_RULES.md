# SYSTEM BUSINESS RULES SPECIFICATION (REVISED & FINALIZED)

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.2.0  
**Date:** 2026-08-04  
**Status:** Design Baseline (Post Alignment Review)  

---

# 1. Dose Identity & Occurrence Rules (`BR-ID`)

* **BR-ID-01 (Dose Occurrence Identity):** Mỗi ca uống thuốc cụ thể được định danh duy nhất bởi cặp giá trị:
  $$\text{Dose Identity} = (\text{schedule\_id}, \text{scheduled\_date})$$
* **BR-ID-02 (Single Record Per Occurrence):** Mỗi cặp $(\text{schedule\_id}, \text{scheduled\_date})$ chỉ được có duy nhất 1 bản ghi `IntakeLog` trong cơ sở dữ liệu. Mọi thao tác thay đổi trạng thái đều là hành vi `UPDATE` trên bản ghi này, tuyệt đối không tạo bản ghi trùng lặp (duplicate record).

---

# 2. Date Range & Active Prescription Rules (`BR-DR`)

* **BR-DR-01 (Valid Date Boundary):** Thông tin thuốc `Medication` phải thỏa mãn: $\text{start\_date} \le \text{end\_date}$.
* **BR-DR-02 (Inclusive End Date):** Ngày kết thúc `end_date` được tính bao gồm (inclusive). Ca uống thuốc active nếu $\text{start\_date} \le \text{scheduled\_date} \le \text{end\_date}$.
* **BR-DR-03 (Active Schedule Projection):** Hệ thống chỉ chiếu (project) các ca uống thuốc kỳ vọng (`ScheduledDose`) cho các ngày nằm trong khoảng Active Period của thuốc.

---

# 3. Taken Dose & Stock Deduction Rules (`BR-TK`)

* **BR-TK-01 (Stock Traceability Scope):** Quản lý tồn kho (`stock`) là yêu cầu chức năng chính thức thuộc phạm vi SRS (`FR-003`, `FR-009`).
* **BR-TK-02 (Stock Availability Check):** Không cho phép chuyển trạng thái ca uống sang `Taken` nếu $stock < 1.0$. Backend trả về HTTP 400 Bad Request: `"Số lượng thuốc trong kho không đủ (đã hết)."`.
* **BR-TK-03 (Automatic Stock Decrement):** Khi chuyển trạng thái sang `Taken`, tồn kho của thuốc giảm đi 1.0: $stock_{\text{new}} = \max(0.0, stock_{\text{old}} - 1.0)$.
* **BR-TK-04 (Atomic Transaction):** Thao tác trừ tồn kho và ghi log phải dùng Database Transaction khóa hàng (`with_for_update()`).

---

# 4. Missed Dose & Exclusions Rules (`BR-MS`)

* **BR-MS-01 (Grace Period Threshold):** Mốc thời gian Grace Period cố định là **60 phút** kể từ giờ quy định `time_to_take`.
* **BR-MS-02 (Explicit Terminal Exclusion - Explicit Filter):** Tiến trình Missed Scheduler **BẮT BUỘC BỎ QUA (EXPLICITLY IGNORE)** tất cả các ca uống thuốc $(\text{schedule\_id}, \text{scheduled\_date})$ đã có bản ghi `IntakeLog` ở các trạng thái kết thúc:
  * `TAKEN`
  * `SKIPPED`
  * `MISSED`
* **BR-MS-03 (Automatic Missed Conversion):** Khi thời gian hiện tại $\ge \text{time\_to\_take} + 60\text{ minutes}$, đối với các ca uống chưa có log (`PENDING`) hoặc đang ở trạng thái `SNOOZED`, Missed Scheduler tự động ghi/cập nhật status thành `MISSED`.
* **BR-MS-04 (Late Intake Update Rule):** Người dùng được phép "Uống bù" cho ca `MISSED` trong cùng ngày. Khi đó, hệ thống **UPDATE bản ghi `intake_log` hiện có** từ `MISSED` sang `TAKEN`, cập nhật `timestamp` và trừ 1 tồn kho theo `BR-TK-03`.

---

# 5. Fixed Grace Period Snooze Rules (`BR-SS`)

* **BR-SS-01 (Skip Rule):** Trạng thái `Skipped` ghi nhận người dùng chủ động bỏ qua ca uống. Không trừ tồn kho.
* **BR-SS-02 (Fixed Grace Period Snooze Behavior):** 
  * Trạng thái `SNOOZED` ghi nhận người dùng tạm hoãn ca uống thuốc trong khung giờ cho phép.
  * **Hệ thống áp dụng Fixed 60-minute Grace Period dựa trên `time_to_take`. KHÔNG CẦN lưu cột `snooze_until` phức tạp trong Database.**
* **BR-SS-03 (Snooze Expiration to Missed):** Trạng thái `SNOOZED` cho phép người dùng bấm `Taken` hoặc `Skipped` cho đến hết khung giờ 60 phút kể từ `time_to_take`. Khi quá 60 phút, Missed Scheduler tự động chuyển `SNOOZED` sang `MISSED` theo quy tắc `BR-MS-03`.

---

# 6. Harmonized Adherence Calculation Rules (`BR-AD`)

* **BR-AD-01 (Adherence Formula):** Tỷ lệ tuân thủ (%) trong khoảng thời gian được tính theo công thức:
  $$\text{Adherence \%} = \frac{\text{Total TAKEN Doses in Period}}{\text{Total EXPECTED Doses in Period}} \times 100$$
* **BR-AD-02 (Expected Doses Denominator Composition):**  
  Tổng số liều dự kiến ($\text{Expected Doses}$) cho các mốc thời gian đã đóng/đã qua bao gồm:
  $$\text{Expected Doses} = \text{TAKEN} + \text{SKIPPED} + \text{MISSED}$$
* **BR-AD-03 (Treatment of SNOOZED & PENDING):**  
  * Đối với ngày hiện tại (đang diễn ra): Các ca uống đang ở trạng thái `PENDING` hoặc `SNOOZED` (trong khung 60 phút Grace Period) **chưa tính vào mẫu số Denominator**.
  * Khi quá 60 phút Grace Period, `SNOOZED` tự động chuyển thành `MISSED` và lúc này mới được cộng vào Denominator.
* **BR-AD-04 (Zero Expected Fallback):** Nếu $\text{Expected Doses} = 0$, trả về $0.0\%$.

---

# 7. Data Integrity & Duplicate Prevention Rules (`BR-DI`)

* **BR-DI-01 (Single Log Per Schedule Per Date):** Một `Schedule` chỉ được phép có duy nhất 1 bản ghi `IntakeLog` chính thức cho mỗi ngày lịch (`YYYY-MM-DD`).
* **BR-DI-02 (Strict User Isolation):** Mọi câu lệnh truy vấn dữ liệu (SELECT, UPDATE, DELETE) bắt buộc phải lọc theo `user_id == current_user.id` từ JWT Token.
* **BR-DI-03 (Cascading Deletion):** Xóa `User` hoặc `Medication` phải tự động xóa tất cả `Schedules` và `IntakeLogs` phụ thuộc qua FK `ON DELETE CASCADE`.
