# SOFTWARE REQUIREMENTS SPECIFICATION (SRS)
## Project: MediSafe — Medication Reminder & Adherence Management System

**Document Version:** 1.0.0  
**Date:** 2026-08-04  
**Status:** Official Baseline (Post-Audit)  

---

# 1. Introduction

## 1.1 Purpose
Tài liệu Software Requirements Specification (SRS) này xác định các yêu cầu chức năng (Functional Requirements), yêu cầu phi chức năng (Non-Functional Requirements), quy tắc nghiệp vụ (Business Rules), phạm vi hệ thống (Scope) và các ràng buộc kỹ thuật cho dự án **MediSafe — Medication Reminder & Adherence Management System**. Tài liệu này đóng vai trò làm **baseline chính thức** cho tất cả các hoạt động phát triển, kiểm thử và nghiệm thu trong các task tiếp theo.

## 1.2 Scope
MediSafe là một hệ thống web application giúp người dùng cá nhân quản lý danh mục thuốc, thiết lập lịch uống thuốc, ghi nhận lịch sử uống thuốc và theo dõi tỷ lệ tuân thủ điều trị trong khoảng thời gian xác định.

## 1.3 Intended Audience
* **Giảng viên & Người đánh giá môn Công nghệ phần mềm:** Đánh giá quy trình kỹ nghệ phần mềm, tính trung thực trong audit và khả năng quản lý yêu cầu.
* **Nhóm phát triển (Developers):** Sử dụng làm tài liệu hướng dẫn triển khai tính năng và refactoring.
* **Kiểm thử viên (QA / Testers):** Sử dụng làm căn cứ thiết kế Test Cases và Acceptance Criteria.

## 1.4 Definitions and Acronyms
* **SRS:** Software Requirements Specification.
* **JWT:** JSON Web Token (Cơ chế xác thực stateless).
* **Adherence Rate:** Tỷ lệ tuân thủ uống thuốc (Tính theo phần trăm liều đã uống / tổng liều dự kiến).
* **Intake Log:** Nhật ký ghi nhận một hành động uống thuốc (Taken, Skipped, Snoozed, Missed).
* **ORM:** Object-Relational Mapping (SQLAlchemy).

---

# 2. Overall Description

## 2.1 Product Perspective
MediSafe được thiết kế theo kiến trúc **Client-Server (RESTful Web Application)**:
* **Frontend:** React 19 + Vite 6 Single Page Application (SPA), styled với TailwindCSS.
* **Backend:** FastAPI (Python 3.11+), xử lý business logic, authentication và data access layer.
* **Database Layer:** SQLAlchemy ORM hỗ trợ SQLite (Local development/testing) và PostgreSQL (Production-ready).

## 2.2 Product Functions
1. **Quản lý tài khoản (User Management):** Đăng ký, Đăng nhập (JWT), Bảo vệ phiên làm việc.
2. **Quản lý danh mục thuốc (Medication Management):** Thêm, xem, sửa, xóa thông tin thuốc và quản lý tồn kho.
3. **Thiết lập lịch uống thuốc (Schedule Management):** Cài đặt giờ uống thuốc, tần suất và liên kết với từng loại thuốc.
4. **Ghi nhận & Theo dõi uống thuốc (Intake Tracking):** Ghi nhận trạng thái Đã uống (Taken), Bỏ qua (Skipped), Hoãn (Snoozed) và Tự động xác định Quên uống (Missed).
5. **Báo cáo & Thống kê tuân thủ (Adherence Analytics):** Tính toán chính xác tỷ lệ tuân thủ dựa trên số liều dự kiến và số liều thực tế đã uống trong 7 ngày hoặc theo khoảng thời gian tùy chọn.

## 2.3 User Classes
* **Standard Patient / Personal User:** Người dùng cá nhân cần quản lý lịch uống thuốc daily của bản thân hoặc người thân.
* **Admin (Future Consideration):** Quản trị viên hệ thống (Hiện tại schema DB đã có cột `role` nhưng chưa phát triển UI admin).

