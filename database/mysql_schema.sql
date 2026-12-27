-- ============================================================================
-- Student Grievance and Complaint Management System
-- DBMS Mini Project (1BCS303) — Dept. of CSE, BMSIT&M (VTU)
-- Target RDBMS: MySQL 8.0+
-- Normalization: 3NF (9 Relational Tables)
-- ============================================================================

DROP DATABASE IF EXISTS grievance_db;
CREATE DATABASE grievance_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE grievance_db;

-- 1. Department Table
CREATE TABLE Department (
    dept_id        INT PRIMARY KEY AUTO_INCREMENT,
    dept_name      VARCHAR(80) NOT NULL UNIQUE,
    hod_name       VARCHAR(80) NOT NULL,
    building_block VARCHAR(40) NOT NULL
) ENGINE=InnoDB;

-- 2. Student Table
CREATE TABLE Student (
    student_id    INT PRIMARY KEY AUTO_INCREMENT,
    usn           VARCHAR(15)  NOT NULL UNIQUE,
    name          VARCHAR(80)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone         VARCHAR(15)  NULL,
    semester      TINYINT      NOT NULL CHECK (semester BETWEEN 1 AND 8),
    dept_id       INT          NOT NULL,
    CONSTRAINT fk_student_dept
        FOREIGN KEY (dept_id) REFERENCES Department(dept_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 3. Category Table
CREATE TABLE Category (
    category_id    INT PRIMARY KEY AUTO_INCREMENT,
    category_name  VARCHAR(60)  NOT NULL UNIQUE,
    description    VARCHAR(200) NULL,
    priority_level ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL DEFAULT 'Medium',
    sla_hours      INT          NOT NULL CHECK (sla_hours > 0)
) ENGINE=InnoDB;

-- 4. Staff Table (includes both Staff and Admin roles)
CREATE TABLE Staff (
    staff_id      INT PRIMARY KEY AUTO_INCREMENT,
    employee_code VARCHAR(20)  NOT NULL UNIQUE,
    name          VARCHAR(80)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('Admin', 'Staff') NOT NULL DEFAULT 'Staff',
    designation   VARCHAR(60)  NOT NULL,
    dept_id       INT          NOT NULL,
    CONSTRAINT fk_staff_dept
        FOREIGN KEY (dept_id) REFERENCES Department(dept_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 5. Complaint Table (Ticket)
CREATE TABLE Complaint (
    complaint_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id   INT          NOT NULL,
    category_id  INT          NOT NULL,
    title        VARCHAR(150) NOT NULL,
    description  TEXT         NOT NULL,
    status       ENUM('Pending', 'Assigned', 'In Progress', 'Resolved', 'Closed')
                              NOT NULL DEFAULT 'Pending',
    submitted_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_complaint_student
        FOREIGN KEY (student_id) REFERENCES Student(student_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_complaint_category
        FOREIGN KEY (category_id) REFERENCES Category(category_id)
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 6. Assignment Table (Links Complaint and Staff for ticket allocation)
CREATE TABLE Assignment (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    complaint_id  INT          NOT NULL,
    staff_id      INT          NOT NULL,
    assigned_by   INT          NOT NULL,
    assigned_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    remarks       VARCHAR(255) NULL,
    CONSTRAINT fk_assignment_complaint
        FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_assignment_staff
        FOREIGN KEY (staff_id) REFERENCES Staff(staff_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_assignment_admin
        FOREIGN KEY (assigned_by) REFERENCES Staff(staff_id)
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 7. Resolution Table (1:1 with Complaint)
CREATE TABLE Resolution (
    resolution_id    INT PRIMARY KEY AUTO_INCREMENT,
    complaint_id     INT      NOT NULL UNIQUE,
    staff_id         INT      NOT NULL,
    resolution_notes TEXT     NOT NULL,
    resolved_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_resolution_complaint
        FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_resolution_staff
        FOREIGN KEY (staff_id) REFERENCES Staff(staff_id)
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 8. Feedback Table (1:1 with Complaint)
CREATE TABLE Feedback (
    feedback_id  INT PRIMARY KEY AUTO_INCREMENT,
    complaint_id INT      NOT NULL UNIQUE,
    student_id   INT      NOT NULL,
    rating       TINYINT  NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comments     TEXT     NULL,
    submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_feedback_complaint
        FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_feedback_student
        FOREIGN KEY (student_id) REFERENCES Student(student_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- 9. Complaint_Support Table (M:N Likes & 70% Resolution Agreement Verification)
CREATE TABLE Complaint_Support (
    support_id         INT PRIMARY KEY AUTO_INCREMENT,
    complaint_id       INT      NOT NULL,
    student_id         INT      NOT NULL,
    liked_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    confirmed_resolved TINYINT  NOT NULL DEFAULT 0 CHECK (confirmed_resolved IN (0, 1)),
    confirmed_at       DATETIME NULL,
    CONSTRAINT uq_support_complaint_student UNIQUE (complaint_id, student_id),
    CONSTRAINT fk_support_complaint
        FOREIGN KEY (complaint_id) REFERENCES Complaint(complaint_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_support_student
        FOREIGN KEY (student_id) REFERENCES Student(student_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- Query Optimisation Indexes
-- ============================================================================
CREATE INDEX idx_complaint_status  ON Complaint(status, submitted_at);
CREATE INDEX idx_student_dept      ON Student(dept_id);
CREATE INDEX idx_assign_complaint  ON Assignment(complaint_id, staff_id);
CREATE INDEX idx_support_complaint ON Complaint_Support(complaint_id, confirmed_resolved);

-- ============================================================================
-- Triggers & Stored Procedures
-- ============================================================================
DELIMITER //

CREATE TRIGGER trg_after_assignment_insert
AFTER INSERT ON Assignment
FOR EACH ROW
BEGIN
    UPDATE Complaint
    SET status = 'Assigned',
        updated_at = NOW()
    WHERE complaint_id = NEW.complaint_id
      AND status = 'Pending';
END //

CREATE TRIGGER trg_after_resolution_insert
AFTER INSERT ON Resolution
FOR EACH ROW
BEGIN
    UPDATE Complaint
    SET status = 'Resolved',
        updated_at = NOW()
    WHERE complaint_id = NEW.complaint_id;
END //

CREATE TRIGGER trg_prevent_premature_close
BEFORE UPDATE ON Complaint
FOR EACH ROW
BEGIN
    DECLARE v_likes INT DEFAULT 0;
    DECLARE v_confirmed INT DEFAULT 0;

    IF NEW.status = 'Closed' AND OLD.status <> 'Closed' THEN
        SELECT COUNT(*), COALESCE(SUM(confirmed_resolved), 0)
          INTO v_likes, v_confirmed
        FROM Complaint_Support
        WHERE complaint_id = NEW.complaint_id;

        IF OLD.status <> 'Resolved' OR v_likes = 0 OR (v_confirmed * 100) < (v_likes * 70) THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Cannot close ticket: must be Resolved and at least 70% of supporting students must agree it is resolved.';
        END IF;
    END IF;
END //

CREATE PROCEDURE sp_get_unresolved_by_dept(IN p_dept_id INT)
BEGIN
    SELECT c.complaint_id,
           s.usn,
           s.name AS student_name,
           cat.category_name,
           c.title,
           c.status,
           c.submitted_at
    FROM Complaint c
    INNER JOIN Student s    ON c.student_id  = s.student_id
    INNER JOIN Category cat ON c.category_id = cat.category_id
    WHERE s.dept_id = p_dept_id
      AND c.status NOT IN ('Resolved', 'Closed')
    ORDER BY c.submitted_at ASC;
END //

DELIMITER ;
