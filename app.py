"""
Student Grievance and Complaint Management System — Flask Web Application
DBMS Mini Project (1BCS303) — Dept. of CSE, BMSIT&M (VTU)

Core Modules:
  1. Complaint Ticket Submission & Community Support (Likes)
  2. Category Assignment & Management
  3. Staff Allocation (trigger-driven status transition)
  4. Status Updates, Atomic Resolutions & 70% Resolution Confirmation Gate
  5. Student Feedback, 100-Student Admin Directory & SQL Reporting
"""

from functools import wraps
import re
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from db import (
    CheckConstraintError,
    DatabaseError,
    DuplicateEntryError,
    ForeignKeyInvalidError,
    ForeignKeyRestrictError,
    NotNullError,
    call_unresolved_by_dept,
    db_transaction,
    execute_in_conn,
    execute_query,
    execute_write,
    get_avg_resolution_by_category,
    get_avg_resolution_hours_overall,
    get_engine,
    get_explain_plan,
    init_sqlite_database,
    now_sql_expr,
)

VALID_STATUS_TRANSITIONS = {
    "Pending": {"Assigned"},
    "Assigned": {"In Progress", "Resolved"},
    "In Progress": {"Resolved"},
    "Resolved": {"Closed"},
    "Closed": set(),
}

PRIORITY_LEVELS = ("Low", "Medium", "High", "Critical")
COMPLAINT_STATUSES = ("Pending", "Assigned", "In Progress", "Resolved", "Closed")
CLOSE_AGREEMENT_THRESHOLD_PCT = 70