## 2.4 Operating Environment
* **Web Browsers:** Chrome/Edge v100+, Firefox v100+, Safari v15+ (Desktop & Mobile viewports).
* **Backend Runtime:** Python 3.11+ trên OS Windows/Linux/macOS.
* **Database Environment:** SQLite 3.x hoặc PostgreSQL 14+.

## 2.5 Constraints
* **Khuôn khổ môn học:** Toàn bộ hệ thống phải chạy ổn định ở môi trường local mà không bắt buộc phụ thuộc vào dịch vụ đám mây có trả phí.
* **Kiến trúc dữ liệu:** Phải tách biệt rõ ràng giữa User Context (Data Isolation) — dữ liệu của người dùng nào chỉ người dùng đó được phép truy vấn/thao tác.

## 2.6 Assumptions and Dependencies
* Giả định người dùng sử dụng thiết bị có kết nối mạng ổn định với server FastAPI.
* Phụ thuộc vào trình duyệt hỗ trợ HTML5 Web Storage API (cho lưu trữ JWT Token) và Flexbox/Grid CSS.

---

# 3. Functional Requirements

### FR-001 — User Registration
* **Description:** Hệ thống cho phép người dùng đăng ký tài khoản mới bằng Username, Email và Password.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Username từ 3 đến 100 ký tự, không trùng lặp.
  2. Email đúng định dạng regex `^[\w\.-]+@[\w\.-]+\.\w+$`, không trùng lặp.
  3. Mật khẩu tối thiểu 6 ký tự.
  4. Mật khẩu phải được hash bằng bcrypt trước khi lưu database.
* **Current Status:** **IMPLEMENTED**

### FR-002 — User Authentication (Login / Logout)
* **Description:** Hệ thống cho phép người dùng đăng nhập bằng Username hoặc Email kèm Password để nhận JWT Access Token.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Đăng nhập thành công trả về JWT Token (Expire: 24h).
  2. Token được lưu trữ an toàn phía client và tự động đính kèm trong HTTP Header `Authorization: Bearer <token>`.
  3. Đăng xuất xóa token và chuyển hướng người dùng về màn hình Login.
* **Current Status:** **IMPLEMENTED**

### FR-003 — Add Medication
* **Description:** Người dùng có thể tạo một loại thuốc mới trong danh mục cá nhân.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Nhập Tên thuốc (`name`), Dạng bào chế (`form`), Liều lượng (`dosage`), Số lượng tồn kho (`stock`).
  2. Tồn kho phải là số thực không âm (`stock >= 0`).
  3. Thuốc tạo ra được gán mặc định cho `user_id` của người dùng đang đăng nhập.
* **Current Status:** **IMPLEMENTED**

### FR-004 — Edit Medication
* **Description:** Người dùng có thể chỉnh sửa thông tin thuốc đã tạo (tên, dạng, liều lượng, số lượng tồn kho).
* **Priority:** Should Have
* **Acceptance Criteria:**
  1. Hệ thống cung cấp nút Sửa trên giao diện UI Dashboard.
  2. Cho phép cập nhật từng trường hoặc tất cả các trường.
  3. Kiểm tra tính hợp lệ của dữ liệu trước khi lưu backend (`PUT /api/medications/{id}`).
* **Current Status:** **PARTIALLY IMPLEMENTED** *(Backend API hoạt động, UI Frontend thiếu nút Sửa)*

### FR-005 — Delete Medication
* **Description:** Người dùng có thể xóa một loại thuốc khỏi danh mục.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Hiển thị xác nhận trước khi xóa.
  2. Xóa thành công thuốc và tự động xóa các Lịch uống (Schedule) liên quan thông qua CASCADE delete.
* **Current Status:** **IMPLEMENTED**

### FR-006 — Create Medication Schedule
* **Description:** Người dùng có thể tạo lịch uống thuốc cho một loại thuốc cụ thể.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Chọn thuốc từ danh sách thuốc khả dụng của người dùng.
  2. Nhập tần suất (`frequency`) và giờ uống (`time_to_take` định dạng `HH:MM`).
  3. Backend validate định dạng giờ bằng regex `^([01]\d|2[0-3]):([0-5]\d)$`.
* **Current Status:** **IMPLEMENTED**

