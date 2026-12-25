
DROP DATABASE IF EXISTS employee_payroll_1;

CREATE DATABASE employee_payroll_1;
USE employee_payroll_1;

CREATE TABLE Departments (
    department_id INT PRIMARY KEY AUTO_INCREMENT,
    department_name VARCHAR(100) NOT NULL,
    manager_name VARCHAR(100)
);

INSERT INTO Departments (department_name, manager_name)
VALUES
('IT', 'Ali Khan'),
('HR', 'Ahmed Raza'),
('Finance', 'Sara Ahmed'),
('Marketing', 'Usman Malik');

CREATE TABLE Employees (
    employee_id INT PRIMARY KEY AUTO_INCREMENT,
    employee_name VARCHAR(100) NOT NULL,
    department_id INT,
    basic_salary DECIMAL(10,2),
    joining_date DATE,
    FOREIGN KEY (department_id)
    REFERENCES Departments(department_id)
);

INSERT INTO Employees
(employee_name, department_id, basic_salary, joining_date)
VALUES
('Rahul Sharma', 1, 50000, '2025-01-10'),
('Amit Kumar', 1, 45000, '2025-02-15'),
('Sara Khan', 2, 40000, '2025-03-20'),
('Ali Ahmed', 3, 55000, '2025-04-05'),
('Neha Patel', 4, 35000, '2025-05-12');

UPDATE Employees
SET basic_salary = 52000
WHERE employee_id = 1;

CREATE TABLE Attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT,
    attendance_date DATE,
    status VARCHAR(20),
    overtime_hours DECIMAL(5,2),
    FOREIGN KEY (employee_id)
    REFERENCES Employees(employee_id)
);

INSERT INTO Attendance
(employee_id, attendance_date, status, overtime_hours)

WITH RECURSIVE dates AS (
    SELECT DATE('2026-12-01') AS attendance_date

    UNION ALL

    SELECT attendance_date + INTERVAL 1 DAY
    FROM dates
    WHERE attendance_date < '2026-12-31'
)

SELECT
    Employees.employee_id,
    dates.attendance_date,

    CASE
        WHEN MOD(DAY(dates.attendance_date) + Employees.employee_id, 11) = 0
        THEN 'Absent'
        ELSE 'Present'
    END,

    CASE
        WHEN MOD(DAY(dates.attendance_date) + Employees.employee_id, 11) = 0
        THEN 0
        ELSE MOD(DAY(dates.attendance_date) + Employees.employee_id, 4)
    END

FROM Employees
CROSS JOIN dates
WHERE DAYOFWEEK(dates.attendance_date) <> 1
ORDER BY Employees.employee_id, dates.attendance_date;

CREATE TABLE Payroll (
    payroll_id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT,
    working_days INT,
    overtime_pay DECIMAL(10,2),
    bonus DECIMAL(10,2),
    deduction DECIMAL(10,2),
    net_salary DECIMAL(10,2),
    FOREIGN KEY (employee_id)
    REFERENCES Employees(employee_id)
);

INSERT INTO Payroll
(employee_id, working_days, overtime_pay, bonus, deduction, net_salary)

SELECT
    Employees.employee_id,

    SUM(CASE
        WHEN Attendance.status = 'Present' THEN 1
        ELSE 0
    END),

    SUM(Attendance.overtime_hours) * 200,

    1000,

    SUM(CASE
        WHEN Attendance.status = 'Absent' THEN 500
        ELSE 0
    END),

    ROUND(
        Employees.basic_salary *
        SUM(CASE
            WHEN Attendance.status = 'Present' THEN 1
            ELSE 0
        END) / COUNT(Attendance.attendance_id)
        + SUM(Attendance.overtime_hours) * 200
        + 1000
        - SUM(CASE
            WHEN Attendance.status = 'Absent' THEN 500
            ELSE 0
        END),
        2
    )

FROM Employees
INNER JOIN Attendance
ON Employees.employee_id = Attendance.employee_id
GROUP BY Employees.employee_id, Employees.basic_salary;

SHOW TABLES;

DESCRIBE Employees;
DESCRIBE Attendance;
DESCRIBE Payroll;

SELECT * FROM Departments;

SELECT * FROM Employees;

SELECT * FROM Attendance;

SELECT * FROM Payroll;

SELECT employee_name, basic_salary
FROM Employees;

