-- ============================================================================
-- SQL Queries, Reporting, Optimisation & Transaction Script (Chapter 5)
-- Student Grievance and Complaint Management System — DBMS (1BCS303)
-- Execute in MySQL Workbench 8.0 after running mysql_schema.sql & mysql_seed.sql
-- ============================================================================

USE grievance_db;

-- ============================================================================
-- 5.4.1 Data Manipulation Examples (Commented to keep seed state intact)
-- ============================================================================
-- INSERT INTO Complaint (student_id, category_id, title, description)
-- VALUES (1, 3, 'Wi-Fi disconnects frequently in CSE Lab 3',
--         'Network drops repeatedly during DBMS lab hours.');
--
-- UPDATE Complaint SET status = 'In Progress' WHERE complaint_id = 7;
--
-- DELETE FROM Complaint WHERE complaint_id = 10 AND status = 'Pending';

-- ============================================================================
-- 5.4.2 Join Queries
-- ============================================================================

-- Query 1: Find all unresolved complaints with student, dept, category & staff
SELECT c.complaint_id,
       s.usn,
       s.name AS student_name,
       d.dept_name,
       cat.category_name,
       cat.priority_level,
       c.status,
       COALESCE(st.name, 'Unassigned') AS assigned_staff,
       c.submitted_at
FROM Complaint c
INNER JOIN Student s    ON c.student_id  = s.student_id
INNER JOIN Department d ON s.dept_id     = d.dept_id
INNER JOIN Category cat ON c.category_id = cat.category_id
LEFT  JOIN Assignment a ON a.assignment_id = (
    SELECT MAX(a2.assignment_id)
    FROM Assignment a2
    WHERE a2.complaint_id = c.complaint_id
)
LEFT  JOIN Staff st     ON a.staff_id    = st.staff_id
WHERE c.status NOT IN ('Resolved', 'Closed')
ORDER BY c.submitted_at ASC;

-- Query 2: Retrieve resolved complaints with resolution notes & feedback
SELECT c.complaint_id,
       c.title,
       st.name AS resolved_by,
       r.resolution_notes,
       r.resolved_at,
       f.rating
FROM Complaint c
INNER JOIN Resolution r ON c.complaint_id = r.complaint_id
INNER JOIN Staff st     ON r.staff_id     = st.staff_id
LEFT  JOIN Feedback f   ON c.complaint_id = f.complaint_id
ORDER BY r.resolved_at DESC;

-- ============================================================================
-- 5.4.3 Subqueries (Nested Queries)
-- ============================================================================

-- Query 3: Departments with more complaints than the institutional average
SELECT d.dept_name,
       COUNT(c.complaint_id) AS total_complaints
FROM Department d
INNER JOIN Student s   ON d.dept_id    = s.dept_id
INNER JOIN Complaint c ON s.student_id = c.student_id
GROUP BY d.dept_id, d.dept_name
HAVING COUNT(c.complaint_id) > (
    SELECT AVG(dept_cnt)
    FROM (
        SELECT COUNT(c2.complaint_id) AS dept_cnt
        FROM Student s2
        INNER JOIN Complaint c2 ON s2.student_id = c2.student_id
        GROUP BY s2.dept_id
    ) AS dept_summary
);

-- Query 4: Unassigned pending complaints (NOT EXISTS subquery)
SELECT c.complaint_id,
       c.title,
       c.submitted_at
FROM Complaint c
WHERE c.status = 'Pending'
  AND NOT EXISTS (
      SELECT 1
      FROM Assignment a
      WHERE a.complaint_id = c.complaint_id
  );

-- ============================================================================
-- 5.4.4 Aggregate and Reporting Queries
-- ============================================================================

-- Query 5: Average resolution time (in hours) per category
SELECT cat.category_name,
       cat.sla_hours,
       COUNT(r.resolution_id) AS resolved_count,
       ROUND(AVG(TIMESTAMPDIFF(MINUTE, c.submitted_at, r.resolved_at)) / 60.0, 2) AS avg_resolution_hours
FROM Category cat
LEFT JOIN Complaint c  ON cat.category_id = c.category_id
LEFT JOIN Resolution r ON c.complaint_id  = r.complaint_id
GROUP BY cat.category_id, cat.category_name, cat.sla_hours
ORDER BY (avg_resolution_hours IS NULL), avg_resolution_hours ASC;

-- Query 6: Departments ranked by most complaints
SELECT d.dept_name,
       COUNT(c.complaint_id) AS total_complaints,
       SUM(CASE WHEN c.complaint_id IS NOT NULL AND c.status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END)
           AS unresolved_count
FROM Department d
LEFT JOIN Student s   ON d.dept_id    = s.dept_id
LEFT JOIN Complaint c ON s.student_id = c.student_id
GROUP BY d.dept_id, d.dept_name
ORDER BY total_complaints DESC;

-- Query 7: Ticket resolution confirmation consensus (70% agreement gate for closing)
SELECT c.complaint_id,
       c.title,
       c.status,
       COUNT(cs.support_id) AS total_likes,
       COALESCE(SUM(cs.confirmed_resolved), 0) AS confirmed_count,
       ROUND(COALESCE(SUM(cs.confirmed_resolved), 0) * 100.0 / NULLIF(COUNT(cs.support_id), 0), 1) AS agreement_pct,
       CASE
           WHEN c.status = 'Resolved'
            AND COUNT(cs.support_id) > 0
            AND COALESCE(SUM(cs.confirmed_resolved), 0) * 100 >= COUNT(cs.support_id) * 70
           THEN 'Ready to Close'
           WHEN c.status = 'Closed' THEN 'Closed'
           ELSE 'Blocked (< 70%)'
       END AS closure_eligibility
FROM Complaint c
LEFT JOIN Complaint_Support cs ON c.complaint_id = cs.complaint_id
GROUP BY c.complaint_id, c.title, c.status
ORDER BY c.complaint_id ASC;

-- ============================================================================
-- 5.4.5 Query Optimisation Plan Verification
-- ============================================================================
EXPLAIN
SELECT c.complaint_id, c.title, c.status, s.usn
FROM Complaint c
INNER JOIN Student s ON c.student_id = s.student_id
WHERE c.status = 'Pending'
ORDER BY c.submitted_at ASC;

-- ============================================================================
-- 5.6 Stored Procedure Call & Atomic Transaction Example
-- ============================================================================
CALL sp_get_unresolved_by_dept(1);

-- Example atomic resolution transaction:
-- START TRANSACTION;
-- INSERT INTO Resolution (complaint_id, staff_id, resolution_notes)
-- VALUES (7, 2, 'Replaced Ethernet patch cable and rebooted Lab 3 access point.');
-- UPDATE Complaint SET status = 'Resolved', updated_at = NOW() WHERE complaint_id = 7;
-- COMMIT;
