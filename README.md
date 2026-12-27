# Student Grievance and Complaint Management System

**DBMS Mini Project (`1BCS303`) — Dept. of CSE, BMSIT&M (VTU)**

A database-driven web application built with **HTML, CSS, Bootstrap 5, Python Flask**, and **MySQL 8.0 / SQLite**.

## Key Features
- **3NF Relational Database (9 Tables):** `Department`, `Student`, `Category`, `Staff`, `Complaint`, `Assignment`, `Resolution`, `Feedback`, and `Complaint_Support`.
- **100 Registered Students in Admin Login:** Browse, search, and filter all 100 students (20 per department across CSE, ISE, ECE, ME, Civil) at `/admin/students`.
- **Ticket Support & 70% Closure Verification Rule:** Students raise tickets and like/support campus tickets. Once staff resolves a ticket, it **cannot be closed** until at least **70%** of the students who liked it click **Agree Resolved** (enforced in both Flask and the database trigger `trg_prevent_premature_close`).
- **Documentation & Diagrams:** See `docs/FILE_STRUCTURE.md`, `docs/ER_DIAGRAM.md`, and `docs/er_diagram.svg`.

## Quick Start (SQLite — Works Out of the Box)
```powershell
cd C:\Users\chait\.gemini\antigravity\scratch\student-grievance-system
python init_db.py
python app.py
```
Open `http://127.0.0.1:5000`.

## Demo Login Credentials
| Role | Email or USN / Code | Password | Notes |
|---|---|---|---|
| **Student (Primary)** | `1BY25CS079` / `chaitanya.1by25cs079@bmsit.in` | `Student@123` | **Chaitanya Thakur** — Ticket `#2` is Resolved at 6/10 (60%); click **Agree Resolved** to unlock 70% closure |
| **Staff** | `vikram.shetty@bmsit.in` / `EMP002` | `Staff@123` | Prof. Vikram Shetty — Ticket `#7` assigned |
| **Admin** | `admin@bmsit.in` / `EMP001` | `Admin@123` | View all 100 students (`/admin/students`), allocate staff, enforce 70% ticket closure, run SQL reports |

## Inspect the Database & Run Tests
```powershell
python inspect_db.py                   # View all 9 tables, row counts, indexes & triggers
python inspect_db.py Student           # View all 100 students
python -m unittest discover -s tests -v
```
