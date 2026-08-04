# SYSTEM CONTEXT SPECIFICATION

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.0.0  
**Date:** 2026-08-04  
**Status:** Design Baseline  

---

## 1. System Overview

MediSafe là một hệ thống ứng dụng web hai tầng (Two-Tier Web Application: React SPA Client & FastAPI RESTful Server) phục vụ việc quản lý thuốc cá nhân, nhắc nhở uống thuốc và theo dõi tỷ lệ tuân thủ điều trị của người dùng.

---

## 2. System Context Diagram

```mermaid
graph TD
    subgraph Users ["User Layer"]
        Patient["ACT-001: Patient / Personal User"]
    end

    subgraph SystemBoundary ["MediSafe Application System Boundary"]
        subgraph ClientLayer ["Frontend Layer (Browser)"]
            ReactApp["React 19 SPA (Vite 6)<br/>- AuthContext<br/>- Dashboard Views<br/>- Axios Client"]
            LocalStorage["Browser LocalStorage<br/>(JWT Token Storage)"]
        end

        subgraph ServerLayer ["Backend Layer (Application Server)"]
            FastAPI["FastAPI App (Python 3.11+)<br/>- OAuth2 Auth Service<br/>- Medication Service<br/>- Schedule Service<br/>- Intake Log Service<br/>- Compliance Analytics Service"]
        end

        subgraph PersistenceLayer ["Data Storage Layer"]
            RelationalDB[("SQLAlchemy ORM<br/>SQLite / PostgreSQL")]
        end
    end

    subgraph ExternalServices ["External Resources / Assets"]
        GoogleFonts["Google Fonts CDN<br/>(Inter Font)"]
    end

    %% Interactions
    Patient -->|Interacts via Browser UI| ReactApp
    ReactApp -->|Read / Write JWT| LocalStorage
    ReactApp -->|HTTPS REST API Requests| FastAPI
    FastAPI -->|SQL Queries / ORM Operations| RelationalDB
    ReactApp -.->|Fetch Stylesheets| GoogleFonts
```

---

## 3. Subsystem Boundaries & Responsibilities

### 3.1 Frontend Layer (Client-Side)
* **Tech Stack:** React 19, Vite 6, TailwindCSS, Lucide Icons, React Hot Toast, Axios.
* **Responsibilities:**
  * Render giao diện tương tác người dùng (Login, Register, Dashboard, Forms).
  * Quản lý phiên làm việc client-side qua `AuthContext` và `localStorage`.
  * Gửi HTTP REST requests đính kèm JWT Bearer Token qua Axios Interceptors.
  * Format và chuyển đổi thời gian từ UTC ISO String sang giờ địa phương (`UTC+7`).

### 3.2 Backend Layer (Server-Side)
* **Tech Stack:** FastAPI, Python 3.11+, Pydantic v2, PyJWT, Passlib (Bcrypt).
* **Responsibilities:**
  * Cung cấp các RESTful API endpoints an toàn cho Client.
  * Kiểm tra tính hợp lệ của dữ liệu đầu vào (Validation & Schema Enforcing).
  * Thực thi các Quy tắc nghiệp vụ (Business Rules), tính toán tồn kho và tỷ lệ tuân thủ.
  * Mã hóa mật khẩu, tạo/xác thực JWT Token và thực thi phân quyền (User Isolation).

### 3.3 Persistence Layer (Database)
* **Tech Stack:** SQLAlchemy ORM, SQLite (`medisafe.db`) hoặc PostgreSQL.
* **Responsibilities:**
  * Lưu trữ dữ liệu quan hệ cho các bảng `users`, `medications`, `schedules`, `intake_logs`.
  * Đảm bảo tính toàn vẹn dữ liệu qua Foreign Key constraints (`ON DELETE CASCADE`) và Check constraints (`stock >= 0`).

---

## 4. System External Interfaces

| Interface Name | Protocol | Data Format | Description |
| :--- | :--- | :--- | :--- |
| **REST API Interface** | HTTP / HTTPS | JSON | Giao tiếp hai chiều giữa React Frontend và FastAPI Backend. |
| **Auth Bearer Header** | HTTP Header | Text (`Bearer <JWT>`) | Truyền token xác thực cho các protected endpoints. |
| **Database Interface** | DBAPI / SQLAlchemy | Binary / SQL | Giao tiếp giữa Backend FastAPI và SQLite/PostgreSQL Database. |