### FR-007 — Edit & Delete Schedule
* **Description:** Cho phép người dùng chỉnh sửa hoặc xóa lịch uống thuốc đã thiết lập trên giao diện UI.
* **Priority:** Should Have
* **Acceptance Criteria:**
  1. UI hiển thị các thao tác Chỉnh sửa / Xóa cho từng mục lịch uống.
  2. Xóa lịch uống không xóa thông tin thuốc gốc nhưng xóa lịch sử nhắc nhở tương ứng nếu cần.
* **Current Status:** **PARTIALLY IMPLEMENTED** *(Backend API đầy đủ `PUT/DELETE`, UI Frontend thiếu nút thao tác)*

### FR-008 — Medication Date Range (Start & End Date)
* **Description:** Đặt ngày bắt đầu (`start_date`) và ngày kết thúc (`end_date`) cho một đợt điều trị/uống thuốc.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Schema DB & API hỗ trợ `start_date` và `end_date`.
  2. Lịch uống chỉ xuất hiện và active trong khoảng thời gian từ `start_date` đến `end_date`.
  3. Ngoài khoảng thời gian trên, liều thuốc không được tính vào lịch uống daily.
* **Current Status:** **NOT IMPLEMENTED**

### FR-009 — Log Medication Intake (Taken / Skipped / Snoozed)
* **Description:** Ghi nhận trạng thái uống thuốc thực tế theo lịch uống.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Người dùng bấm chọn Đã uống (`Taken`), Bỏ qua (`Skipped`), hoặc Hoãn (`Snoozed`).
  2. Khi chọn `Taken`, số lượng tồn kho (`stock`) của thuốc tương ứng tự động giảm 1 unit.
  3. Nếu `stock < 1`, backend từ chối ghi nhận `Taken` và trả về lỗi 400 Bad Request.
* **Current Status:** **IMPLEMENTED**

### FR-010 — Automatic Missed Dose Detection
* **Description:** Hệ thống tự động xác định các liều thuốc bị bỏ lỡ khi quá giờ quy định mà người dùng chưa ghi nhận.
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Thêm trạng thái `Missed` vào enum trạng thái liều.
  2. Logic tự động so sánh giờ hiện tại với `time_to_take` của lịch uống trong ngày.
  3. Nếu quá khung giờ cho phép (ví dụ: quá 2 tiếng) mà không có log `Taken`, hệ thống tự động ghi nhận hoặc đánh dấu trạng thái `Missed`.
* **Current Status:** **NOT IMPLEMENTED**

### FR-011 — Accurate Compliance Calculation
* **Description:** Tính toán tỷ lệ tuân thủ điều trị chính xác dựa trên số liều dự kiến (Expected Doses).
* **Priority:** Must Have
* **Acceptance Criteria:**
  1. Tỷ lệ tuân thủ (\%) = (Số liều đã uống `Taken` / Tổng số liều dự kiến trong khoảng thời gian) * 100.
  2. Tổng số liều dự kiến phải bao gồm ca liều đã uống, liều bỏ qua, liều tạm hoãn và liều quên (`Taken + Skipped + Snoozed + Missed`).
  3. Xử lý chính xác trường hợp chưa có dữ liệu (trả về 0% thay vì lỗi division by zero).
* **Current Status:** **PARTIALLY IMPLEMENTED** *(Hiện tại backend chỉ tính trên tổng số log đã tạo thủ công, gây sai lệch nghiêm trọng)*

---

# 4. Non-Functional Requirements

### NFR-001 — Performance
* Thời gian phản hồi của API backend phải $< 200\text{ ms}$ cho các tác vụ CRUD thông thường.
* Giao diện React Frontend tải trang lần đầu (First Contentful Paint) $< 1.5\text{s}$ trên kết nối local.

### NFR-002 — Usability & Responsive Design
* Giao diện tương thích hoàn toàn trên cả hai chuẩn màn hình: Desktop ($1920\times1080$) và Mobile ($375\times812$).
* Hiển thị thông báo toast (success/error) rõ ràng cho mọi thao tác người dùng.

