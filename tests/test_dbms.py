"""
Automated Verification Suite for Student Grievance & Complaint Management System.

Covers:
  - Unit tests (UT-01..06) with Chaitanya Thakur (1BY25CS079) as primary sample user
  - Integration & system tests (ST-01..06)
  - Edge-case tests (EC-01..06)
  - 100-Student Admin directory verification
  - Ticket Like, Confirm Resolved, and 70% Consensus Closure Gate (Flask + DB Trigger)
"""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from db import (
    CheckConstraintError,
    DatabaseError,
    DuplicateEntryError,
    ForeignKeyInvalidError,
    NotNullError,
    call_unresolved_by_dept,
    execute_query,
    execute_write,
    get_avg_resolution_by_category,
    init_sqlite_database,
)


class GrievanceDBMSTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_grievance.db"
        init_sqlite_database(self.db_path, force=True)
        self.app = create_app(
            {
                "TESTING": True,
                "DB_ENGINE": "sqlite",
                "SQLITE_PATH": self.db_path,
                "SECRET_KEY": "test-secret",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _login(self, role, identifier, password):
        return self.client.post(
            "/login",
            data={"role": role, "identifier": identifier, "password": password},
            follow_redirects=True,
        )

    # 6.1 Unit Tests (UT-01 to UT-06)
    def test_UT01_student_registration_valid(self):
        resp = self.client.post(
            "/register",
            data={
                "usn": "1BY25CS201",
                "name": "Priya Sharma",
                "email": "priya.1by25cs201@bmsit.in",
                "phone": "9900112233",
                "dept_id": "1",
                "semester": "3",
                "password": "Password@123",
                "confirm_password": "Password@123",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Student account created successfully", resp.data)

    def test_UT02_student_registration_duplicate_rejected(self):
        resp = self.client.post(
            "/register",
            data={
                "usn": "1BY25CS079",  # Existing Chaitanya Thakur USN
                "name": "Duplicate User",
                "email": "chaitanya.1by25cs079@bmsit.in",
                "dept_id": "1",
                "semester": "3",
                "password": "Password@123",
                "confirm_password": "Password@123",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Email/USN already registered", resp.data)

    def test_UT03_valid_role_logins_with_chaitanya(self):
        r1 = self._login("Student", "1BY25CS079", "Student@123")
        self.assertIn(b"Chaitanya Thakur", r1.data)
        self.client.get("/logout")

        r2 = self._login("Staff", "vikram.shetty@bmsit.in", "Staff@123")
        self.assertIn(b"Allocated Complaints", r2.data)
        self.client.get("/logout")

        r3 = self._login("Admin", "admin@bmsit.in", "Admin@123")
        self.assertIn(b"Admin Dashboard", r3.data)

    def test_UT04_invalid_password_denied(self):
        resp = self._login("Student", "1BY25CS079", "WrongPass999")
        self.assertIn(b"Invalid credentials", resp.data)

    def test_UT05_complaint_form_empty_title_rejected(self):
        self._login("Student", "1BY25CS079", "Student@123")
        before = execute_query("SELECT COUNT(*) AS c FROM Complaint", fetch="one", app_config=self.app.config)["c"]
        resp = self.client.post(
            "/student/complaints",
            data={"category_id": "3", "title": "   ", "description": ""},
            follow_redirects=True,
        )
        self.assertIn(b"Validation error", resp.data)
        after = execute_query("SELECT COUNT(*) AS c FROM Complaint", fetch="one", app_config=self.app.config)["c"]
        self.assertEqual(before, after)

    def test_UT06_feedback_submission_on_resolved_ticket_2(self):
        self._login("Student", "1BY25CS079", "Student@123")
        resp = self.client.post(
            "/student/complaints/2/feedback",
            data={"rating": "5", "comments": "Water purifier fixed properly."},
            follow_redirects=True,
        )
        self.assertIn(b"Feedback (5/5 stars) recorded for ticket #2", resp.data)

    # 6.2 Integration & System Tests (ST-01 to ST-06)
    def test_ST01_raise_ticket_auto_creates_support_row(self):
        self._login("Student", "1BY25CS079", "Student@123")
        resp = self.client.post(
            "/student/complaints",
            data={
                "category_id": "3",
                "title": "Lab switch issue in CSE Lab 1",
                "description": "Ethernet ports on row 2 are disconnected.",
            },
            follow_redirects=True,
        )
        self.assertIn(b"submitted successfully", resp.data)
        row = execute_query(
            "SELECT complaint_id, status FROM Complaint WHERE title = %s",
            ("Lab switch issue in CSE Lab 1",),
            fetch="one",
            app_config=self.app.config,
        )
        self.assertEqual(row["status"], "Pending")
        sup = execute_query(
            "SELECT COUNT(*) AS c FROM Complaint_Support WHERE complaint_id = %s AND student_id = 1",
            (row["complaint_id"],),
            fetch="one",
            app_config=self.app.config,
        )
        self.assertEqual(sup["c"], 1)

    def test_ST02_staff_updates_ticket_7_to_in_progress(self):
        self._login("Staff", "vikram.shetty@bmsit.in", "Staff@123")
        resp = self.client.post(
            "/staff/complaints/7/status",
            data={"status": "In Progress"},
            follow_redirects=True,
        )
        self.assertIn(b"updated to", resp.data)
        row = execute_query(
            "SELECT status FROM Complaint WHERE complaint_id = 7",
            fetch="one",
            app_config=self.app.config,
        )
        self.assertEqual(row["status"], "In Progress")

    def test_ST03_delete_referenced_category_blocked_by_fk_restrict(self):
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        resp = self.client.post("/admin/categories/3/delete", follow_redirects=True)
        self.assertIn(b"referenced by existing complaints", resp.data)

    def test_ST04_assignment_trigger_updates_pending_to_assigned(self):
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        resp = self.client.post(
            "/admin/complaints/10/assign",
            data={"staff_id": "3", "remarks": "Check parking light."},
            follow_redirects=True,
        )
        self.assertIn(b"Assigned", resp.data)
        row = execute_query(
            "SELECT status FROM Complaint WHERE complaint_id = 10",
            fetch="one",
            app_config=self.app.config,
        )
        self.assertEqual(row["status"], "Assigned")

    def test_ST05_admin_filters_unresolved_cse_complaints(self):
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        resp = self.client.get("/admin/dashboard?dept_id=1&unresolved_only=1")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"#7", resp.data)
        self.assertIn(b"#10", resp.data)
        self.assertNotIn(b"Library e-journal login error", resp.data)

    def test_ST06_logout_clears_session(self):
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        resp = self.client.get("/logout", follow_redirects=True)
        self.assertIn(b"logged out securely", resp.data)
        protected = self.client.get("/admin/dashboard", follow_redirects=False)
        self.assertEqual(protected.status_code, 302)

    # 6.3 Edge-Case Tests (EC-01 to EC-06)
    def test_EC01_empty_result_unresolved_for_civil_dept(self):
        rows = call_unresolved_by_dept(5, app_config=self.app.config)
        self.assertEqual(rows, [])

    def test_EC02_duplicate_resolution_and_feedback_rejected_by_unique(self):
        with self.assertRaises(DuplicateEntryError):
            execute_write(
                "INSERT INTO Resolution (complaint_id, staff_id, resolution_notes) VALUES (%s, %s, %s)",
                (1, 5, "Duplicate resolution"),
                app_config=self.app.config,
            )
        with self.assertRaises(DuplicateEntryError):
            execute_write(
                "INSERT INTO Feedback (complaint_id, student_id, rating, comments) VALUES (%s, %s, %s, %s)",
                (1, 1, 4, "Duplicate feedback"),
                app_config=self.app.config,
            )

    def test_EC03_invalid_rating_and_semester_rejected_by_check_constraint(self):
        with self.assertRaises(CheckConstraintError):
            execute_write(
                "INSERT INTO Feedback (complaint_id, student_id, rating, comments) VALUES (%s, %s, %s, %s)",
                (2, 1, 7, "Out of range rating"),
                app_config=self.app.config,
            )
        with self.assertRaises(CheckConstraintError):
            execute_write(
                """
                INSERT INTO Student (usn, name, email, password_hash, semester, dept_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                ("1BY25CS999", "Bad Sem", "badsem@bmsit.in", "hash", 10, 1),
                app_config=self.app.config,
            )

    def test_EC04_foreign_key_violation_nonexistent_category(self):
        with self.assertRaises(ForeignKeyInvalidError):
            execute_write(
                "INSERT INTO Complaint (student_id, category_id, title, description) VALUES (%s, %s, %s, %s)",
                (1, 999, "Invalid category test", "Category 999 does not exist"),
                app_config=self.app.config,
            )

    def test_EC05_null_constraint_violation(self):
        with self.assertRaises(NotNullError):
            execute_write(
                "INSERT INTO Complaint (student_id, category_id, title, description) VALUES (%s, %s, %s, %s)",
                (None, 3, None, "Missing fields"),
                app_config=self.app.config,
            )

    def test_EC06_zero_resolved_category_avg_handled_without_error(self):
        rows = get_avg_resolution_by_category(app_config=self.app.config)
        exam_row = next((r for r in rows if r["category_name"] == "Examination"), None)
        self.assertIsNotNone(exam_row)
        self.assertEqual(exam_row["resolved_count"], 0)
        self.assertIsNone(exam_row["avg_resolution_hours"])

    # New Feature Tests: 100 Students in Admin + 70% Resolution Agreement Gate
    def test_admin_students_directory_has_100_students(self):
        cnt = execute_query("SELECT COUNT(*) AS c FROM Student", fetch="one", app_config=self.app.config)["c"]
        self.assertEqual(cnt, 100)

        self._login("Admin", "admin@bmsit.in", "Admin@123")
        resp = self.client.get("/admin/students")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Showing 100 of 100 registered students", resp.data)
        self.assertIn(b"Chaitanya Thakur", resp.data)
        self.assertIn(b"1BY25CS079", resp.data)

        filtered = self.client.get("/admin/students?dept_id=5")
        self.assertIn(b"Showing 20 of 100 registered students", filtered.data)

    def test_70_percent_close_gate_and_student_like_confirm_flow(self):
        # 1. Ticket #2 is Resolved with 6/10 (60%) confirmations -> Admin Close MUST BE BLOCKED
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        r_block = self.client.post("/admin/complaints/2/close", follow_redirects=True)
        self.assertIn(b"at least 70% required", r_block.data)
        row = execute_query("SELECT status FROM Complaint WHERE complaint_id = 2", fetch="one", app_config=self.app.config)
        self.assertEqual(row["status"], "Resolved")

        # 2. Direct SQL close attempt MUST ALSO BE BLOCKED by trigger trg_prevent_premature_close
        with self.assertRaises(DatabaseError):
            execute_write("UPDATE Complaint SET status = 'Closed' WHERE complaint_id = 2", app_config=self.app.config)
        self.client.get("/logout")

        # 3. Chaitanya Thakur logs in, likes ticket #8, and confirms ticket #2 -> reaches 7/10 (70%)!
        self._login("Student", "1BY25CS079", "Student@123")
        r_like = self.client.post("/student/complaints/8/like", data={"view": "campus"}, follow_redirects=True)
        self.assertIn(b"liked/supported ticket #8", r_like.data)

        r_conf = self.client.post("/student/complaints/2/confirm", data={"view": "mine"}, follow_redirects=True)
        self.assertIn(b"7/10 (70%)", r_conf.data)
        self.client.get("/logout")

        # 4. Now Admin CAN close ticket #2 (70% >= 70%)!
        self._login("Admin", "admin@bmsit.in", "Admin@123")
        r_close = self.client.post("/admin/complaints/2/close", follow_redirects=True)
        self.assertIn(b"Ticket #2 closed", r_close.data)
        row2 = execute_query("SELECT status FROM Complaint WHERE complaint_id = 2", fetch="one", app_config=self.app.config)
        self.assertEqual(row2["status"], "Closed")

    def test_resolution_transaction_and_trigger(self):
        self._login("Staff", "vikram.shetty@bmsit.in", "Staff@123")
        resp = self.client.post(
            "/staff/complaints/7/resolve",
            data={"resolution_notes": "Replaced Ethernet cable in Lab 3."},
            follow_redirects=True,
        )
        self.assertIn(b"Resolution saved", resp.data)
        row = execute_query("SELECT status FROM Complaint WHERE complaint_id = 7", fetch="one", app_config=self.app.config)
        self.assertEqual(row["status"], "Resolved")


if __name__ == "__main__":
    unittest.main(verbosity=2)
