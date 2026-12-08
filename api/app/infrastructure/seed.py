from datetime import date, datetime, timedelta
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.domain.enums import (
    CandidateStage,
    DocumentType,
    LeaveStatus,
    LeaveType,
    RoleName,
    SalaryType,
)
from app.infrastructure.models import (
    Attendance,
    Candidate,
    Department,
    Document,
    Employee,
    LeaveRequest,
    Payroll,
    Position,
    Role,
    User,
    Vacancy,
)
from app.infrastructure.security import get_password_hash


def seed_demo_data(db: Session) -> None:
    existing_admin = db.scalar(select(User).where(User.email == "admin.demo@example.com"))
    if existing_admin:
        return

    roles = {r.name: r for r in db.scalars(select(Role)).all()}
    if not roles:
        return

    eng_dept = Department(name="Engineering", description="Software development and QA")
    hr_dept = Department(name="Human Resources", description="People operations and recruiting")
    ops_dept = Department(name="Operations", description="Customer support and infrastructure")
    db.add_all([eng_dept, hr_dept, ops_dept])
    db.flush()

    pos_dev = Position(
        title="Software Engineer",
        base_salary=Decimal("3600.00"),
        hourly_rate=Decimal("22.50"),
        salary_type=SalaryType.FIXED,
    )
    pos_hr = Position(
        title="HR Manager",
        base_salary=Decimal("2500.00"),
        hourly_rate=Decimal("16.00"),
        salary_type=SalaryType.FIXED,
    )
    pos_support = Position(
        title="Support Specialist",
        base_salary=Decimal("0.00"),
        hourly_rate=Decimal("15.00"),
        salary_type=SalaryType.HOURLY,
    )
    db.add_all([pos_dev, pos_hr, pos_support])
    db.flush()

    admin_user = User(
        email="admin.demo@example.com",
        hashed_password=get_password_hash("Admin123!"),
        role_id=roles[RoleName.ADMIN].id,
    )
    hr_user = User(
        email="hr.demo@example.com",
        hashed_password=get_password_hash("HrDemo123!"),
        role_id=roles[RoleName.HR].id,
    )
    emp_user = User(
        email="employee.demo@example.com",
        hashed_password=get_password_hash("EmpDemo123!"),
        role_id=roles[RoleName.EMPLOYEE].id,
    )
    hourly_user = User(
        email="support.demo@example.com",
        hashed_password=get_password_hash("EmpDemo123!"),
        role_id=roles[RoleName.EMPLOYEE].id,
    )
    db.add_all([admin_user, hr_user, emp_user, hourly_user])
    db.flush()

    emp_admin = Employee(
        user_id=admin_user.id,
        first_name="Oksana",
        last_name="Melnyk",
        phone="+380671112233",
        hire_date=date(2024, 3, 10),
        department_id=ops_dept.id,
        position_id=pos_dev.id,
        vacation_days_balance=24,
    )
    emp_hr = Employee(
        user_id=hr_user.id,
        first_name="Iryna",
        last_name="Kovalenko",
        phone="+380672223344",
        hire_date=date(2024, 5, 15),
        department_id=hr_dept.id,
        position_id=pos_hr.id,
        vacation_days_balance=22,
    )
    emp_dev = Employee(
        user_id=emp_user.id,
        first_name="Taras",
        last_name="Shevchenko",
        phone="+380673334455",
        hire_date=date(2025, 1, 12),
        department_id=eng_dept.id,
        position_id=pos_dev.id,
        vacation_days_balance=20,
    )
    emp_support = Employee(
        user_id=hourly_user.id,
        first_name="Andrii",
        last_name="Bondarenko",
        phone="+380674445566",
        hire_date=date(2025, 6, 1),
        department_id=ops_dept.id,
        position_id=pos_support.id,
        vacation_days_balance=24,
    )
    db.add_all([emp_admin, emp_hr, emp_dev, emp_support])
    db.flush()

    today = date.today()
    yesterday = today - timedelta(days=1)
    db.add_all(
        [
            Attendance(
                employee_id=emp_dev.id,
                work_date=yesterday,
                check_in=datetime.combine(yesterday, datetime.min.time()) + timedelta(hours=9),
                check_out=datetime.combine(yesterday, datetime.min.time()) + timedelta(hours=17),
                scheduled_hours=Decimal("8.00"),
            ),
            Attendance(
                employee_id=emp_support.id,
                work_date=yesterday,
                check_in=datetime.combine(yesterday, datetime.min.time()) + timedelta(hours=10),
                check_out=datetime.combine(yesterday, datetime.min.time()) + timedelta(hours=18),
                scheduled_hours=Decimal("8.00"),
            ),
        ]
    )

    db.add_all(
        [
            LeaveRequest(
                employee_id=emp_dev.id,
                leave_type=LeaveType.VACATION,
                start_date=today + timedelta(days=14),
                end_date=today + timedelta(days=18),
                reason="Annual summer rest",
                status=LeaveStatus.NEW,
                current_approver_role="DepartmentManager",
            ),
            LeaveRequest(
                employee_id=emp_support.id,
                leave_type=LeaveType.SICK,
                start_date=today - timedelta(days=10),
                end_date=today - timedelta(days=8),
                reason="Seasonal flu recovery",
                status=LeaveStatus.APPROVED,
                current_approver_role="None",
            ),
        ]
    )

    vacancy = Vacancy(
        title="Python Backend Developer",
        department_id=eng_dept.id,
        position_id=pos_dev.id,
        description="FastAPI, SQLAlchemy, MySQL and Docker experience.",
        is_open=True,
    )
    db.add(vacancy)
    db.flush()

    db.add_all(
        [
            Candidate(
                vacancy_id=vacancy.id,
                full_name="Maksym Boyko",
                email="maksym.boyko@example.com",
                phone="+380501234567",
                stage=CandidateStage.INTERVIEW,
                notes="Strong Python and OOP fundamentals",
            ),
            Candidate(
                vacancy_id=vacancy.id,
                full_name="Sofiia Tkachenko",
                email="sofiia.tkachenko@example.com",
                phone="+380509876543",
                stage=CandidateStage.NEW,
                notes="2 years of REST API experience",
            ),
        ]
    )

    db.add(
        Document(
            employee_id=emp_dev.id,
            doc_type=DocumentType.CONTRACT,
            title=f"Employment Contract - {emp_dev.first_name} {emp_dev.last_name}",
            content=(
                f"EMPLOYMENT CONTRACT\n"
                f"Employee: {emp_dev.first_name} {emp_dev.last_name}\n"
                f"Position: {pos_dev.title}\n"
                f"Hire Date: {emp_dev.hire_date}\n"
                f"Compensation: ${pos_dev.base_salary} ({pos_dev.salary_type.value})"
            ),
        )
    )

    db.add_all(
        [
            Payroll(
                employee_id=emp_dev.id,
                period_year=today.year,
                period_month=today.month,
                worked_hours=Decimal("160.00"),
                base_amount=Decimal("3600.00"),
                bonus=Decimal("250.00"),
                total_amount=Decimal("3850.00"),
            ),
            Payroll(
                employee_id=emp_support.id,
                period_year=today.year,
                period_month=today.month,
                worked_hours=Decimal("152.00"),
                base_amount=Decimal("2280.00"),
                bonus=Decimal("100.00"),
                total_amount=Decimal("2380.00"),
            ),
        ]
    )

    db.commit()
