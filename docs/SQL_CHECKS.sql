-- SQLite validation queries
SELECT department,COUNT(*) AS headcount FROM employees GROUP BY department;
SELECT e.name,a.day,a.status FROM employees e JOIN attendance a ON e.id=a.employee_id;
SELECT e.name,l.start_date,l.end_date,l.status FROM employees e JOIN leaves l ON e.id=l.employee_id;
SELECT name,salary,ROUND(salary*12,2) AS annual_salary FROM employees;
