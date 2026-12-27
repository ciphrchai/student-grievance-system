-- ============================================================================
-- Student Grievance and Complaint Management System
-- SQLite 3 Equivalent Schema (1:1 parity with mysql_schema.sql)
-- 9 Normalized 3NF Tables, PK/FK constraints, CHECK rules, Indexes & Triggers
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Complaint_Support;
DROP TABLE IF EXISTS Feedback;
DROP TABLE IF EXISTS Resolution;
DROP TABLE IF EXISTS Assignment;
DROP TABLE IF EXISTS Complaint;
DROP TABLE IF EXISTS Staff;
DROP TABLE IF EXISTS Category;
DROP TABLE IF EXISTS Student;
DROP TABLE IF EXISTS Department;

-- 1. Department Table
CREATE TABLE Department (
    dept_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name      VARCHAR(80) NOT NULL UNIQUE,
    hod_name       VARCHAR(80) NOT NULL,
    building_block VARCHAR(40) NOT NULL
);

-- 2. Student Table
CREATE TABLE Student (
    student_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    usn           VARCHAR(15)  NOT NULL UNIQUE,
    name          VARCHAR(80)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone         VARCHAR(15)  NULL,
    semester      INTEGER      NOT NULL CHECK (semester BETWEEN 1 AND 8),
    dept_id       INTEGER      NOT NULL,
    FOREIGN KEY (dept_id) REFERENCES Department(dept_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 3. Category Table
CREATE TABLE Category (
    category_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name  VARCHAR(60)  NOT NULL UNIQUE,
    description    VARCHAR(200) NULL,
    priority_level VARCHAR(10)  NOT NULL DEFAULT 'Medium'
                   CHECK (priority_level IN ('Low', 'Medium', 'High', 'Critical')),
    sla_hours      INTEGER      NOT NULL CHECK (sla_hours > 0)
);

-- 4. Staff Table
CREATE TABLE Staff (
    staff_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_code VARCHAR(20)  NOT NULL UNIQUE,
    name          VARCHAR(80)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'Staff'
                  CHECK (role IN ('Admin', 'Staff')),
    designation   VARCHAR(60)  NOT NULL,
    dept_id       INTEGER      NOT NULL,
    FOREIGN KEY (dept_id) REFERENCES Department(dept_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 5. Complaint Table
CREATE TABLE Complaint (
    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id   INTEGER      NOT NULL,
    category_id  INTEGER      NOT NULL,
    title        VARCHAR(150) NOT NULL,
    description  TEXT         NOT NULL,
    status       VARCHAR(15)  NOT NULL DEFAULT 'Pending'
                 CHECK (status IN ('Pending', 'Assigned', 'In Progress', 'Resolved', 'Closed')),
    submitted_at DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at   DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id)  REFERENCES Student(student_id)  ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES Category(category_id) ON DELETE RESTRICT
);

-- 6. Assignment Table
CREATE TABLE Assignment (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id  INTEGER      NOT NULL,
    staff_id      INTEGER      NOT NULL,
    assigned_by   INTEGER      NOT NULL,
    assigned_at   DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    remarks       VARCHAR(255) NULL,
    FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id) ON DELETE CASCADE,
    FOREIGN KEY (staff_id)     REFERENCES Staff(staff_id)         ON DELETE RESTRICT,
    FOREIGN KEY (assigned_by)  REFERENCES Staff(staff_id)         ON DELETE RESTRICT
);

-- 7. Resolution Table (1:1 with Complaint)
CREATE TABLE Resolution (
    resolution_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id     INTEGER  NOT NULL UNIQUE,
    staff_id         INTEGER  NOT NULL,
    resolution_notes TEXT     NOT NULL,
    resolved_at      DATETIME NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id) ON DELETE CASCADE,
    FOREIGN KEY (staff_id)     REFERENCES Staff(staff_id)         ON DELETE RESTRICT
);

-- 8. Feedback Table (1:1 with Complaint)
CREATE TABLE Feedback (
    feedback_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id INTEGER  NOT NULL UNIQUE,
    student_id   INTEGER  NOT NULL,
    rating       INTEGER  NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comments     TEXT     NULL,
    submitted_at DATETIME NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id)   REFERENCES Student(student_id)     ON DELETE CASCADE
);

-- 9. Complaint_Support Table (Likes & 70% Resolution Agreement)
CREATE TABLE Complaint_Support (
    support_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id       INTEGER  NOT NULL,
    student_id         INTEGER  NOT NULL,
    liked_at           DATETIME NOT NULL DEFAULT (datetime('now', 'localtime')),
    confirmed_resolved INTEGER  NOT NULL DEFAULT 0 CHECK (confirmed_resolved IN (0, 1)),
    confirmed_at       DATETIME NULL,
    UNIQUE (complaint_id, student_id),
    FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id)   REFERENCES Student(student_id)     ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_complaint_status  ON Complaint(status, submitted_at);
CREATE INDEX idx_student_dept      ON Student(dept_id);
CREATE INDEX idx_assign_complaint  ON Assignment(complaint_id, staff_id);
CREATE INDEX idx_support_complaint ON Complaint_Support(complaint_id, confirmed_resolved);

-- Triggers
CREATE TRIGGER trg_after_assignment_insert
AFTER INSERT ON Assignment
FOR EACH ROW
BEGIN
    UPDATE Complaint
    SET status = 'Assigned',
        updated_at = datetime('now', 'localtime')
    WHERE complaint_id = NEW.complaint_id
      AND status = 'Pending';
END;

CREATE TRIGGER trg_after_resolution_insert
AFTER INSERT ON Resolution
FOR EACH ROW
BEGIN
    UPDATE Complaint
    SET status = 'Resolved',
        updated_at = datetime('now', 'localtime')
    WHERE complaint_id = NEW.complaint_id;
END;

CREATE TRIGGER trg_prevent_premature_close
BEFORE UPDATE OF status ON Complaint
FOR EACH ROW
WHEN NEW.status = 'Closed' AND OLD.status != 'Closed'
BEGIN
    SELECT RAISE(ABORT, 'Cannot close ticket: must be Resolved and at least 70% of supporting students must agree it is resolved.')
    WHERE OLD.status != 'Resolved'
       OR (SELECT COUNT(*) FROM Complaint_Support WHERE complaint_id = NEW.complaint_id) = 0
       OR (SELECT COALESCE(SUM(confirmed_resolved), 0) * 100 FROM Complaint_Support WHERE complaint_id = NEW.complaint_id)
          < (SELECT COUNT(*) * 70 FROM Complaint_Support WHERE complaint_id = NEW.complaint_id);
END;