SELECT *
FROM Employees
WHERE basic_salary > 40000;

SELECT *
FROM Employees
WHERE department_id = 1;

SELECT *
FROM Employees
WHERE employee_id = 1;

SELECT
    Employees.employee_name,
    Departments.department_name
FROM Employees
INNER JOIN Departments
ON Employees.department_id = Departments.department_id;

SELECT SUM(basic_salary) AS total_salary
FROM Employees;

SELECT AVG(basic_salary) AS average_salary
FROM Employees;

SELECT COUNT(*) AS total_employees
FROM Employees;

SELECT
    Departments.department_name,
    SUM(Employees.basic_salary) AS total_department_salary
FROM Employees
INNER JOIN Departments
ON Employees.department_id = Departments.department_id
GROUP BY Departments.department_name;

SELECT
    status,
    COUNT(*) AS total_records
FROM Attendance
GROUP BY status;

SELECT
    Employees.employee_name,
    Departments.department_name,
    Payroll.working_days,
    Payroll.overtime_pay,
    Payroll.bonus,
    Payroll.deduction,
    Payroll.net_salary
FROM Payroll
INNER JOIN Employees
ON Payroll.employee_id = Employees.employee_id
INNER JOIN Departments
ON Employees.department_id = Departments.department_id;

SELECT
    COUNT(*) AS total_attendance
FROM Attendance;

SELECT
    employee_id,
    COUNT(*) AS total_attendance_days
FROM Attendance
GROUP BY employee_id;

SELECT
    COUNT(*) AS total_sundays
FROM (
    SELECT DATE('2026-12-01') + INTERVAL n DAY AS holiday_date
    FROM (
        SELECT 0 AS n UNION ALL SELECT 1 UNION ALL SELECT 2
        UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5
        UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8
        UNION ALL SELECT 9 UNION ALL SELECT 10 UNION ALL SELECT 11
        UNION ALL SELECT 12 UNION ALL SELECT 13 UNION ALL SELECT 14
        UNION ALL SELECT 15 UNION ALL SELECT 16 UNION ALL SELECT 17
        UNION ALL SELECT 18 UNION ALL SELECT 19 UNION ALL SELECT 20
        UNION ALL SELECT 21 UNION ALL SELECT 22 UNION ALL SELECT 23
        UNION ALL SELECT 24 UNION ALL SELECT 25 UNION ALL SELECT 26
        UNION ALL SELECT 27 UNION ALL SELECT 28 UNION ALL SELECT 29
        UNION ALL SELECT 30
    ) AS days
) AS calendar
WHERE DAYOFWEEK(holiday_date) = 1;

SELECT
    Employees.employee_name,
    COUNT(Attendance.attendance_id) AS total_working_days,
    SUM(CASE
        WHEN Attendance.status = 'Present' THEN 1
        ELSE 0
    END) AS present_days,
    SUM(CASE
        WHEN Attendance.status = 'Absent' THEN 1
        ELSE 0
    END) AS absent_days
FROM Employees
INNER JOIN Attendance
ON Employees.employee_id = Attendance.employee_id
GROUP BY Employees.employee_id, Employees.employee_name;

SELECT
    Employees.employee_name,
    AVG(CASE
        WHEN Attendance.status = 'Present' THEN 1
        ELSE 0
    END) * 100 AS attendance_percentage
FROM Employees
INNER JOIN Attendance
ON Employees.employee_id = Attendance.employee_id
GROUP BY Employees.employee_id, Employees.employee_name;

SELECT
    Departments.department_name,
    SUM(Payroll.net_salary) AS total_salary_expenditure
FROM Payroll
INNER JOIN Employees
ON Payroll.employee_id = Employees.employee_id
INNER JOIN Departments
ON Employees.department_id = Departments.department_id
GROUP BY Departments.department_name;

SELECT COUNT(*) AS total_departments
FROM Departments;

SELECT COUNT(*) AS total_employees
FROM Employees;

SELECT COUNT(*) AS total_attendance_records
FROM Attendance;

SELECT COUNT(*) AS total_payroll_records
FROM Payroll;

SELECT
    (SELECT COUNT(*) FROM Departments) AS total_departments,
    (SELECT COUNT(*) FROM Employees) AS total_employees,
    (SELECT COUNT(*) FROM Attendance) AS total_attendance,
    (SELECT COUNT(*) FROM Payroll) AS total_payroll;
