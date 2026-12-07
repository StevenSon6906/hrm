from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.application.schemas import (
    HeadcountReportItem,
    HeadcountReportResponse,
    LeaveReportItem,
    LeaveReportResponse,
    PayrollReportItem,
    PayrollReportResponse,
)
from app.domain.enums import LeaveStatus
from app.infrastructure.models import Department, Employee, LeaveRequest, Payroll


class ReportBuilder:
    def __init__(self, db: Session) -> None:
        self._db = db
        self._department_id: int | None = None
        self._year: int | None = None
        self._month: int | None = None

    def filter_department(self, department_id: int | None) -> "ReportBuilder":
        self._department_id = department_id
        return self

    def set_period(self, year: int | None, month: int | None) -> "ReportBuilder":
        self._year = year
        self._month = month
        return self

    def build_headcount_report(self) -> HeadcountReportResponse:
        stmt = (
            select(
                Department.id,
                Department.name,
                func.count(Employee.id).label("emp_count"),
            )
            .outerjoin(Employee, Employee.department_id == Department.id)
            .group_by(Department.id, Department.name)
            .order_by(Department.name)
        )
        if self._department_id is not None:
            stmt = stmt.where(Department.id == self._department_id)

        rows = self._db.execute(stmt).all()
        items = [
            HeadcountReportItem(
                department_id=row.id,
                department_name=row.name,
                employee_count=int(row.emp_count),
            )
            for row in rows
        ]
        total = sum(item.employee_count for item in items)
        return HeadcountReportResponse(total_employees=total, items=items)

    def build_payroll_report(self) -> PayrollReportResponse:
        stmt = (
            select(
                Department.id,
                Department.name,
                func.count(Payroll.id).label("paid_count"),
                func.coalesce(func.sum(Payroll.total_amount), 0).label("total_cost"),
            )
            .join(Employee, Employee.department_id == Department.id)
            .join(Payroll, Payroll.employee_id == Employee.id)
            .group_by(Department.id, Department.name)
            .order_by(Department.name)
        )
        if self._department_id is not None:
            stmt = stmt.where(Department.id == self._department_id)
        if self._year is not None:
            stmt = stmt.where(Payroll.period_year == self._year)
        if self._month is not None:
            stmt = stmt.where(Payroll.period_month == self._month)

        rows = self._db.execute(stmt).all()
        items = [
            PayrollReportItem(
                department_id=row.id,
                department_name=row.name,
                employees_paid=int(row.paid_count),
                total_payroll_cost=Decimal(str(row.total_cost)).quantize(Decimal("0.01")),
            )
            for row in rows
        ]
        grand_total = sum((item.total_payroll_cost for item in items), Decimal("0.00"))
        return PayrollReportResponse(
            period_year=self._year,
            period_month=self._month,
            grand_total=grand_total,
            items=items,
        )

    def build_leaves_report(self) -> LeaveReportResponse:
        stmt = (
            select(LeaveRequest)
            .join(Employee, Employee.id == LeaveRequest.employee_id)
            .where(LeaveRequest.status == LeaveStatus.APPROVED)
        )
        if self._department_id is not None:
            stmt = stmt.where(Employee.department_id == self._department_id)

        leaves = self._db.scalars(stmt).all()
        grouped: dict = {}
        for leave in leaves:
            days = (leave.end_date - leave.start_date).days + 1
            entry = grouped.setdefault(leave.leave_type, {"count": 0, "days": 0})
            entry["count"] += 1
            entry["days"] += days

        items = [
            LeaveReportItem(
                leave_type=l_type,
                requests_count=data["count"],
                total_days=data["days"],
            )
            for l_type, data in grouped.items()
        ]
        return LeaveReportResponse(
            department_id=self._department_id,
            total_requests=len(leaves),
            items=items,
        )
