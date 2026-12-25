import calendar
from datetime import date, datetime
from getpass import getpass

import matplotlib.pyplot as plt
import mysql.connector

password = getpass("Enter MySQL password: ")

con = mysql.connector.connect(
    host="localhost",
    user="root",
    password=password,
    database="employee_payroll_1"
)
cur = con.cursor(buffered=True)

cur.execute("SHOW COLUMNS FROM Payroll LIKE 'pay_month'")
if cur.fetchone() is None:
    cur.execute("ALTER TABLE Payroll ADD COLUMN pay_month CHAR(7)")
    cur.execute("UPDATE Payroll SET pay_month = '2026-12'")
    con.commit()


def get_number(message, default=None):
    while True:
        value = input(message).strip()
        if value == "" and default is not None:
            return default
        try:
            number = float(value)
            if 0 <= number <= 10000000:
                return number
        except ValueError:
            pass
        print("Please enter a valid number")


def get_month():
    while True:
        month = input("Enter month (YYYY-MM): ").strip()
        try:
            return datetime.strptime(month, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("Wrong format, example 2026-12")


def get_employee():
    emp_id = int(get_number("Enter employee ID: "))
    cur.execute("SELECT employee_id, employee_name, basic_salary FROM Employees WHERE employee_id = %s", (emp_id,))
    employee = cur.fetchone()
    if employee is None:
        print("Employee not found")
    return employee


def add_employee():
    cur.execute("SELECT department_id, department_name FROM Departments")
    departments = cur.fetchall()
    ids = []
    for d in departments:
        print(d[0], d[1])
        ids.append(d[0])

    name = input("Enter employee name: ").strip()
    dept_id = int(get_number("Enter department ID: "))
    salary = get_number("Enter basic salary: ")

    if name == "" or len(name) > 100 or dept_id not in ids or salary <= 0:
        print("Invalid details, employee not added")
        return

    cur.execute("INSERT INTO Employees (employee_name, department_id, basic_salary, joining_date) VALUES (%s, %s, %s, %s)",
                (name, dept_id, salary, date.today()))
    con.commit()
    print("Employee added with ID", cur.lastrowid)


def view_employees():
    cur.execute("""SELECT e.employee_id, e.employee_name, d.department_name, e.basic_salary
                   FROM Employees e
                   INNER JOIN Departments d ON e.department_id = d.department_id
                   ORDER BY e.employee_id""")
    print(f"\n{'ID':<5}{'Name':<20}{'Department':<15}{'Salary':>10}")
    for row in cur.fetchall():
        print(f"{row[0]:<5}{row[1]:<20}{row[2]:<15}{row[3]:>10}")


def mark_attendance():
    employee = get_employee()
    if employee is None:
        return

    text = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
    try:
        day = datetime.strptime(text, "%Y-%m-%d").date() if text else date.today()
    except ValueError:
        print("Wrong date format")
        return

    if day > date.today():
        print("Cannot mark attendance for a future date")
        return
    if day.weekday() == 6:
        print("Sunday is a holiday")
        return

    choice = input("P = Present, A = Absent, H = Half Day, L = Leave: ").strip().upper()
    if choice == "P":
        status = "Present"
    elif choice == "A":
        status = "Absent"
    elif choice == "H":
        status = "Half Day"
    elif choice == "L":
        status = "Leave"
    else:
        print("Invalid choice")
        return

    overtime = 0
    if status == "Present":
        overtime = get_number("Enter overtime hours (Enter for 0): ", 0)
        if overtime > 16:
            print("Overtime cannot be more than 16 hours")
            return

    cur.execute("SELECT attendance_id FROM Attendance WHERE employee_id = %s AND attendance_date = %s",
                (employee[0], day))
    record = cur.fetchone()

    if record:
        cur.execute("UPDATE Attendance SET status = %s, overtime_hours = %s WHERE attendance_id = %s",
                    (status, overtime, record[0]))
    else:
        cur.execute("INSERT INTO Attendance (employee_id, attendance_date, status, overtime_hours) VALUES (%s, %s, %s, %s)",
                    (employee[0], day, status, overtime))
    con.commit()
    print("Attendance saved")


def calculate_salary():
    employee = get_employee()
    if employee is None:
        return

    emp_id = employee[0]
    name = employee[1]
    basic = float(employee[2])
    month = get_month()

    cur.execute("SELECT status, overtime_hours FROM Attendance WHERE employee_id = %s AND DATE_FORMAT(attendance_date, '%Y-%m') = %s",
                (emp_id, month))
    records = cur.fetchall()
    if len(records) == 0:
        print("No attendance found for this month")
        return

    present = 0
    absent = 0
    paid_days = 0
    overtime_hours = 0

    for status, hours in records:
        overtime_hours += float(hours or 0)
        if status == "Present":
            present += 1
            paid_days += 1
        elif status == "Half Day":
            paid_days += 0.5
        elif status == "Leave":
            paid_days += 1
        else:
            absent += 1

    year, mon = map(int, month.split("-"))
    working_days = 0
    for d in range(1, calendar.monthrange(year, mon)[1] + 1):
        if date(year, mon, d).weekday() != 6:
            working_days += 1

    paid_days = min(paid_days, working_days)

    bonus = get_number("Enter bonus (Enter for 1000): ", 1000)
    other = get_number("Enter other deductions (Enter for 0): ", 0)

    overtime_pay = overtime_hours * 200
    deduction = absent * 500 + other
    net_salary = basic * paid_days / working_days + overtime_pay + bonus - deduction
    net_salary = round(max(net_salary, 0), 2)

    cur.execute("SELECT payroll_id FROM Payroll WHERE employee_id = %s AND pay_month = %s", (emp_id, month))
    record = cur.fetchone()

    if record:
        cur.execute("UPDATE Payroll SET working_days = %s, overtime_pay = %s, bonus = %s, deduction = %s, net_salary = %s WHERE payroll_id = %s",
                    (present, overtime_pay, bonus, deduction, net_salary, record[0]))
    else:
        cur.execute("INSERT INTO Payroll (employee_id, working_days, overtime_pay, bonus, deduction, net_salary, pay_month) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (emp_id, present, overtime_pay, bonus, deduction, net_salary, month))
    con.commit()

    print("\n----- Salary Slip -----")
    print("Name         :", name)
    print("Month        :", month)
    print("Basic Salary :", basic)
    print("Paid Days    :", paid_days, "of", working_days)
    print("Overtime Pay :", overtime_pay)
    print("Bonus        :", bonus)
    print("Deduction    :", deduction)
    print("Net Salary   :", net_salary)


def view_payroll():
    month = get_month()
    cur.execute("""SELECT e.employee_name, d.department_name, p.working_days, p.net_salary
                   FROM Payroll p
                   INNER JOIN Employees e ON p.employee_id = e.employee_id
                   INNER JOIN Departments d ON e.department_id = d.department_id
                   WHERE p.pay_month = %s""", (month,))
    print(f"\n{'Name':<20}{'Department':<15}{'Present':>8}{'Net Salary':>14}")
    for row in cur.fetchall():
        print(f"{row[0]:<20}{row[1]:<15}{row[2]:>8}{row[3]:>14}")


def salary_data(month):
    cur.execute("""SELECT d.department_name, SUM(p.net_salary), AVG(p.net_salary)
                   FROM Payroll p
                   INNER JOIN Employees e ON p.employee_id = e.employee_id
                   INNER JOIN Departments d ON e.department_id = d.department_id
                   WHERE p.pay_month = %s
                   GROUP BY d.department_name""", (month,))
    return cur.fetchall()


def attendance_data(month):
    cur.execute("""SELECT d.department_name,
                          AVG(CASE a.status WHEN 'Absent' THEN 0 WHEN 'Half Day' THEN 0.5 ELSE 1 END) * 100
                   FROM Attendance a
                   INNER JOIN Employees e ON a.employee_id = e.employee_id
                   INNER JOIN Departments d ON e.department_id = d.department_id
                   WHERE DATE_FORMAT(a.attendance_date, '%Y-%m') = %s
                   GROUP BY d.department_name""", (month,))
    return cur.fetchall()


def department_report():
    month = get_month()

    print("\nDepartment wise salary")
    for name, total, average in salary_data(month):
        print(f"{name:<15} Total: {total:.2f}   Average: {average:.2f}")

    print("\nDepartment wise attendance")
    for name, percent in attendance_data(month):
        print(f"{name:<15} {percent:.2f}%")


def show_charts():
    month = get_month()
    salary = salary_data(month)
    attendance = attendance_data(month)

    if not salary or not attendance:
        print("No data for this month")
        return

    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.bar([row[0] for row in salary], [float(row[1]) for row in salary], color="steelblue")
    plt.title("Department-wise Salary Expenditure")
    plt.xlabel("Department")
    plt.ylabel("Total Salary")

    plt.subplot(1, 2, 2)
    plt.bar([row[0] for row in attendance], [float(row[1]) for row in attendance], color="seagreen")
    plt.title("Average Employee Attendance")
    plt.xlabel("Department")
    plt.ylabel("Attendance (%)")
    plt.ylim(0, 100)

    plt.tight_layout()
    plt.savefig("payroll_charts.png")
    plt.show()


while True:
    print("\n===== Employee Payroll System =====")
    print("1. Add Employee")
    print("2. View Employees")
    print("3. Mark Attendance")
    print("4. Calculate Salary")
    print("5. View Payroll")
    print("6. Department Report")
    print("7. Show Charts")
    print("8. Exit")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        add_employee()
    elif choice == "2":
        view_employees()
    elif choice == "3":
        mark_attendance()
    elif choice == "4":
        calculate_salary()
    elif choice == "5":
        view_payroll()
    elif choice == "6":
        department_report()
    elif choice == "7":
        show_charts()
    elif choice == "8":
        break
    else:
        print("Invalid choice")

cur.close()
con.close()
