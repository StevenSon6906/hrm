from collections.abc import Sequence
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import LeaveRequestCreate
from app.domain.enums import LeaveStatus, LeaveType
from app.domain.patterns.chain import ApprovalPermissionError, build_approval_chain
from app.domain.patterns.observer import notification_subject
from app.domain.patterns.state import DomainStateError, get_leave_state
from app.infrastructure.models import LeaveRequest, User
from app.infrastructure.repositories import EmployeeRepository, LeaveRequestRepository


class LeaveService:
    def __init__(self, db: Session) -> None:
        self.leaves = LeaveRequestRepository(db)
        self.employees = EmployeeRepository(db)

    def submit_leave(self, user_id: int, payload: LeaveRequestCreate) -> LeaveRequest:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")

        if self.leaves.has_overlapping_leave(employee.id, payload.start_date, payload.end_date):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Leave dates overlap with an existing request",
            )

        requested_days = (payload.end_date - payload.start_date).days + 1
        if payload.leave_type == LeaveType.VACATION and requested_days > employee.vacation_days_balance:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient vacation days balance",
            )

        leave = LeaveRequest(
            employee_id=employee.id,
            leave_type=payload.leave_type,
            start_date=payload.start_date,
            end_date=payload.end_date,
            reason=payload.reason,
        )
        get_leave_state(LeaveStatus.NEW).submit(leave)
        created = self.leaves.add(leave)

        notification_subject.notify(
            "LEAVE_SUBMITTED",
            {"message": f"Employee #{employee.id} submitted {leave.leave_type.value} request #{created.id}"},
        )
        return created

    def process_leave(self, request_id: int, actor: User, approve: bool) -> LeaveRequest:
        leave = self.leaves.get_by_id(request_id)
        if not leave:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave request not found")

        chain = build_approval_chain(notification_subject)
        try:
            chain.handle(leave, actor, approve)
        except ApprovalPermissionError as exc:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
        except DomainStateError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        if leave.status == LeaveStatus.APPROVED and leave.leave_type == LeaveType.VACATION:
            employee = self.employees.get_by_id(leave.employee_id)
            if employee:
                days = (leave.end_date - leave.start_date).days + 1
                if days > employee.vacation_days_balance:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Insufficient vacation days balance at approval time",
                    )
                employee.vacation_days_balance -= days
                self.employees.update(employee)

        return self.leaves.update(leave)

    def list_my_leaves(self, user_id: int) -> Sequence[LeaveRequest]:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")
        return self.leaves.list_by_employee(employee.id)

    def list_pending_leaves(self) -> Sequence[LeaveRequest]:
        return self.leaves.list_pending()

    def list_all_leaves(self) -> Sequence[LeaveRequest]:
        return self.leaves.list_all()
