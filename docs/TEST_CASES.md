# Manual Test Cases
| ID | Module | Scenario | Expected |
|---|---|---|---|
| TC-01 | Employees | Valid employee | 201 and listed |
| TC-02 | Employees | Duplicate email | 409 |
| TC-03 | Employees | Negative salary | 400 |
| TC-04 | Employees | Delete employee | 204 |
| TC-05 | Attendance | Mark present | 201 |
| TC-06 | Attendance | Duplicate date | 409 |
| TC-07 | Leave | Submit valid request | Pending |
| TC-08 | Leave | End date before start | 400 |
| TC-09 | Leave | Approve request | Approved |
| TC-10 | Payroll | Salary 25000 | Annual 300000 |
| TC-11 | Security | HTML in name | Render as text |
| TC-12 | API | Delete unknown ID | 404 |

## Defect template
ID | Title | Module | Severity | Steps | Expected | Actual | Status | Screenshot

Do not claim defects without reproducing them.
