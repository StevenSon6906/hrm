from sqlalchemy.orm import Session
from app.application.schemas import (
    HeadcountReportResponse,
    LeaveReportResponse,
    PayrollReportResponse,
)
from app.domain.patterns.builder import ReportBuilder


class ReportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_headcount_report(self, department_id: int | None = None) -> HeadcountReportResponse:
        return (
            ReportBuilder(self.db)
            .filter_department(department_id)
            .build_headcount_report()
        )

    def get_payroll_report(
        self,
        year: int | None = None,
        month: int | None = None,
        department_id: int | None = None,
    ) -> PayrollReportResponse:
        return (
            ReportBuilder(self.db)
            .filter_department(department_id)
            .set_period(year, month)
            .build_payroll_report()
        )

    def get_leaves_report(self, department_id: int | None = None) -> LeaveReportResponse:
        return (
            ReportBuilder(self.db)
            .filter_department(department_id)
            .build_leaves_report()
        )
