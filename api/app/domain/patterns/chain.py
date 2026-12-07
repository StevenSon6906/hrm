from abc import ABC, abstractmethod
from app.domain.enums import LeaveStatus, RoleName
from app.domain.patterns.observer import NotificationSubject
from app.domain.patterns.state import get_leave_state
from app.infrastructure.models import LeaveRequest, User


class ApprovalPermissionError(PermissionError):
    pass


class ApprovalHandler(ABC):
    def __init__(self, notifier: NotificationSubject) -> None:
        self._next_handler: ApprovalHandler | None = None
        self._notifier = notifier

    def set_next(self, handler: "ApprovalHandler") -> "ApprovalHandler":
        self._next_handler = handler
        return handler

    @abstractmethod
    def handle(self, request: LeaveRequest, actor: User, approve: bool) -> LeaveRequest:
        raise NotImplementedError


class DepartmentManagerHandler(ApprovalHandler):
    def handle(self, request: LeaveRequest, actor: User, approve: bool) -> LeaveRequest:
        if request.status == LeaveStatus.NEW:
            state = get_leave_state(request.status)
            if approve:
                state.approve(request)
                self._notifier.notify(
                    "LEAVE_MANAGER_APPROVED",
                    {"message": f"Leave #{request.id} passed manager review -> awaiting HR"},
                )
            else:
                state.reject(request)
                self._notifier.notify(
                    "LEAVE_REJECTED",
                    {"message": f"Leave #{request.id} rejected at manager step"},
                )
            return request

        if self._next_handler:
            return self._next_handler.handle(request, actor, approve)
        raise ApprovalPermissionError("No handler available for current leave state")


class HRManagerHandler(ApprovalHandler):
    def handle(self, request: LeaveRequest, actor: User, approve: bool) -> LeaveRequest:
        if request.status == LeaveStatus.MANAGER_APPROVED:
            if actor.role.name not in (RoleName.HR, RoleName.ADMIN):
                raise ApprovalPermissionError("Only HR or Admin can perform final approval")

            state = get_leave_state(request.status)
            if approve:
                state.approve(request)
                self._notifier.notify(
                    "LEAVE_APPROVED",
                    {"message": f"Leave #{request.id} finally approved by HR"},
                )
            else:
                state.reject(request)
                self._notifier.notify(
                    "LEAVE_REJECTED",
                    {"message": f"Leave #{request.id} rejected by HR"},
                )
            return request

        if self._next_handler:
            return self._next_handler.handle(request, actor, approve)
        raise ApprovalPermissionError("Leave request cannot be processed at this stage")


def build_approval_chain(notifier: NotificationSubject) -> ApprovalHandler:
    manager_step = DepartmentManagerHandler(notifier)
    hr_step = HRManagerHandler(notifier)
    manager_step.set_next(hr_step)
    return manager_step