def _enrich_support_stats(rows):
    """Add integer confirm_pct and can_close flag to complaint rows."""
    for r in rows:
        likes = int(r.get("like_count") or 0)
        confirmed = int(r.get("confirmed_count") or 0)
        pct = round((confirmed / likes) * 100) if likes > 0 else 0
        r["like_count"] = likes
        r["confirmed_count"] = confirmed
        r["confirm_pct"] = pct
        r["can_close"] = (
            r.get("status") == "Resolved"
            and likes > 0
            and (confirmed * 100) >= (likes * CLOSE_AGREEMENT_THRESHOLD_PCT)
        )
    return rows


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    if get_engine(app.config) == "sqlite":
        init_sqlite_database(app.config["SQLITE_PATH"], force=False)

    # ------------------------------------------------------------------
    # Template Context & Auth Helpers
    # ------------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        return {
            "current_user": session.get("user"),
            "db_engine": get_engine(app.config).upper(),
            "priority_levels": PRIORITY_LEVELS,
            "complaint_statuses": COMPLAINT_STATUSES,
            "close_threshold": CLOSE_AGREEMENT_THRESHOLD_PCT,
        }

    def login_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user" not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for("login"))
            return fn(*args, **kwargs)
        return wrapper

    def role_required(*allowed_roles):
        def decorator(fn):
            @wraps(fn)
            def wrapper(*args, **kwargs):
                user = session.get("user")
                if not user:
                    flash("Please log in to continue.", "warning")
                    return redirect(url_for("login"))
                if user.get("role") not in allowed_roles:
                    flash("Access denied: insufficient role privileges.", "danger")
                    return redirect(url_for("dashboard_redirect"))
                return fn(*args, **kwargs)
            return wrapper
        return decorator

    def _dashboard_url_for_role(role: str):
        if role == "Student":
            return url_for("student_dashboard")
        if role == "Staff":
            return url_for("staff_dashboard")
        return url_for("admin_dashboard")

    # ------------------------------------------------------------------
    # Public Routes (Home, Login, Register, Logout)
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        summary = execute_query(
            """
            SELECT COUNT(*) AS total_complaints,
                   SUM(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved_count,
                   SUM(CASE WHEN status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS unresolved_count
            FROM Complaint
            """,
            fetch="one",
            app_config=app.config,
        ) or {}
        fb = execute_query(
            "SELECT ROUND(AVG(rating), 2) AS avg_rating, COUNT(*) AS feedback_count FROM Feedback",
            fetch="one",
            app_config=app.config,
        ) or {}

        kpis = {
            "total_complaints": summary.get("total_complaints") or 0,
            "resolved_count": summary.get("resolved_count") or 0,
            "unresolved_count": summary.get("unresolved_count") or 0,
            "avg_resolution_hours": get_avg_resolution_hours_overall(app.config),
            "avg_rating": fb.get("avg_rating") if fb.get("avg_rating") is not None else 0.0,
        }
        return render_template("index.html", kpis=kpis)

    @app.route("/dashboard")
    @login_required
    def dashboard_redirect():
        return redirect(_dashboard_url_for_role(session["user"]["role"]))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if "user" in session:
            return redirect(_dashboard_url_for_role(session["user"]["role"]))

        selected_role = request.args.get("role", "Student")
        if request.method == "POST":
            role = request.form.get("role", "Student").strip()
            identifier = request.form.get("identifier", "").strip()
            password = request.form.get("password", "")
            selected_role = role

            if not identifier or not password:
                flash("Please enter both your Email/USN and password.", "danger")
                return render_template("login.html", selected_role=selected_role)

            if role == "Student":
                user_row = execute_query(
                    """
                    SELECT s.student_id, s.usn, s.name, s.email, s.password_hash,
                           s.semester, s.dept_id, d.dept_name
                    FROM Student s
                    INNER JOIN Department d ON s.dept_id = d.dept_id
                    WHERE LOWER(s.email) = LOWER(%s) OR UPPER(s.usn) = UPPER(%s)
                    """,
                    (identifier, identifier),
                    fetch="one",
                    app_config=app.config,
                )
                if user_row and check_password_hash(user_row["password_hash"], password):
                    session["user"] = {
                        "id": user_row["student_id"],
                        "role": "Student",
                        "name": user_row["name"],
                        "email": user_row["email"],
                        "usn": user_row["usn"],
                        "semester": user_row["semester"],
                        "dept_id": user_row["dept_id"],
                        "dept_name": user_row["dept_name"],
                    }
                    flash(f"Welcome, {user_row['name']} ({user_row['usn']}).", "success")
                    return redirect(url_for("student_dashboard"))
            elif role in ("Staff", "Admin"):
                user_row = execute_query(
                    """
                    SELECT st.staff_id, st.employee_code, st.name, st.email, st.password_hash,
                           st.role, st.designation, st.dept_id, d.dept_name
                    FROM Staff st
                    INNER JOIN Department d ON st.dept_id = d.dept_id
                    WHERE st.role = %s
                      AND (LOWER(st.email) = LOWER(%s) OR UPPER(st.employee_code) = UPPER(%s))
                    """,
                    (role, identifier, identifier),
                    fetch="one",
                    app_config=app.config,
                )
                if user_row and check_password_hash(user_row["password_hash"], password):
                    session["user"] = {
                        "id": user_row["staff_id"],
                        "role": user_row["role"],
                        "name": user_row["name"],
                        "email": user_row["email"],
                        "employee_code": user_row["employee_code"],
                        "designation": user_row["designation"],
                        "dept_id": user_row["dept_id"],
                        "dept_name": user_row["dept_name"],
                    }
                    flash(f"Signed in as {user_row['name']} ({user_row['role']}).", "success")
                    return redirect(_dashboard_url_for_role(user_row["role"]))

            flash("Invalid credentials. Please check your role, email/ID, and password.", "danger")

        return render_template("login.html", selected_role=selected_role)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if "user" in session:
            return redirect(_dashboard_url_for_role(session["user"]["role"]))

        departments = execute_query(
            "SELECT dept_id, dept_name FROM Department ORDER BY dept_name ASC",
            app_config=app.config,
        )

        if request.method == "POST":
            usn = request.form.get("usn", "").strip().upper()
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            phone = request.form.get("phone", "").strip() or None
            semester_raw = request.form.get("semester", "").strip()
            dept_id_raw = request.form.get("dept_id", "").strip()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not usn or not name or not email or not password or not semester_raw or not dept_id_raw:
                flash("All required fields must be filled out.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            if not re.match(r"^[A-Z0-9]{6,15}$", usn):
                flash("USN must be 6-15 alphanumeric characters (e.g., 1BY25CS079).", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            if "@" not in email or "." not in email:
                flash("Please enter a valid email address.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            try:
                semester = int(semester_raw)
                dept_id = int(dept_id_raw)
            except ValueError:
                flash("Semester and department must be valid numbers.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            if not (1 <= semester <= 8):
                flash("Semester must be between 1 and 8.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            if len(password) < 6:
                flash("Password must be at least 6 characters long.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            if confirm_password and password != confirm_password:
                flash("Passwords do not match.", "danger")
                return render_template("register.html", departments=departments, form=request.form)

            password_hash = generate_password_hash(password, method="pbkdf2:sha256")
            try:
                execute_write(
                    """
                    INSERT INTO Student (usn, name, email, password_hash, phone, semester, dept_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (usn, name, email, password_hash, phone, semester, dept_id),
                    app_config=app.config,
                )
            except DuplicateEntryError:
                flash("Email/USN already registered. Please log in or use a different USN/email.", "danger")
                return render_template("register.html", departments=departments, form=request.form)
            except (CheckConstraintError, ForeignKeyInvalidError, NotNullError, DatabaseError) as exc:
                flash(str(exc), "danger")
                return render_template("register.html", departments=departments, form=request.form)

            flash("Student account created successfully. Please log in.", "success")
            return redirect(url_for("login", role="Student"))

        return render_template("register.html", departments=departments, form={})

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out securely.", "info")
        return redirect(url_for("login"))

    # ------------------------------------------------------------------
    # Student Portal Routes (Raise Ticket, Like, Confirm Resolved, Feedback)
    # ------------------------------------------------------------------
    @app.route("/student/dashboard")
    @role_required("Student")
    def student_dashboard():
        student_id = session["user"]["id"]
        view = request.args.get("view", "mine").strip()
        if view not in ("mine", "campus"):
            view = "mine"
        q = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "").strip()
        cat_filter = request.args.get("category_id", "").strip()

        categories = execute_query(
            "SELECT * FROM Category ORDER BY category_name ASC",
            app_config=app.config,
        )

        sql = """
        SELECT c.complaint_id, c.student_id AS owner_id, c.title, c.description, c.status,
               c.submitted_at, c.updated_at,
               own.name AS raised_by_name, own.usn AS raised_by_usn, d.dept_name,
               cat.category_name, cat.priority_level, cat.sla_hours,
               COALESCE(st.name, 'Unassigned') AS assigned_staff,
               a.remarks AS assignment_remarks,
               r.resolution_notes, r.resolved_at,
               f.feedback_id, f.rating, f.comments AS feedback_comments,
               (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS like_count,
               (SELECT COALESCE(SUM(cs.confirmed_resolved), 0) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS confirmed_count,
               (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id AND cs.student_id = %s) AS user_liked,
               (SELECT COALESCE(MAX(cs.confirmed_resolved), 0) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id AND cs.student_id = %s) AS user_confirmed
        FROM Complaint c
        INNER JOIN Student own  ON c.student_id  = own.student_id
        INNER JOIN Department d ON own.dept_id   = d.dept_id
        INNER JOIN Category cat ON c.category_id = cat.category_id
        LEFT  JOIN Assignment a ON a.assignment_id = (
            SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
        )
        LEFT  JOIN Staff st     ON a.staff_id = st.staff_id
        LEFT  JOIN Resolution r ON c.complaint_id = r.complaint_id
        LEFT  JOIN Feedback f   ON c.complaint_id = f.complaint_id
        WHERE 1 = 1
        """
        params = [student_id, student_id]

        if view == "mine":
            sql += " AND c.student_id = %s"
            params.append(student_id)

        if q:
            sql += " AND (CAST(c.complaint_id AS CHAR) LIKE %s OR LOWER(c.title) LIKE LOWER(%s))"
            like = f"%{q}%"
            params.extend([like, like])
        if status_filter in COMPLAINT_STATUSES:
            sql += " AND c.status = %s"
            params.append(status_filter)
        if cat_filter.isdigit():
            sql += " AND c.category_id = %s"
            params.append(int(cat_filter))

        sql += " ORDER BY c.submitted_at DESC, c.complaint_id DESC"
        complaints = _enrich_support_stats(execute_query(sql, params, app_config=app.config))

        stats_row = execute_query(
            """
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS active,
                   SUM(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved
            FROM Complaint
            WHERE student_id = %s
            """,
            (student_id,),
            fetch="one",
            app_config=app.config,
        ) or {}

        awaiting_confirm_row = execute_query(
            """
            SELECT COUNT(*) AS cnt
            FROM Complaint_Support cs
            INNER JOIN Complaint c ON cs.complaint_id = c.complaint_id
            WHERE cs.student_id = %s
              AND c.status = 'Resolved'
              AND cs.confirmed_resolved = 0
            """,
            (student_id,),
            fetch="one",
            app_config=app.config,
        ) or {}

        return render_template(
            "student_dashboard.html",
            categories=categories,
            complaints=complaints,
            active_view=view,
            stats={
                "total": stats_row.get("total") or 0,
                "active": stats_row.get("active") or 0,
                "resolved": stats_row.get("resolved") or 0,
                "awaiting_confirm": awaiting_confirm_row.get("cnt") or 0,
            },
            filters={"q": q, "status": status_filter, "category_id": cat_filter},
        )

    @app.route("/student/complaints", methods=["POST"])
    @role_required("Student")
    def submit_complaint():
        student_id = session["user"]["id"]
        category_id_raw = request.form.get("category_id", "").strip()
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if not title or not description or not category_id_raw:
            flash("Validation error: Category, title, and description are required.", "danger")
            return redirect(url_for("student_dashboard"))

        if len(title) > 150:
            flash("Validation error: Complaint title cannot exceed 150 characters.", "danger")
            return redirect(url_for("student_dashboard"))

        try:
            category_id = int(category_id_raw)
        except ValueError:
            flash("Invalid category selected.", "danger")
            return redirect(url_for("student_dashboard"))

        try:
            with db_transaction(app.config) as (conn, engine):
                new_id, _ = execute_in_conn(
                    conn,
                    engine,
                    """
                    INSERT INTO Complaint (student_id, category_id, title, description)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (student_id, category_id, title, description),
                )
                # Raising student automatically supports their own ticket
                execute_in_conn(
                    conn,
                    engine,
                    """
                    INSERT INTO Complaint_Support (complaint_id, student_id, confirmed_resolved)
                    VALUES (%s, %s, 0)
                    """,
                    (new_id, student_id),
                )
            flash(f"Ticket #{new_id} submitted successfully with status 'Pending'.", "success")
        except (ForeignKeyInvalidError, NotNullError, DatabaseError) as exc:
            flash(f"Could not submit complaint: {exc}", "danger")

        return redirect(url_for("student_dashboard"))

    @app.route("/student/complaints/<int:complaint_id>/like", methods=["POST"])
    @role_required("Student")
    def like_complaint(complaint_id):
        student_id = session["user"]["id"]
        next_view = request.form.get("view", "campus")

        complaint = execute_query(
            "SELECT complaint_id, student_id, status FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not complaint:
            flash("Ticket not found.", "danger")
            return redirect(url_for("student_dashboard", view=next_view))

        if complaint["status"] == "Closed":
            flash(f"Ticket #{complaint_id} is already Closed.", "warning")
            return redirect(url_for("student_dashboard", view=next_view))

        existing = execute_query(
            "SELECT support_id FROM Complaint_Support WHERE complaint_id = %s AND student_id = %s",
            (complaint_id, student_id),
            fetch="one",
            app_config=app.config,
        )
        if existing:
            if complaint["student_id"] == student_id or complaint["status"] == "Resolved":
                flash(f"You already supported ticket #{complaint_id}.", "info")
            else:
                execute_write(
                    "DELETE FROM Complaint_Support WHERE support_id = %s",
                    (existing["support_id"],),
                    app_config=app.config,
                )
                flash(f"Removed your support from ticket #{complaint_id}.", "info")
        else:
            execute_write(
                """
                INSERT INTO Complaint_Support (complaint_id, student_id, confirmed_resolved)
                VALUES (%s, %s, 0)
                """,
                (complaint_id, student_id),
                app_config=app.config,
            )
            flash(f"You liked/supported ticket #{complaint_id}. You can confirm once it is resolved.", "success")

        return redirect(url_for("student_dashboard", view=next_view))

    @app.route("/student/complaints/<int:complaint_id>/confirm", methods=["POST"])
    @role_required("Student")
    def confirm_resolution(complaint_id):
        student_id = session["user"]["id"]
        next_view = request.form.get("view", "mine")

        complaint = execute_query(
            "SELECT complaint_id, status FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not complaint:
            flash("Ticket not found.", "danger")
            return redirect(url_for("student_dashboard", view=next_view))

        if complaint["status"] != "Resolved":
            flash(f"Ticket #{complaint_id} must be in 'Resolved' status before confirming resolution.", "warning")
            return redirect(url_for("student_dashboard", view=next_view))

        support = execute_query(
            """
            SELECT support_id, confirmed_resolved
            FROM Complaint_Support
            WHERE complaint_id = %s AND student_id = %s
            """,
            (complaint_id, student_id),
            fetch="one",
            app_config=app.config,
        )
        if not support:
            flash(
                f"Only students who liked/supported ticket #{complaint_id} can confirm its resolution.",
                "warning",
            )
            return redirect(url_for("student_dashboard", view=next_view))

        if support["confirmed_resolved"] == 1:
            flash(f"You have already confirmed resolution for ticket #{complaint_id}.", "info")
            return redirect(url_for("student_dashboard", view=next_view))

        engine = get_engine(app.config)
        execute_write(
            f"""
            UPDATE Complaint_Support
            SET confirmed_resolved = 1, confirmed_at = {now_sql_expr(engine)}
            WHERE support_id = %s
            """,
            (support["support_id"],),
            app_config=app.config,
        )

        counts = execute_query(
            """
            SELECT COUNT(*) AS total_likes, COALESCE(SUM(confirmed_resolved), 0) AS confirmed_count
            FROM Complaint_Support
            WHERE complaint_id = %s
            """,
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        likes = counts["total_likes"]
        confirmed = counts["confirmed_count"]
        pct = round((confirmed / likes) * 100) if likes else 0
        if (confirmed * 100) >= (likes * CLOSE_AGREEMENT_THRESHOLD_PCT):
            flash(
                f"Confirmed! {confirmed}/{likes} ({pct}%) supporting students agree ticket #{complaint_id} is resolved. Ticket can now be closed.",
                "success",
            )
        else:
            flash(
                f"Confirmed! {confirmed}/{likes} ({pct}%) supporting students agree ticket #{complaint_id} is resolved (70% needed to close).",
                "success",
            )

        return redirect(url_for("student_dashboard", view=next_view))

    @app.route("/student/complaints/<int:complaint_id>/delete", methods=["POST"])
    @role_required("Student")
    def withdraw_complaint(complaint_id):
        student_id = session["user"]["id"]
        _, affected = execute_write(
            """
            DELETE FROM Complaint
            WHERE complaint_id = %s AND student_id = %s AND status = 'Pending'
            """,
            (complaint_id, student_id),
            app_config=app.config,
        )
        if affected:
            flash(f"Pending ticket #{complaint_id} withdrawn.", "info")
        else:
            flash(
                f"Ticket #{complaint_id} cannot be withdrawn because it is already being processed or does not belong to you.",
                "warning",
            )
        return redirect(url_for("student_dashboard"))

    @app.route("/student/complaints/<int:complaint_id>/feedback", methods=["POST"])
    @role_required("Student")
    def submit_feedback(complaint_id):
        student_id = session["user"]["id"]
        rating_raw = request.form.get("rating", "").strip()
        comments = request.form.get("comments", "").strip() or None

        complaint = execute_query(
            "SELECT complaint_id, student_id, status FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not complaint or complaint["student_id"] != student_id:
            flash("Complaint not found or access denied.", "danger")
            return redirect(url_for("student_dashboard"))

        if complaint["status"] not in ("Resolved", "Closed"):
            flash("Feedback can only be submitted once a complaint is Resolved.", "warning")
            return redirect(url_for("student_dashboard"))

        try:
            rating = int(rating_raw)
        except ValueError:
            flash("Validation error: Rating must be an integer between 1 and 5.", "danger")
            return redirect(url_for("student_dashboard"))

        if not (1 <= rating <= 5):
            flash("Validation error: Feedback rating must be between 1 and 5.", "danger")
            return redirect(url_for("student_dashboard"))

        try:
            execute_write(
                """
                INSERT INTO Feedback (complaint_id, student_id, rating, comments)
                VALUES (%s, %s, %s, %s)
                """,
                (complaint_id, student_id, rating, comments),
                app_config=app.config,
            )
            flash(f"Feedback ({rating}/5 stars) recorded for ticket #{complaint_id}.", "success")
        except DuplicateEntryError:
            flash(f"Feedback has already been submitted for ticket #{complaint_id}.", "warning")
        except (CheckConstraintError, DatabaseError) as exc:
            flash(f"Unable to record feedback: {exc}", "danger")

        return redirect(url_for("student_dashboard"))

    # ------------------------------------------------------------------
    # Staff Portal Routes
    # ------------------------------------------------------------------
    @app.route("/staff/dashboard")
    @role_required("Staff")
    def staff_dashboard():
        staff_id = session["user"]["id"]
        status_filter = request.args.get("status", "").strip()
        q = request.args.get("q", "").strip()

        sql = """
        SELECT c.complaint_id, c.title, c.description, c.status,
               c.submitted_at, c.updated_at,
               s.usn, s.name AS student_name,
               d.dept_name,
               cat.category_name, cat.priority_level, cat.sla_hours,
               a.assigned_at, a.remarks AS assignment_remarks,
               r.resolution_notes, r.resolved_at,
               f.rating AS feedback_rating, f.comments AS feedback_comments,
               (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS like_count,
               (SELECT COALESCE(SUM(cs.confirmed_resolved), 0) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS confirmed_count
        FROM Complaint c
        INNER JOIN Assignment a ON a.assignment_id = (
            SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
        )
        INNER JOIN Student s    ON c.student_id  = s.student_id
        INNER JOIN Department d ON s.dept_id     = d.dept_id
        INNER JOIN Category cat ON c.category_id = cat.category_id
        LEFT  JOIN Resolution r ON c.complaint_id = r.complaint_id
        LEFT  JOIN Feedback f   ON c.complaint_id = f.complaint_id
        WHERE a.staff_id = %s
        """
        params = [staff_id]

        if status_filter in ("Assigned", "In Progress", "Resolved", "Closed"):
            sql += " AND c.status = %s"
            params.append(status_filter)
        if q:
            sql += " AND (CAST(c.complaint_id AS CHAR) LIKE %s OR LOWER(c.title) LIKE LOWER(%s) OR UPPER(s.usn) LIKE UPPER(%s))"
            like = f"%{q}%"
            params.extend([like, like, like])

        sql += """
        ORDER BY CASE c.status
                    WHEN 'Assigned' THEN 1
                    WHEN 'In Progress' THEN 2
                    WHEN 'Resolved' THEN 3
                    ELSE 4
                 END,
                 c.submitted_at ASC
        """
        tickets = _enrich_support_stats(execute_query(sql, params, app_config=app.config))

        active_tickets = [t for t in tickets if t["status"] in ("Assigned", "In Progress")]
        resolved_tickets = [t for t in tickets if t["status"] in ("Resolved", "Closed")]

        ratings = [t["feedback_rating"] for t in resolved_tickets if t["feedback_rating"] is not None]
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0

        return render_template(
            "staff_dashboard.html",
            active_tickets=active_tickets,
            resolved_tickets=resolved_tickets,
            stats={
                "assigned": sum(1 for t in active_tickets if t["status"] == "Assigned"),
                "in_progress": sum(1 for t in active_tickets if t["status"] == "In Progress"),
                "resolved": len(resolved_tickets),
                "avg_rating": avg_rating,
            },
            filters={"status": status_filter, "q": q},
        )

    @app.route("/staff/complaints/<int:complaint_id>/status", methods=["POST"])
    @role_required("Staff")
    def staff_update_status(complaint_id):
        staff_id = session["user"]["id"]
        new_status = request.form.get("status", "").strip()

        row = execute_query(
            """
            SELECT c.complaint_id, c.status, a.staff_id
            FROM Complaint c
            INNER JOIN Assignment a ON a.assignment_id = (
                SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
            )
            WHERE c.complaint_id = %s
            """,
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not row or row["staff_id"] != staff_id:
            flash("Access denied: This complaint is not allocated to you.", "danger")
            return redirect(url_for("staff_dashboard"))

        current_status = row["status"]
        if new_status != "In Progress" or new_status not in VALID_STATUS_TRANSITIONS.get(current_status, set()):
            flash(
                f"Invalid status transition blocked: cannot move ticket #{complaint_id} from '{current_status}' to '{new_status}'.",
                "danger",
            )
            return redirect(url_for("staff_dashboard"))

        engine = get_engine(app.config)
        execute_write(
            f"UPDATE Complaint SET status = %s, updated_at = {now_sql_expr(engine)} WHERE complaint_id = %s",
            (new_status, complaint_id),
            app_config=app.config,
        )
        flash(f"Ticket #{complaint_id} status updated to '{new_status}'.", "success")
        return redirect(url_for("staff_dashboard"))

    @app.route("/staff/complaints/<int:complaint_id>/resolve", methods=["POST"])
    @role_required("Staff")
    def staff_resolve_complaint(complaint_id):
        staff_id = session["user"]["id"]
        resolution_notes = request.form.get("resolution_notes", "").strip()

        if not resolution_notes:
            flash("Validation error: Please provide resolution notes.", "danger")
            return redirect(url_for("staff_dashboard"))

        row = execute_query(
            """
            SELECT c.complaint_id, c.status, a.staff_id
            FROM Complaint c
            INNER JOIN Assignment a ON a.assignment_id = (
                SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
            )
            WHERE c.complaint_id = %s
            """,
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not row or row["staff_id"] != staff_id:
            flash("Access denied: This complaint is not allocated to you.", "danger")
            return redirect(url_for("staff_dashboard"))

        if "Resolved" not in VALID_STATUS_TRANSITIONS.get(row["status"], set()):
            flash(
                f"Invalid status transition blocked: ticket #{complaint_id} is currently '{row['status']}'.",
                "danger",
            )
            return redirect(url_for("staff_dashboard"))

        try:
            with db_transaction(app.config) as (conn, engine):
                execute_in_conn(
                    conn,
                    engine,
                    """
                    INSERT INTO Resolution (complaint_id, staff_id, resolution_notes)
                    VALUES (%s, %s, %s)
                    """,
                    (complaint_id, staff_id, resolution_notes),
                )
                execute_in_conn(
                    conn,
                    engine,
                    f"UPDATE Complaint SET status = 'Resolved', updated_at = {now_sql_expr(engine)} WHERE complaint_id = %s",
                    (complaint_id,),
                )
            flash(
                f"Resolution saved for complaint #{complaint_id}. Waiting for 70% supporter confirmation before closure.",
                "success",
            )
        except DuplicateEntryError:
            flash(f"A resolution already exists for ticket #{complaint_id}.", "warning")
        except DatabaseError as exc:
            flash(f"Transaction rolled back: {exc}", "danger")

        return redirect(url_for("staff_dashboard"))

    # ------------------------------------------------------------------
    # Admin Portal Routes (Dashboard, 100-Student Directory, Manage, Reports)
    # ------------------------------------------------------------------
    @app.route("/admin/dashboard")
    @role_required("Admin")
    def admin_dashboard():
        q = request.args.get("q", "").strip()
        dept_id = request.args.get("dept_id", "").strip()
        category_id = request.args.get("category_id", "").strip()
        status_filter = request.args.get("status", "").strip()
        date_from = request.args.get("date_from", "").strip()
        date_to = request.args.get("date_to", "").strip()
        unresolved_only = request.args.get("unresolved_only", "") == "1"

        departments = execute_query(
            "SELECT dept_id, dept_name FROM Department ORDER BY dept_name ASC",
            app_config=app.config,
        )
        categories = execute_query(
            "SELECT category_id, category_name, priority_level FROM Category ORDER BY category_name ASC",
            app_config=app.config,
        )
        staff_list = execute_query(
            """
            SELECT st.staff_id, st.employee_code, st.name, st.designation, d.dept_name
            FROM Staff st
            INNER JOIN Department d ON st.dept_id = d.dept_id
            WHERE st.role = 'Staff'
            ORDER BY st.name ASC
            """,
            app_config=app.config,
        )

        sql = """
        SELECT c.complaint_id, c.title, c.description, c.status,
               c.submitted_at, c.updated_at,
               s.usn, s.name AS student_name, s.semester,
               d.dept_id, d.dept_name,
               cat.category_id, cat.category_name, cat.priority_level, cat.sla_hours,
               a.staff_id AS assigned_staff_id,
               COALESCE(st.name, 'Unassigned') AS assigned_staff,
               a.assigned_at, a.remarks AS assignment_remarks,
               r.resolution_notes, r.resolved_at,
               rst.name AS resolved_by,
               f.rating AS feedback_rating, f.comments AS feedback_comments,
               (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS like_count,
               (SELECT COALESCE(SUM(cs.confirmed_resolved), 0) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS confirmed_count
        FROM Complaint c
        INNER JOIN Student s    ON c.student_id  = s.student_id
        INNER JOIN Department d ON s.dept_id     = d.dept_id
        INNER JOIN Category cat ON c.category_id = cat.category_id
        LEFT  JOIN Assignment a ON a.assignment_id = (
            SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
        )
        LEFT  JOIN Staff st     ON a.staff_id     = st.staff_id
        LEFT  JOIN Resolution r ON c.complaint_id = r.complaint_id
        LEFT  JOIN Staff rst    ON r.staff_id     = rst.staff_id
        LEFT  JOIN Feedback f   ON c.complaint_id = f.complaint_id
        WHERE 1 = 1
        """
        params = []

        if q:
            sql += " AND (CAST(c.complaint_id AS CHAR) LIKE %s OR UPPER(s.usn) LIKE UPPER(%s) OR LOWER(c.title) LIKE LOWER(%s) OR LOWER(s.name) LIKE LOWER(%s))"
            like = f"%{q}%"
            params.extend([like, like, like, like])
        if dept_id.isdigit():
            sql += " AND d.dept_id = %s"
            params.append(int(dept_id))
        if category_id.isdigit():
            sql += " AND cat.category_id = %s"
            params.append(int(category_id))
        if unresolved_only:
            sql += " AND c.status NOT IN ('Resolved', 'Closed')"
        elif status_filter in COMPLAINT_STATUSES:
            sql += " AND c.status = %s"
            params.append(status_filter)
        if date_from:
            sql += " AND c.submitted_at >= %s"
            params.append(f"{date_from} 00:00:00")
        if date_to:
            sql += " AND c.submitted_at <= %s"
            params.append(f"{date_to} 23:59:59")

        sql += """
        ORDER BY CASE c.status
                    WHEN 'Pending' THEN 1
                    WHEN 'Assigned' THEN 2
                    WHEN 'In Progress' THEN 3
                    WHEN 'Resolved' THEN 4
                    ELSE 5
                 END,
                 c.submitted_at ASC
        """
        complaints = _enrich_support_stats(execute_query(sql, params, app_config=app.config))

        kpi_row = execute_query(
            """
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                   SUM(CASE WHEN status IN ('Assigned', 'In Progress') THEN 1 ELSE 0 END) AS in_flight,
                   SUM(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved
            FROM Complaint
            """,
            fetch="one",
            app_config=app.config,
        ) or {}
        student_count = execute_query(
            "SELECT COUNT(*) AS cnt FROM Student", fetch="one", app_config=app.config
        )["cnt"]

        return render_template(
            "admin_dashboard.html",
            complaints=complaints,
            departments=departments,
            categories=categories,
            staff_list=staff_list,
            kpis={
                "total": kpi_row.get("total") or 0,
                "pending": kpi_row.get("pending") or 0,
                "in_flight": kpi_row.get("in_flight") or 0,
                "resolved": kpi_row.get("resolved") or 0,
                "student_count": student_count,
                "avg_hours": get_avg_resolution_hours_overall(app.config),
            },
            filters={
                "q": q,
                "dept_id": dept_id,
                "category_id": category_id,
                "status": status_filter,
                "date_from": date_from,
                "date_to": date_to,
                "unresolved_only": unresolved_only,
            },
        )

    @app.route("/admin/students")
    @role_required("Admin")
    def admin_students():
        q = request.args.get("q", "").strip()
        dept_id = request.args.get("dept_id", "").strip()
        semester = request.args.get("semester", "").strip()

        departments = execute_query(
            "SELECT dept_id, dept_name FROM Department ORDER BY dept_name ASC",
            app_config=app.config,
        )

        sql = """
        SELECT s.student_id, s.usn, s.name, s.email, s.phone, s.semester,
               d.dept_name,
               (SELECT COUNT(*) FROM Complaint c WHERE c.student_id = s.student_id) AS complaint_count,
               (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.student_id = s.student_id) AS support_count
        FROM Student s
        INNER JOIN Department d ON s.dept_id = d.dept_id
        WHERE 1 = 1
        """
        params = []
        if q:
            sql += " AND (UPPER(s.usn) LIKE UPPER(%s) OR LOWER(s.name) LIKE LOWER(%s) OR LOWER(s.email) LIKE LOWER(%s))"
            like = f"%{q}%"
            params.extend([like, like, like])
        if dept_id.isdigit():
            sql += " AND s.dept_id = %s"
            params.append(int(dept_id))
        if semester.isdigit():
            sql += " AND s.semester = %s"
            params.append(int(semester))

        sql += " ORDER BY s.student_id ASC"
        students = execute_query(sql, params, app_config=app.config)

        total_students = execute_query(
            "SELECT COUNT(*) AS cnt FROM Student", fetch="one", app_config=app.config
        )["cnt"]

        return render_template(
            "admin_students.html",
            students=students,
            total_students=total_students,
            departments=departments,
            filters={"q": q, "dept_id": dept_id, "semester": semester},
        )

    @app.route("/admin/complaints/<int:complaint_id>/assign", methods=["POST"])
    @role_required("Admin")
    def admin_assign_staff(complaint_id):
        admin_id = session["user"]["id"]
        staff_id_raw = request.form.get("staff_id", "").strip()
        remarks = request.form.get("remarks", "").strip() or None

        if not staff_id_raw.isdigit():
            flash("Please select a valid staff member.", "danger")
            return redirect(url_for("admin_dashboard"))

        complaint = execute_query(
            "SELECT complaint_id, status FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not complaint:
            flash(f"Complaint #{complaint_id} not found.", "danger")
            return redirect(url_for("admin_dashboard"))

        if complaint["status"] in ("Resolved", "Closed"):
            flash(
                f"Ticket #{complaint_id} is already '{complaint['status']}' and cannot be reassigned.",
                "danger",
            )
            return redirect(url_for("admin_dashboard"))

        try:
            execute_write(
                """
                INSERT INTO Assignment (complaint_id, staff_id, assigned_by, remarks)
                VALUES (%s, %s, %s, %s)
                """,
                (complaint_id, int(staff_id_raw), admin_id, remarks),
                app_config=app.config,
            )
            flash(f"Staff assigned to complaint #{complaint_id}. Status updated to 'Assigned'.", "success")
        except (ForeignKeyInvalidError, DatabaseError) as exc:
            flash(f"Staff allocation failed: {exc}", "danger")

        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/complaints/<int:complaint_id>/close", methods=["POST"])
    @role_required("Admin")
    def admin_close_complaint(complaint_id):
        complaint = execute_query(
            "SELECT complaint_id, status FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        if not complaint:
            flash("Complaint not found.", "danger")
            return redirect(url_for("admin_dashboard"))

        if "Closed" not in VALID_STATUS_TRANSITIONS.get(complaint["status"], set()):
            flash(
                f"Cannot close ticket #{complaint_id}: ticket must be 'Resolved' first (current status: '{complaint['status']}').",
                "danger",
            )
            return redirect(url_for("admin_dashboard"))

        counts = execute_query(
            """
            SELECT COUNT(*) AS total_likes, COALESCE(SUM(confirmed_resolved), 0) AS confirmed_count
            FROM Complaint_Support
            WHERE complaint_id = %s
            """,
            (complaint_id,),
            fetch="one",
            app_config=app.config,
        )
        likes = int(counts["total_likes"] or 0)
        confirmed = int(counts["confirmed_count"] or 0)

        if likes == 0 or (confirmed * 100) < (likes * CLOSE_AGREEMENT_THRESHOLD_PCT):
            pct = round((confirmed / likes) * 100) if likes > 0 else 0
            flash(
                f"Cannot close ticket #{complaint_id}: only {confirmed}/{likes} ({pct}%) of students who liked it agreed it is resolved (at least 70% required).",
                "danger",
            )
            return redirect(url_for("admin_dashboard"))

        engine = get_engine(app.config)
        try:
            execute_write(
                f"UPDATE Complaint SET status = 'Closed', updated_at = {now_sql_expr(engine)} WHERE complaint_id = %s",
                (complaint_id,),
                app_config=app.config,
            )
            pct = round((confirmed / likes) * 100)
            flash(f"Ticket #{complaint_id} closed ({confirmed}/{likes} = {pct}% supporter agreement).", "success")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/complaints/<int:complaint_id>/delete", methods=["POST"])
    @role_required("Admin")
    def admin_delete_complaint(complaint_id):
        _, affected = execute_write(
            "DELETE FROM Complaint WHERE complaint_id = %s",
            (complaint_id,),
            app_config=app.config,
        )
        if affected:
            flash(f"Complaint #{complaint_id} deleted.", "info")
        else:
            flash(f"Complaint #{complaint_id} not found.", "warning")
        return redirect(url_for("admin_dashboard"))

    # ------------------------------------------------------------------
    # Admin CRUD: Categories, Departments, Staff
    # ------------------------------------------------------------------
    @app.route("/admin/manage")
    @role_required("Admin")
    def admin_manage():
        tab = request.args.get("tab", "categories")
        categories = execute_query(
            """
            SELECT cat.*, COUNT(c.complaint_id) AS complaint_count
            FROM Category cat
            LEFT JOIN Complaint c ON cat.category_id = c.category_id
            GROUP BY cat.category_id, cat.category_name, cat.description, cat.priority_level, cat.sla_hours
            ORDER BY cat.category_id ASC
            """,
            app_config=app.config,
        )
        departments = execute_query(
            """
            SELECT d.*,
                   (SELECT COUNT(*) FROM Student s WHERE s.dept_id = d.dept_id) AS student_count,
                   (SELECT COUNT(*) FROM Staff st WHERE st.dept_id = d.dept_id) AS staff_count
            FROM Department d
            ORDER BY d.dept_id ASC
            """,
            app_config=app.config,
        )
        staff_members = execute_query(
            """
            SELECT st.staff_id, st.employee_code, st.name, st.email, st.role, st.designation,
                   st.dept_id, d.dept_name,
                   (SELECT COUNT(*) FROM Assignment a WHERE a.staff_id = st.staff_id) AS assignment_count
            FROM Staff st
            INNER JOIN Department d ON st.dept_id = d.dept_id
            ORDER BY st.role ASC, st.name ASC
            """,
            app_config=app.config,
        )
        return render_template(
            "admin_manage.html",
            active_tab=tab,
            categories=categories,
            departments=departments,
            staff_members=staff_members,
        )

    @app.route("/admin/categories/add", methods=["POST"])
    @role_required("Admin")
    def admin_add_category():
        name = request.form.get("category_name", "").strip()
        desc = request.form.get("description", "").strip() or None
        priority = request.form.get("priority_level", "Medium").strip()
        sla_raw = request.form.get("sla_hours", "").strip()

        if not name or not sla_raw or priority not in PRIORITY_LEVELS:
            flash("Please provide a valid category name, priority level, and SLA hours.", "danger")
            return redirect(url_for("admin_manage", tab="categories"))

        try:
            sla_hours = int(sla_raw)
            if sla_hours <= 0:
                raise ValueError
        except ValueError:
            flash("SLA hours must be a positive integer (> 0).", "danger")
            return redirect(url_for("admin_manage", tab="categories"))

        try:
            execute_write(
                """
                INSERT INTO Category (category_name, description, priority_level, sla_hours)
                VALUES (%s, %s, %s, %s)
                """,
                (name, desc, priority, sla_hours),
                app_config=app.config,
            )
            flash(f"Category '{name}' added.", "success")
        except DuplicateEntryError:
            flash(f"Category '{name}' already exists.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="categories"))

    @app.route("/admin/categories/<int:category_id>/edit", methods=["POST"])
    @role_required("Admin")
    def admin_edit_category(category_id):
        name = request.form.get("category_name", "").strip()
        desc = request.form.get("description", "").strip() or None
        priority = request.form.get("priority_level", "Medium").strip()
        sla_raw = request.form.get("sla_hours", "").strip()

        try:
            sla_hours = int(sla_raw)
            if not name or priority not in PRIORITY_LEVELS or sla_hours <= 0:
                raise ValueError
        except ValueError:
            flash("Invalid category details provided.", "danger")
            return redirect(url_for("admin_manage", tab="categories"))

        try:
            execute_write(
                """
                UPDATE Category
                SET category_name = %s, description = %s, priority_level = %s, sla_hours = %s
                WHERE category_id = %s
                """,
                (name, desc, priority, sla_hours, category_id),
                app_config=app.config,
            )
            flash(f"Category '{name}' updated.", "success")
        except DuplicateEntryError:
            flash(f"Category name '{name}' is already in use.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="categories"))

    @app.route("/admin/categories/<int:category_id>/delete", methods=["POST"])
    @role_required("Admin")
    def admin_delete_category(category_id):
        try:
            _, affected = execute_write(
                "DELETE FROM Category WHERE category_id = %s",
                (category_id,),
                app_config=app.config,
            )
            if affected:
                flash("Category deleted.", "info")
            else:
                flash("Category not found.", "warning")
        except ForeignKeyRestrictError:
            flash(
                "Cannot delete category: it is referenced by existing complaints.",
                "danger",
            )
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="categories"))

    @app.route("/admin/departments/add", methods=["POST"])
    @role_required("Admin")
    def admin_add_department():
        dept_name = request.form.get("dept_name", "").strip()
        hod_name = request.form.get("hod_name", "").strip()
        building_block = request.form.get("building_block", "").strip()

        if not dept_name or not hod_name or not building_block:
            flash("Department name, HoD name, and building block are required.", "danger")
            return redirect(url_for("admin_manage", tab="departments"))

        try:
            execute_write(
                "INSERT INTO Department (dept_name, hod_name, building_block) VALUES (%s, %s, %s)",
                (dept_name, hod_name, building_block),
                app_config=app.config,
            )
            flash(f"Department '{dept_name}' created.", "success")
        except DuplicateEntryError:
            flash(f"Department '{dept_name}' already exists.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="departments"))

    @app.route("/admin/departments/<int:dept_id>/edit", methods=["POST"])
    @role_required("Admin")
    def admin_edit_department(dept_id):
        dept_name = request.form.get("dept_name", "").strip()
        hod_name = request.form.get("hod_name", "").strip()
        building_block = request.form.get("building_block", "").strip()

        if not dept_name or not hod_name or not building_block:
            flash("All department fields are mandatory.", "danger")
            return redirect(url_for("admin_manage", tab="departments"))

        try:
            execute_write(
                "UPDATE Department SET dept_name = %s, hod_name = %s, building_block = %s WHERE dept_id = %s",
                (dept_name, hod_name, building_block, dept_id),
                app_config=app.config,
            )
            flash(f"Department '{dept_name}' updated.", "success")
        except DuplicateEntryError:
            flash(f"Department name '{dept_name}' already exists.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="departments"))

    @app.route("/admin/departments/<int:dept_id>/delete", methods=["POST"])
    @role_required("Admin")
    def admin_delete_department(dept_id):
        try:
            _, affected = execute_write(
                "DELETE FROM Department WHERE dept_id = %s",
                (dept_id,),
                app_config=app.config,
            )
            if affected:
                flash("Department deleted.", "info")
            else:
                flash("Department not found.", "warning")
        except ForeignKeyRestrictError:
            flash("Cannot delete department: students or staff belong to this department.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="departments"))

    @app.route("/admin/staff/add", methods=["POST"])
    @role_required("Admin")
    def admin_add_staff():
        employee_code = request.form.get("employee_code", "").strip().upper()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        role = request.form.get("role", "Staff").strip()
        designation = request.form.get("designation", "").strip()
        dept_id_raw = request.form.get("dept_id", "").strip()
        password = request.form.get("password", "").strip() or "Staff@123"

        if not employee_code or not name or not email or not designation or role not in ("Admin", "Staff") or not dept_id_raw.isdigit():
            flash("Please fill in all mandatory staff fields.", "danger")
            return redirect(url_for("admin_manage", tab="staff"))

        pw_hash = generate_password_hash(password, method="pbkdf2:sha256")
        try:
            execute_write(
                """
                INSERT INTO Staff (employee_code, name, email, password_hash, role, designation, dept_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (employee_code, name, email, pw_hash, role, designation, int(dept_id_raw)),
                app_config=app.config,
            )
            flash(f"Staff member '{name}' ({employee_code}) added.", "success")
        except DuplicateEntryError:
            flash("Employee code or email already exists.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="staff"))

    @app.route("/admin/staff/<int:staff_id>/delete", methods=["POST"])
    @role_required("Admin")
    def admin_delete_staff(staff_id):
        if staff_id == session["user"]["id"]:
            flash("You cannot delete your own active administrator account.", "warning")
            return redirect(url_for("admin_manage", tab="staff"))

        try:
            _, affected = execute_write(
                "DELETE FROM Staff WHERE staff_id = %s",
                (staff_id,),
                app_config=app.config,
            )
            if affected:
                flash("Staff record removed.", "info")
            else:
                flash("Staff member not found.", "warning")
        except ForeignKeyRestrictError:
            flash("Cannot delete staff: member has existing complaint assignments or resolutions.", "danger")
        except DatabaseError as exc:
            flash(str(exc), "danger")
        return redirect(url_for("admin_manage", tab="staff"))

    # ------------------------------------------------------------------
    # SQL Reporting & Analytics Module
    # ------------------------------------------------------------------
    @app.route("/admin/reports")
    @role_required("Admin")
    def admin_reports():
        sp_dept_raw = request.args.get("sp_dept_id", "").strip()

        departments = execute_query(
            "SELECT dept_id, dept_name FROM Department ORDER BY dept_id ASC",
            app_config=app.config,
        )
        sp_dept_id = int(sp_dept_raw) if sp_dept_raw.isdigit() else (departments[0]["dept_id"] if departments else 1)

        q1_unresolved = execute_query(
            """
            SELECT c.complaint_id, s.usn, s.name AS student_name, d.dept_name,
                   cat.category_name, cat.priority_level, c.title, c.status,
                   COALESCE(st.name, 'Unassigned') AS assigned_staff, c.submitted_at
            FROM Complaint c
            INNER JOIN Student s    ON c.student_id  = s.student_id
            INNER JOIN Department d ON s.dept_id     = d.dept_id
            INNER JOIN Category cat ON c.category_id = cat.category_id
            LEFT  JOIN Assignment a ON a.assignment_id = (
                SELECT MAX(a2.assignment_id) FROM Assignment a2 WHERE a2.complaint_id = c.complaint_id
            )
            LEFT  JOIN Staff st     ON a.staff_id    = st.staff_id
            WHERE c.status NOT IN ('Resolved', 'Closed')
            ORDER BY c.submitted_at ASC
            """,
            app_config=app.config,
        )

        q2_resolved = execute_query(
            """
            SELECT c.complaint_id, c.title, c.status, st.name AS resolved_by,
                   r.resolution_notes, r.resolved_at, f.rating,
                   (SELECT COUNT(*) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS like_count,
                   (SELECT COALESCE(SUM(cs.confirmed_resolved), 0) FROM Complaint_Support cs WHERE cs.complaint_id = c.complaint_id) AS confirmed_count
            FROM Complaint c
            INNER JOIN Resolution r ON c.complaint_id = r.complaint_id
            INNER JOIN Staff st     ON r.staff_id     = st.staff_id
            LEFT  JOIN Feedback f   ON c.complaint_id = f.complaint_id
            ORDER BY r.resolved_at DESC
            """,
            app_config=app.config,
        )
        _enrich_support_stats(q2_resolved)

        q3_above_avg = execute_query(
            """
            SELECT d.dept_name, COUNT(c.complaint_id) AS total_complaints
            FROM Department d
            INNER JOIN Student s   ON d.dept_id    = s.dept_id
            INNER JOIN Complaint c ON s.student_id = c.student_id
            GROUP BY d.dept_id, d.dept_name
            HAVING COUNT(c.complaint_id) > (
                SELECT AVG(dept_cnt) FROM (
                    SELECT COUNT(c2.complaint_id) AS dept_cnt
                    FROM Student s2
                    INNER JOIN Complaint c2 ON s2.student_id = c2.student_id
                    GROUP BY s2.dept_id
                ) AS dept_summary
            )
            ORDER BY total_complaints DESC
            """,
            app_config=app.config,
        )

        inst_avg_row = execute_query(
            """
            SELECT ROUND(AVG(dept_cnt), 2) AS inst_avg FROM (
                SELECT COUNT(c2.complaint_id) AS dept_cnt
                FROM Student s2
                INNER JOIN Complaint c2 ON s2.student_id = c2.student_id
                GROUP BY s2.dept_id
            ) AS dept_summary
            """,
            fetch="one",
            app_config=app.config,
        )
        institutional_avg = inst_avg_row["inst_avg"] if inst_avg_row and inst_avg_row["inst_avg"] is not None else 0.0

        q4_unassigned = execute_query(
            """
            SELECT c.complaint_id, c.title, c.submitted_at, cat.category_name, cat.priority_level
            FROM Complaint c
            INNER JOIN Category cat ON c.category_id = cat.category_id
            WHERE c.status = 'Pending'
              AND NOT EXISTS (
                  SELECT 1 FROM Assignment a WHERE a.complaint_id = c.complaint_id
              )
            ORDER BY c.submitted_at ASC
            """,
            app_config=app.config,
        )

        q5_avg_resolution = get_avg_resolution_by_category(app.config)

        q6_dept_ranking = execute_query(
            """
            SELECT d.dept_id, d.dept_name, d.hod_name,
                   COUNT(c.complaint_id) AS total_complaints,
                   SUM(CASE WHEN c.complaint_id IS NOT NULL AND c.status NOT IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS unresolved_count,
                   SUM(CASE WHEN c.complaint_id IS NOT NULL AND c.status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END) AS resolved_count
            FROM Department d
            LEFT JOIN Student s   ON d.dept_id    = s.dept_id
            LEFT JOIN Complaint c ON s.student_id = c.student_id
            GROUP BY d.dept_id, d.dept_name, d.hod_name
            ORDER BY total_complaints DESC, d.dept_name ASC
            """,
            app_config=app.config,
        )

        sp_results = call_unresolved_by_dept(sp_dept_id, app_config=app.config)
        explain_rows = get_explain_plan(app.config)

        return render_template(
            "admin_reports.html",
            departments=departments,
            sp_dept_id=sp_dept_id,
            sp_results=sp_results,
            q1_unresolved=q1_unresolved,
            q2_resolved=q2_resolved,
            q3_above_avg=q3_above_avg,
            institutional_avg=institutional_avg,
            q4_unassigned=q4_unassigned,
            q5_avg_resolution=q5_avg_resolution,
            q6_dept_ranking=q6_dept_ranking,
            explain_rows=explain_rows,
            overall_avg_hours=get_avg_resolution_hours_overall(app.config),
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
