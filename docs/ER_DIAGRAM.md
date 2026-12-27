# Entity-Relationship (ER) Diagram — 9-Table 3NF Schema

**Database:** `grievance_db` (Normalized up to Third Normal Form — 3NF)  
Includes the `Complaint_Support` junction entity enforcing student likes and the **70% resolution agreement rule** before closing a ticket.

```mermaid
erDiagram
    DEPARTMENT {
        int dept_id PK
        varchar dept_name UK
        varchar hod_name
        varchar building_block
    }

    STUDENT {
        int student_id PK
        varchar usn UK
        varchar name
        varchar email UK
        varchar password_hash
        varchar phone
        tinyint semester
        int dept_id FK
    }

    CATEGORY {
        int category_id PK
        varchar category_name UK
        varchar description
        enum priority_level
        int sla_hours
    }

    STAFF {
        int staff_id PK
        varchar employee_code UK
        varchar name
        varchar email UK
        varchar password_hash
        enum role
        varchar designation
        int dept_id FK
    }

    COMPLAINT {
        int complaint_id PK
        int student_id FK
        int category_id FK
        varchar title
        text description
        enum status
        datetime submitted_at
        datetime updated_at
    }

    ASSIGNMENT {
        int assignment_id PK
        int complaint_id FK
        int staff_id FK
        int assigned_by FK
        datetime assigned_at
        varchar remarks
    }

    RESOLUTION {
        int resolution_id PK
        int complaint_id FK,UK
        int staff_id FK
        text resolution_notes
        datetime resolved_at
    }

    FEEDBACK {
        int feedback_id PK
        int complaint_id FK,UK
        int student_id FK
        tinyint rating
        text comments
        datetime submitted_at
    }

    COMPLAINT_SUPPORT {
        int support_id PK
        int complaint_id FK
        int student_id FK
        datetime liked_at
        tinyint confirmed_resolved
        datetime confirmed_at
    }

    DEPARTMENT ||--o{ STUDENT : "enrolls (1:N)"
    DEPARTMENT ||--o{ STAFF : "employs (1:N)"
    STUDENT ||--o{ COMPLAINT : "raises (1:N)"
    CATEGORY ||--o{ COMPLAINT : "classifies (1:N)"
    COMPLAINT ||--o{ ASSIGNMENT : "allocated_via (1:N)"
    STAFF ||--o{ ASSIGNMENT : "handles / assigns (1:N)"
    COMPLAINT ||--o| RESOLUTION : "resolved_by (1:1)"
    STAFF ||--o{ RESOLUTION : "records (1:N)"
    COMPLAINT ||--o| FEEDBACK : "receives (1:1)"
    STUDENT ||--o{ FEEDBACK : "submits (1:N)"
    COMPLAINT ||--o{ COMPLAINT_SUPPORT : "supported_by (1:N)"
    STUDENT ||--o{ COMPLAINT_SUPPORT : "likes & confirms (1:N)"
```

## Relationship & Integrity Rules Summary

| Relationship | Cardinality | Foreign Key & Rule |
|---|---|---|
| `Department` → `Student` | 1 : N | `Student.dept_id` (`ON UPDATE CASCADE, ON DELETE RESTRICT`) |
| `Department` → `Staff` | 1 : N | `Staff.dept_id` (`ON UPDATE CASCADE, ON DELETE RESTRICT`) |
| `Student` → `Complaint` | 1 : N | `Complaint.student_id` (`ON DELETE CASCADE`) |
| `Category` → `Complaint` | 1 : N | `Complaint.category_id` (`ON DELETE RESTRICT`) |
| `Complaint` → `Assignment` | 1 : N | `Assignment.complaint_id` (`ON DELETE CASCADE`); trigger sets `Pending` → `Assigned` |
| `Staff` → `Assignment` | 1 : N | `Assignment.staff_id` & `assigned_by` (`ON DELETE RESTRICT`) |
| `Complaint` → `Resolution` | 1 : 1 | `Resolution.complaint_id UNIQUE` (`ON DELETE CASCADE`); trigger sets status → `Resolved` |
| `Staff` → `Resolution` | 1 : N | `Resolution.staff_id` (`ON DELETE RESTRICT`) |
| `Complaint` → `Feedback` | 1 : 1 | `Feedback.complaint_id UNIQUE` (`ON DELETE CASCADE`); `rating CHECK (1..5)` |
| `Student` ↔ `Complaint` (via `Complaint_Support`) | M : N | `UNIQUE (complaint_id, student_id)`; `trg_prevent_premature_close` blocks `Closed` unless `Resolved` AND ≥ 70% of supporting students have `confirmed_resolved = 1` |
