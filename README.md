# HRMS Quality Assurance & Test Automation (2026)

PeoplePulse is a Flask + SQLite HRMS demonstration project covering employee records, attendance, leave approvals, and payroll summaries.

## Features
- Employee create/list/delete, input validation and duplicate email handling
- Attendance tracking with duplicate-date prevention
- Leave requests with approval and rejection
- Monthly and annual gross payroll overview
- REST API, manual test cases, SQL validation and pytest API automation

## Tech stack
Python, Flask, SQLite, HTML/CSS/JavaScript, pytest, Selenium (Python).

## Local setup
```bash
python -m venv .venv
# Activate environment, then:
pip install -r requirements.txt
python app.py
pytest -v
```
Open http://localhost:5000. For browser smoke tests, install Chrome and run `pytest automation/ -v` while the app is running.

## API
`GET /health`; `GET/POST /api/employees`; `DELETE /api/employees/{id}`; `GET/POST /api/attendance`; `GET/POST /api/leaves`; `PATCH /api/leaves/{id}`; `GET /api/payroll`.

## Deployment
Dockerfile included for a container hosting provider. SQLite data defaults to `/tmp/hrms.sqlite3` and is ephemeral on many hosts. This is a portfolio demo, not a production HRMS: no login, access controls, tax/deduction engine, or durable cloud database. Tests and deployment should be verified before claiming completion. Selenium automation here is Python, not Java.
