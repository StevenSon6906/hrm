from collections.abc import Sequence
from decimal import Decimal
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import PayrollRunRequest
from app.domain.enums import SalaryType
from app.domain.patterns.strategy import get_payroll_strategy
from app.infrastructure.models import Payroll
from app.infrastructure.repositories import AttendanceRepository, EmployeeRepository, PayrollRepository


class PayrollService:
    def __init__(self, db: Session) -> None:
        self.payrolls = PayrollRepository(db)
        self.employees = EmployeeRepository(db)
        self.attendance = AttendanceRepository(db)

    def calculate_payroll(self, payload: PayrollRunRequest) -> Payroll:
        employee = self.employees.get_by_id(payload.employee_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        existing = self.payrolls.get_by_employee_and_period(
            employee.id, payload.period_year, payload.period_month
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Payroll already calculated for this period",
            )

        records = self.attendance.list_by_employee_and_month(
            employee.id, payload.period_year, payload.period_month
        )
        worked_hours = Decimal("0.00")
        for rec in records:
            if rec.check_out and rec.check_in:
                diff_seconds = (rec.check_out - rec.check_in).total_seconds()
                worked_hours += Decimal(str(max(diff_seconds / 3600.0, 0.0)))
            else:
                worked_hours += Decimal(rec.scheduled_hours)

        worked_hours = worked_hours.quantize(Decimal("0.01"))
        salary_type = employee.position.salary_type if employee.position else SalaryType.FIXED
        strategy = get_payroll_strategy(salary_type)
        base_amount = strategy.calculate(employee, worked_hours)
        total_amount = (base_amount + payload.bonus).quantize(Decimal("0.01"))

        payroll = Payroll(
            employee_id=employee.id,
            period_year=payload.period_year,
            period_month=payload.period_month,
            worked_hours=worked_hours,
            base_amount=base_amount,
            bonus=payload.bonus,
            total_amount=total_amount,
        )
        return self.payrolls.add(payroll)

    def list_my_payrolls(self, user_id: int) -> Sequence[Payroll]:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")
        return self.payrolls.list_by_employee(employee.id)

    def list_all_payrolls(self) -> Sequence[Payroll]:
        return self.payrolls.list_all()
