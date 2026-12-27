# Website File Structure

**Project:** Student Grievance and Complaint Management System (`1BCS303`)  
**Stack:** HTML5, CSS3, Bootstrap 5, JavaScript, Python Flask, MySQL 8.0 / SQLite

```text
student-grievance-system/
│
├── app.py                        # Main Flask application (routes, RBAC, 70% closure logic, CRUD, reports)
├── config.py                     # Environment & DB engine configuration loader (SQLite / MySQL)
├── db.py                         # Unified relational DB layer (parameterized queries, transactions, error mapping)
├── init_db.py                    # CLI script to initialize/reset and seed SQLite or MySQL database
├── inspect_db.py                 # CLI utility to inspect tables, row counts, triggers, and run SQL queries
├── requirements.txt              # Python package dependencies (Flask, Werkzeug, python-dotenv, mysql-connector-python)
├── .env.example                  # Sample environment variables for switching between SQLite and MySQL
├── README.md                     # Setup guide, demo logins, and test commands
│
├── database/                     # Database DDL, seed data, SQL queries, and local SQLite file
│   ├── mysql_schema.sql          # MySQL 8.0 9-table 3NF schema, indexes, 3 triggers, and stored procedure
│   ├── mysql_seed.sql            # Seed data: 5 departments, 100 students, 6 categories, 5 staff, 10 tickets, 70 likes/confirmations
│   ├── mysql_queries.sql         # Chapter 5 SQL queries (JOINs, subqueries, aggregates, 70% readiness, EXPLAIN)
│   ├── sqlite_schema.sql         # 1:1 SQLite 3 schema with CHECK constraints, foreign keys, indexes, and triggers
│   └── grievance.db              # Generated local SQLite database file
│
├── templates/                    # Jinja2 + Bootstrap 5 HTML views
│   ├── base.html                 # Shared layout, role-aware navbar, flash alerts, footer
│   ├── index.html                # Home page with live complaint summary stats and role login links
│   ├── login.html                # Role-based login page (Student / Staff / Admin)
│   ├── register.html             # Student registration form (USN, department, semester, email, password)
│   ├── student_dashboard.html    # Raise ticket, My Tickets & All Campus Tickets, Like, Agree Resolved (70%), Feedback
│   ├── staff_dashboard.html      # Allocated tickets queue, mark In Progress, record atomic Resolution
│   ├── admin_dashboard.html      # Ticket queue, filters, Assign Staff modal, 70% Close gate, Delete
│   ├── admin_students.html       # Full 100-student directory with USN/name/department/semester search & filters
│   ├── admin_manage.html         # Admin CRUD tabs for Categories, Departments, and Staff
│   └── admin_reports.html        # Live SQL reporting tables with expandable SQL queries
│
├── static/                       # Front-end static assets
│   ├── css/
│   │   └── style.css             # Clean Bootstrap 5 styling overrides
│   └── js/
│       └── main.js               # Modal wiring and login role label sync
│
├── docs/                         # Project architecture & database design documentation
│   ├── FILE_STRUCTURE.md         # Website directory & module guide
│   ├── ER_DIAGRAM.md             # Mermaid ER diagram and 3NF relationship table
│   └── er_diagram.svg            # Vector ER diagram image for direct inclusion in reports
│
└── tests/                        # Automated DBMS verification suite
    └── test_dbms.py              # Unit, integration, edge-case, 100-student, and 70% closure gate tests
```