### NFR-003 — Reliability & Data Integrity
* Sử dụng Foreign Key Constraints với `ON DELETE CASCADE` đảm bảo không để lại dữ liệu mồ côi (orphaned records) khi xóa User hoặc Medication.
* Đảm bảo tính nhất quán của giao dịch (Database Transaction) khi vừa ghi nhận log vừa trừ tồn kho.

### NFR-004 — Maintainability & Code Quality
* Mã nguồn tuân thủ tiêu chuẩn PEP 8 (Python) và ESLint/Oxlint (React JavaScript).
* Tách biệt rõ ràng các tầng: Router (Presentation) $\rightarrow$ Service/Logic $\rightarrow$ Model/ORM (Data Access).

### NFR-005 — Security & Privacy
* Mật khẩu không bao giờ được lưu dưới dạng plain-text.
* JWT Secret Key phải được load từ biến môi trường (`.env`). Không hardcode secret keys.
* Tất cả API riêng tư phải thực thi kiểm tra `user_id` để ngăn chặn lỗi lộ dữ liệu giữa các tài khoản (IDOR vulnerability).

### NFR-006 — Timezone Handling
* Mọi dữ liệu thời gian lưu DB dưới dạng UTC (`TIMESTAMP WITH TIME ZONE`).
* Frontend chịu trách nhiệm format và hiển thị theo giờ địa phương của client (UTC+7 đối với Việt Nam).

---

# 5. Business Rules

* **BR-001:** Mỗi loại thuốc phải thuộc sở hữu của duy nhất 1 người dùng.
* **BR-002:** Không thể ghi nhận trạng thái `Taken` cho một liều thuốc nếu số lượng tồn kho (`stock`) của thuốc đó $< 1$.
* **BR-003:** Định dạng thời gian uống thuốc phải tuân thủ chuẩn 24-hour `HH:MM` (từ `00:00` đến `23:59`).
* **BR-004:** Số liều dự kiến trong khoảng thời gian phải được tính toán dựa trên ngày active của thuốc (`start_date` đến `end_date`) và tần suất được thiết lập. *(OPEN DECISION: Cần làm rõ quy tắc tính toán chi tiết cho tần suất dạng chuỗi tuỳ ý)*.
* **BR-005:** Khi một thuốc bị xóa, toàn bộ Lịch uống (Schedules) và Nhật ký (Intake Logs) liên quan phải tự động bị xóa để đảm bảo toàn vẹn dữ liệu.

---

# 6. Scope Boundaries

## 6.1 In-Scope (Phạm vi dự án môn học)
* Hệ thống Web Application quản lý uống thuốc cá nhân (React SPA + FastAPI).
* Đăng ký, đăng nhập và xác thực bằng JWT Token.
* Quản lý danh mục thuốc (CRUD) và số lượng tồn kho.
* Quản lý lịch uống thuốc daily và thời gian nhắc nhở.
* Ghi nhận trạng thái uống thuốc (Taken, Skipped, Snoozed, Missed).
* Thống kê tỷ lệ tuân thủ điều trị theo thuật toán chuẩn.
* Lưu trữ dữ liệu cơ sở dữ liệu quan hệ (SQLite / PostgreSQL).
* Automated unit test suite cho backend (Pytest) và CI Pipeline (GitHub Actions).

## 6.2 Out-of-Scope (KHÔNG THỰC HIỆN trong dự án này)
* Tích hợp thanh toán trực tuyến hoặc mua thuốc qua nhà thuốc.
* Tư vấn bác sĩ trực tuyến hoặc chẩn đoán y khoa tự động.
* Đọc và xác thực đơn thuốc bằng AI/OCR.
* Tích hợp hệ thống hồ sơ bệnh án bệnh viện (HIS/EMR).
* Gửi SMS/Cuộc gọi Gateway trả phí (chỉ hỗ trợ thông báo in-app/browser notification).
* Kết nối thiết bị phần cứng hộp thuốc thông minh (IoT Smart Pillbox).

---

# 7. Traceability Matrix

