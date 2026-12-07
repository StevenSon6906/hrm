from sqlalchemy.orm import Session
from app.application.attendance_service import AttendanceService
from app.application.document_service import DocumentService
from app.application.employee_service import EmployeeService
from app.application.leave_service import LeaveService
from app.application.payroll_service import PayrollService
from app.application.recruitment_service import RecruitmentService
from app.application.report_service import ReportService
from app.application.schemas import (
    DocumentGenerateRequest,
    LeaveRequestCreate,
    PayrollRunRequest,
)
from app.infrastructure.models import Document, LeaveRequest, Payroll, User


class HRMFacade:
    def __init__(self, db: Session) -> None:
        self.employees = EmployeeService(db)
        self.attendance = AttendanceService(db)
        self.leaves = LeaveService(db)
        self.recruitment = RecruitmentService(db)
        self.documents = DocumentService(db)
        self.payroll = PayrollService(db)
        self.reports = ReportService(db)

    def submit_leave(self, user_id: int, payload: LeaveRequestCreate) -> LeaveRequest:
        return self.leaves.submit_leave(user_id, payload)

    def approve_leave(self, request_id: int, actor: User) -> LeaveRequest:
        return self.leaves.process_leave(request_id, actor, approve=True)

    def reject_leave(self, request_id: int, actor: User) -> LeaveRequest:
        return self.leaves.process_leave(request_id, actor, approve=False)

    def generate_document(self, payload: DocumentGenerateRequest) -> Document:
        return self.documents.generate_document(payload)

    def run_payroll(self, payload: PayrollRunRequest) -> Payroll:
        return self.payroll.calculate_payroll(payload)

    def build_report(
        self,
        report_type: str,
        department_id: int | None = None,
        year: int | None = None,
        month: int | None = None,
    ):
        if report_type == "headcount":
            return self.reports.get_headcount_report(department_id)
        if report_type == "payroll":
            return self.reports.get_payroll_report(year, month, department_id)
        return self.reports.get_leaves_report(department_id)
