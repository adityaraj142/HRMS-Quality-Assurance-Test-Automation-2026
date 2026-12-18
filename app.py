import os
import sqlite3
from datetime import date
from flask import Flask, jsonify, render_template, request, g

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get("HRMS_DB", "/tmp/hrms.sqlite3")

def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop("db", None)
    if conn:
        conn.close()

def init_db():
    db().executescript("""CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,department TEXT NOT NULL,salary REAL NOT NULL CHECK(salary>=0));
CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY AUTOINCREMENT,employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,day TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('Present','Absent')),UNIQUE(employee_id,day));
CREATE TABLE IF NOT EXISTS leaves(id INTEGER PRIMARY KEY AUTOINCREMENT,employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,start_date TEXT NOT NULL,end_date TEXT NOT NULL,reason TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Approved','Rejected')));""")
    db().commit()

@app.before_request
def setup():
    init_db()

def rows(query, args=()):
    return [dict(x) for x in db().execute(query, args).fetchall()]

def error(message, code=400):
    return jsonify(error=message), code

@app.get("/")
def home():
    return render_template("index.html")

@app.route("/api/employees", methods=["GET", "POST"])
def employees():
    if request.method == "GET":
        return jsonify(rows("SELECT * FROM employees ORDER BY id DESC"))
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    department = str(data.get("department", "")).strip()
    try:
        salary = float(data.get("salary", 0))
    except (ValueError, TypeError):
        return error("Salary must be a number")
    if not name or "@" not in email or not department or salary < 0:
        return error("Valid name, email, department and non-negative salary required")
    try:
        cur = db().execute("INSERT INTO employees(name,email,department,salary) VALUES(?,?,?,?)", (name, email, department, salary))
        db().commit()
    except sqlite3.IntegrityError:
        return error("Email already exists", 409)
    return jsonify(id=cur.lastrowid, name=name, email=email, department=department, salary=salary), 201

@app.delete("/api/employees/<int:employee_id>")
def delete_employee(employee_id):
    cur = db().execute("DELETE FROM employees WHERE id=?", (employee_id,))
    db().commit()
    return ("", 204) if cur.rowcount else error("Employee not found", 404)

@app.route("/api/attendance", methods=["GET", "POST"])
def attendance():
    if request.method == "GET":
        return jsonify(rows("SELECT a.*,e.name FROM attendance a JOIN employees e ON e.id=a.employee_id ORDER BY a.id DESC"))
    data = request.get_json(silent=True) or {}
    try:
        employee_id = int(data.get("employee_id"))
        day = date.fromisoformat(str(data.get("day"))).isoformat()
    except (ValueError, TypeError):
        return error("Valid employee and ISO date required")
    status = data.get("status")
    if status not in ("Present", "Absent"):
        return error("Invalid attendance status")
    try:
        cur = db().execute("INSERT INTO attendance(employee_id,day,status) VALUES(?,?,?)", (employee_id, day, status))
        db().commit()
    except sqlite3.IntegrityError:
        return error("Employee missing or attendance already marked", 409)
    return jsonify(id=cur.lastrowid), 201

@app.route("/api/leaves", methods=["GET", "POST"])
def leaves():
    if request.method == "GET":
        return jsonify(rows("SELECT l.*,e.name FROM leaves l JOIN employees e ON e.id=l.employee_id ORDER BY l.id DESC"))
    data = request.get_json(silent=True) or {}
    try:
        employee_id = int(data.get("employee_id"))
        start = date.fromisoformat(str(data.get("start_date")))
        end = date.fromisoformat(str(data.get("end_date")))
    except (ValueError, TypeError):
        return error("Valid employee and ISO dates required")
    if end < start or not str(data.get("reason", "")).strip():
        return error("Valid date range and reason required")
    try:
        cur = db().execute("INSERT INTO leaves(employee_id,start_date,end_date,reason) VALUES(?,?,?,?,?)", (employee_id, str(start), str(end), str(data["reason"]).strip(), "Pending"))
        db().commit()
    except sqlite3.IntegrityError:
        return error("Employee not found", 404)
    return jsonify(id=cur.lastrowid, status="Pending"), 201

@app.patch("/api/leaves/<int:leave_id>")
def update_leave(leave_id):
    status = (request.get_json(silent=True) or {}).get("status")
    if status not in ("Approved", "Rejected"):
        return error("Status must be Approved or Rejected")
    cur = db().execute("UPDATE leaves SET status=? WHERE id=?", (status, leave_id))
    db().commit()
    return jsonify(id=leave_id, status=status) if cur.rowcount else error("Leave not found", 404)

@app.get("/api/payroll")
def payroll():
    return jsonify(rows("SELECT id,name,department,salary AS monthly_salary,ROUND(salary*12,2) AS annual_salary FROM employees ORDER BY id DESC"))

@app.get("/health")
def health():
    return jsonify(status="ok")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
