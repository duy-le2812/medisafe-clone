# PROJECT RISK REGISTER

**Project:** MediSafe — Medication Reminder & Adherence Management System  
**Version:** 1.0.0  
**Date:** 2026-08-04  

---

## 1. Risk Matrix Overview

| Risk ID | Risk Description | Category | Probability | Impact | Severity | Mitigation Strategy | Owner | Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **RISK-001** | **Timezone Misalignment:** DB stores UTC timestamps while `time_to_take` is stored as naive `HH:MM` strings, causing dose date mismatches in UTC+7. | Technical / Data | Medium | High | **HIGH** | Normalize all timestamps to UTC in database, perform timezone offsets explicitly at API layer, and pass client timezone header. | Dev Team | Active |
| **RISK-002** | **Inaccurate Adherence Metrics:** Compliance rate shows 100% when user only logs 1 dose and ignores remaining scheduled doses. | Business Logic | High | High | **CRITICAL** | Refactor compliance algorithm to calculate `Expected Doses` based on active schedules and date range instead of total logged doses. | Dev Team | Active |
| **RISK-003** | **Unrecorded Missed Doses:** System fails to flag missed medications automatically, leaving intake history incomplete. | Functionality | High | High | **HIGH** | Implement background evaluation service (or runtime checker) to flag overdue doses as `Missed`. | Dev Team | Active |
| **RISK-004** | **Incomplete UI CRUD Controls:** Backend APIs exist for Edit Medication and Delete Schedule, but UI buttons are absent in Frontend. | UI/UX | High | Medium | **MEDIUM** | Add modal dialogs and action buttons in React Dashboard component during TASK 02. | Frontend | Active |
| **RISK-005** | **Race Condition on Stock Deduction:** Concurrent requests logging `Taken` could deduct stock below zero or cause DB lock timeouts. | Database Integrity | Low | High | **MEDIUM** | Utilized SQLAlchemy `with_for_update()` lock and DB `CheckConstraint("stock >= 0")`. | Backend | Mitigated |
| **RISK-006** | **JWT Secret Key Leakage / Misconfiguration:** Missing or default secret key in production environment compromised tokens. | Security | Low | Critical | **HIGH** | Enforced strict check on application startup (`app/auth.py`) throwing `RuntimeError` if `SECRET_KEY` is not present in `.env`. | Backend | Mitigated |
| **RISK-007** | **Lack of Frontend Automated Tests:** Changes in React components may break login or dashboard interactions undetected. | Quality Assurance | Medium | Medium | **MEDIUM** | Introduce Vitest / React Testing Library for core frontend component testing in future sprints. | QA | Open |

---

## 2. Risk Mitigation & Response Workflow

```mermaid
graph TD
    Identify[Identify Project Risk] --> Assess[Assess Probability & Impact]
    Assess --> Categorize{Severity}
    Categorize -->|CRITICAL / HIGH| Immediate[Prioritize in Next Immediate Sprint]
    Categorize -->|MEDIUM / LOW| Monitor[Log in Risk Register & Monitor]
    Immediate --> Implement[Implement Mitigation Action]
    Implement --> Verify[Verify Fix with Automated Unit Tests]
```
