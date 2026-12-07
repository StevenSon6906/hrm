from datetime import date
from decimal import Decimal
import pytest
from app.domain.enums import (
    CandidateStage,
    DocumentType,
    LeaveStatus,
    LeaveType,
    RoleName,
    SalaryType,
)
from app.domain.patterns.chain import ApprovalPermissionError, build_approval_chain
from app.domain.patterns.factory import get_document_factory
from app.domain.patterns.observer import InMemoryNotificationObserver, NotificationSubject
from app.domain.patterns.state import DomainStateError, get_candidate_state, get_leave_state
from app.infrastructure.models import (
    Candidate,
    Department,
    Employee,
    LeaveRequest,
    Position,
    Role,
    User,
)


def test_candidate_state_lifecycle():
    candidate = Candidate(vacancy_id=1, full_name="Jhon Doue", email="warrior@test.com", stage=CandidateStage.NEW)

    get_candidate_state(candidate.stage).advance(candidate)
    assert candidate.stage == CandidateStage.INTERVIEW

    get_candidate_state(candidate.stage).advance(candidate)
    assert candidate.stage == CandidateStage.OFFER

    get_candidate_state(candidate.stage).advance(candidate)
    assert candidate.stage == CandidateStage.HIRED

#state
    with pytest.raises(DomainStateError):
        get_candidate_state(candidate.stage).reject(candidate)


def test_leave_chain_of_responsibility_and_observer():
    observer = InMemoryNotificationObserver()
    subject = NotificationSubject()
    subject.attach(observer)
    chain = build_approval_chain(subject)

    leave = LeaveRequest(
        id=10,
        employee_id=1,
        leave_type=LeaveType.VACATION,
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 5),
        reason="Summer rest",
        status=LeaveStatus.NEW,
    )

    regular_actor = User(email="mgr@test.com", hashed_password="x", role=Role(name=RoleName.EMPLOYEE))
    hr_actor = User(email="hr@test.com", hashed_password="x", role=Role(name=RoleName.HR))

    chain.handle(leave, regular_actor, approve=True)
    assert leave.status == LeaveStatus.MANAGER_APPROVED

#chain
    with pytest.raises(ApprovalPermissionError):
        chain.handle(leave, regular_actor, approve=True)

#observer
    chain.handle(leave, hr_actor, approve=True)
    assert leave.status == LeaveStatus.APPROVED
    assert len(observer.logs) == 2


def test_document_factory_method():
    dept = Department(id=1, name="Engineering")
    pos = Position(id=1, title="Backend Developer", base_salary=Decimal("3000.00"), salary_type=SalaryType.FIXED)
    emp = Employee(id=5, user_id=2, first_name="Olena", last_name="Koval", department_id=1, position_id=1)
    emp.department = dept
    emp.position = pos

#factory
    contract = get_document_factory(DocumentType.CONTRACT).create_document(emp)
    assert contract.doc_type == DocumentType.CONTRACT
    assert "Olena Koval" in contract.content
    assert "Backend Developer" in contract.content
