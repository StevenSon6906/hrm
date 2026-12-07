from abc import ABC, abstractmethod
from app.domain.enums import CandidateStage, LeaveStatus
from app.infrastructure.models import Candidate, LeaveRequest


class DomainStateError(ValueError):
    pass


class LeaveState(ABC):
    @abstractmethod
    def submit(self, request: LeaveRequest) -> None:
        raise NotImplementedError

    @abstractmethod
    def approve(self, request: LeaveRequest) -> None:
        raise NotImplementedError

    @abstractmethod
    def reject(self, request: LeaveRequest) -> None:
        raise NotImplementedError


class NewLeaveState(LeaveState):
    def submit(self, request: LeaveRequest) -> None:
        request.status = LeaveStatus.NEW
        request.current_approver_role = "DepartmentManager"

    def approve(self, request: LeaveRequest) -> None:
        request.status = LeaveStatus.MANAGER_APPROVED
        request.current_approver_role = "HR"

    def reject(self, request: LeaveRequest) -> None:
        request.status = LeaveStatus.REJECTED
        request.current_approver_role = "None"


class ManagerApprovedLeaveState(LeaveState):
    def submit(self, request: LeaveRequest) -> None:
        raise DomainStateError("Leave request is already submitted")

    def approve(self, request: LeaveRequest) -> None:
        request.status = LeaveStatus.APPROVED
        request.current_approver_role = "None"

    def reject(self, request: LeaveRequest) -> None:
        request.status = LeaveStatus.REJECTED
        request.current_approver_role = "None"


class ApprovedLeaveState(LeaveState):
    def submit(self, request: LeaveRequest) -> None:
        raise DomainStateError("Approved leave request cannot be re-submitted")

    def approve(self, request: LeaveRequest) -> None:
        raise DomainStateError("Leave request is already approved")

    def reject(self, request: LeaveRequest) -> None:
        raise DomainStateError("Approved leave request cannot be rejected")


class RejectedLeaveState(LeaveState):
    def submit(self, request: LeaveRequest) -> None:
        raise DomainStateError("Rejected leave request cannot be re-submitted")

    def approve(self, request: LeaveRequest) -> None:
        raise DomainStateError("Rejected leave request cannot be approved")

    def reject(self, request: LeaveRequest) -> None:
        raise DomainStateError("Leave request is already rejected")


def get_leave_state(status: LeaveStatus) -> LeaveState:
    mapping: dict[LeaveStatus, LeaveState] = {
        LeaveStatus.NEW: NewLeaveState(),
        LeaveStatus.MANAGER_APPROVED: ManagerApprovedLeaveState(),
        LeaveStatus.APPROVED: ApprovedLeaveState(),
        LeaveStatus.REJECTED: RejectedLeaveState(),
    }
    return mapping[status]


class CandidateState(ABC):
    @abstractmethod
    def advance(self, candidate: Candidate) -> None:
        raise NotImplementedError

    @abstractmethod
    def reject(self, candidate: Candidate) -> None:
        raise NotImplementedError


class NewCandidateState(CandidateState):
    def advance(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.INTERVIEW

    def reject(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.REJECTED


class InterviewCandidateState(CandidateState):
    def advance(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.OFFER

    def reject(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.REJECTED


class OfferCandidateState(CandidateState):
    def advance(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.HIRED

    def reject(self, candidate: Candidate) -> None:
        candidate.stage = CandidateStage.REJECTED


class HiredCandidateState(CandidateState):
    def advance(self, candidate: Candidate) -> None:
        raise DomainStateError("Candidate is already hired")

    def reject(self, candidate: Candidate) -> None:
        raise DomainStateError("Hired candidate cannot be rejected")


class RejectedCandidateState(CandidateState):
    def advance(self, candidate: Candidate) -> None:
        raise DomainStateError("Rejected candidate cannot advance")

    def reject(self, candidate: Candidate) -> None:
        raise DomainStateError("Candidate is already rejected")


def get_candidate_state(stage: CandidateStage) -> CandidateState:
    mapping: dict[CandidateStage, CandidateState] = {
        CandidateStage.NEW: NewCandidateState(),
        CandidateStage.INTERVIEW: InterviewCandidateState(),
        CandidateStage.OFFER: OfferCandidateState(),
        CandidateStage.HIRED: HiredCandidateState(),
        CandidateStage.REJECTED: RejectedCandidateState(),
    }
    return mapping[stage]
