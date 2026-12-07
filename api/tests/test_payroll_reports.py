from datetime import date
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.domain.enums import LeaveStatus, LeaveType, RoleName, SalaryType
from app.domain.patterns.builder import ReportBuilder
from app.domain.patterns.strategy import get_payroll_strategy
from app.infrastructure.database import Base
from app.infrastructure.models import (
    Department,
    Employee,
    LeaveRequest,
    Payroll,
    Position,
    Role,
    User,
)


def test_salary_strategies():
    fixed_pos = Position(title="QA", base_salary=Decimal("2000.00"), hourly_rate=Decimal("0.00"), salary_type=SalaryType.FIXED)
    hourly_pos = Position(title="Support", base_salary=Decimal("0.00"), hourly_rate=Decimal("15.50"), salary_type=SalaryType.HOURLY)

    emp_fixed = Employee(first_name="A", last_name="B", user_id=1, department_id=1, position_id=1)
    emp_fixed.position = fixed_pos

    emp_hourly = Employee(first_name="C", last_name="D", user_id=2, department_id=1, position_id=2)
    emp_hourly.position = hourly_pos

    assert get_payroll_strategy(SalaryType.FIXED).calculate(emp_fixed, Decimal("120.00")) == Decimal("2000.00")
    assert get_payroll_strategy(SalaryType.HOURLY).calculate(emp_hourly, Decimal("100.00")) == Decimal("1550.00")


def test_report_builder_three_reports():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    role = Role(name=RoleName.EMPLOYEE)
    dept = Department(name="IT")
    pos = Position(title="Dev", base_salary=Decimal("2500.00"), hourly_rate=Decimal("0.00"), salary_type=SalaryType.FIXED)
    db.add_all([role, dept, pos])
    db.commit()

    user = User(email="dev@test.com", hashed_password="x", role_id=role.id)
    db.add(user)
    db.commit()

    emp = Employee(
        user_id=user.id,
        first_name="Taras",
        last_name="Shevchenko",
        department_id=dept.id,
        position_id=pos.id,
    )
    db.add(emp)
    db.commit()

    db.add(
        Payroll(
            employee_id=emp.id,
            period_year=2026,
            period_month=12,
            worked_hours=Decimal("160.00"),
            base_amount=Decimal("2500.00"),
            bonus=Decimal("200.00"),
            total_amount=Decimal("2700.00"),
        )
    )
    db.add(
        LeaveRequest(
            employee_id=emp.id,
            leave_type=LeaveType.VACATION,
            start_date=date(2026, 12, 10),
            end_date=date(2026, 12, 14),
            reason="Rest",
            status=LeaveStatus.APPROVED,
        )
    )
    db.commit()

    headcount = ReportBuilder(db).build_headcount_report()
    assert headcount.total_employees == 1

    payroll_rep = ReportBuilder(db).set_period(2026, 12).build_payroll_report()
    assert payroll_rep.grand_total == Decimal("2700.00")

    leaves_rep = ReportBuilder(db).filter_department(dept.id).build_leaves_report()
    assert leaves_rep.total_requests == 1
    assert leaves_rep.items[0].total_days == 5