| Requirement ID | Requirement Name | Current Implementation | Status | Assigned Future Task |
| :--- | :--- | :--- | :--- | :--- |
| **FR-001** | User Registration | `auth_routes.py:register` | **Implemented** | Maintenance |
| **FR-002** | User Login | `auth_routes.py:login`, `AuthContext.jsx` | **Implemented** | Maintenance |
| **FR-003** | Add Medication | `medication.py:create_medication` | **Implemented** | Maintenance |
| **FR-004** | Edit Medication | `medication.py:update_medication` | **Partial** | TASK 02 (UI Integration) |
| **FR-005** | Delete Medication | `medication.py:delete_medication` | **Implemented** | Maintenance |
| **FR-006** | Create Schedule | `schedule.py:create_schedule` | **Implemented** | Maintenance |
| **FR-007** | Edit/Delete Schedule | `schedule.py:update/delete` | **Partial** | TASK 02 (UI Integration) |
| **FR-008** | Date Range (Start/End) | None | **Not Implemented** | TASK 03 (Data Model & Logic) |
| **FR-009** | Log Intake (Taken/Skipped) | `log.py:create_intake_log` | **Implemented** | Maintenance |
| **FR-010** | Missed Dose Auto-detect | None | **Not Implemented** | TASK 04 (Scheduler & Auto-detect) |
| **FR-011** | Adherence Calculation | `stats.py:get_compliance_stats` | **Partial** | TASK 05 (Adherence Algorithm Fix) |

---

# 8. Gap Analysis

| Gap ID | Feature / Area | Identified Problem | Severity | Recommended Fix |
| :--- | :--- | :--- | :---: | :--- |
| **GAP-001** | Frontend UI | Thiếu các nút và modal để Chỉnh sửa thuốc, Chỉnh sửa lịch uống và Xóa lịch uống trên Dashboard | **HIGH** | Bổ sung các UI Modal và Action Buttons kết nối API sẵn có trong TASK 02. |
| **GAP-002** | Data Model | Thiếu trường `start_date` và `end_date` trong Medication/Schedule model | **HIGH** | Cập nhật SQLAlchemy Model, Pydantic Schemas và DB Migration trong TASK 03. |
| **GAP-003** | Business Logic | Tỷ lệ tuân thủ (Compliance Rate) chỉ tính trên log thủ công, bỏ qua liều chưa log | **CRITICAL** | Sửa công thức tính stats: `Expected Doses = Total Scheduled Doses in Date Range`. |
| **GAP-004** | Missed Doses | Chưa có cơ chế tự động chuyển trạng thái liều quá giờ sang `Missed` | **HIGH** | Bổ sung scheduler hoặc runtime evaluation logic cho missed doses trong TASK 04. |
| **GAP-005** | Timezone | Chuyển đổi giữa giờ UTC (DB) và `time_to_take` string (`HH:MM`) có thể lệch ngày tại UTC+7 | **MEDIUM** | Chuẩn hóa timezone handling trong Pydantic serializers và Frontend. |

---

# 9. Risk Register

| Risk ID | Risk Description | Probability | Impact | Severity | Mitigation Strategy |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **RISK-001** | **Chênh lệch Timezone (UTC vs Local):** Dữ liệu timestamp lưu UTC nhưng giờ uống thuốc `HH:MM` là giờ địa phương gây sai lệch báo cáo ngày. | Medium | High | **HIGH** | Thống nhất quy chuẩn lưu trữ UTC timestamp và thực hiện offset conversion rõ ràng ở Client Layer. |
| **RISK-002** | **Tính toán sai lệch Tỷ lệ tuân thủ:** Do người dùng không vào app log thuốc dẫn đến tỷ lệ hiển thị 100% ảo. | High | High | **CRITICAL** | Triển khai thuật toán tính Doses Expected dựa trên khoảng ngày và lịch uống thay vì chỉ đếm log. |
| **RISK-003** | **Trừ âm Tồn kho do Race Condition:** Hai request log `Taken` đồng thời có thể gây kho bị âm. | Low | Medium | **MEDIUM** | Đã áp dụng `with_for_update()` và CheckConstraint `stock >= 0` trong DB level. |
| **RISK-004** | **Lỗi bảo mật JWT Secret Key:** Khởi động server với key mặc định dễ đoán. | Low | High | **HIGH** | Backend đã có guard-clause ngắt ứng dụng ngay lập tức nếu thiếu `SECRET_KEY` trong `.env`. |
