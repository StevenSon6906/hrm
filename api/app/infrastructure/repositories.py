from collections.abc import Sequence
from typing import Generic, TypeVar
from datetime import date
from sqlalchemy import select, and_, extract
from sqlalchemy.orm import Session
from app.domain.enums import RoleName
from app.domain.repositories import IRepository
from app.infrastructure.models import (
Department, 
Employee, 
Position, 
Role, 
User, 
Attendance, 
Vacancy, 
Candidate, 
LeaveRequest, 
LeaveStatus, 
Document,
Payroll)

T = TypeVar("T")


class SqlAlchemyRepository(IRepository[T], Generic[T]):
    def __init__(self, db: Session, model: type[T]) -> None:
        self.db = db
        self.model = model

    def get_by_id(self, entity_id: int) -> T | None:
        return self.db.get(self.model, entity_id)

    def list_all(self) -> Sequence[T]:
        return self.db.scalars(select(self.model)).all()

    def add(self, entity: T) -> T:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, entity: T) -> T:
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, entity: T) -> None:
        self.db.delete(entity)
        self.db.commit()


class UserRepository(SqlAlchemyRepository[User]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, User)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))


class RoleRepository(SqlAlchemyRepository[Role]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Role)

    def get_by_name(self, name: RoleName) -> Role | None:
        return self.db.scalar(select(Role).where(Role.name == name))


class DepartmentRepository(SqlAlchemyRepository[Department]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Department)

    def get_by_name(self, name: str) -> Department | None:
        return self.db.scalar(select(Department).where(Department.name == name))


class PositionRepository(SqlAlchemyRepository[Position]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Position)

    def get_by_title(self, title: str) -> Position | None:
        return self.db.scalar(select(Position).where(Position.title == title))


class EmployeeRepository(SqlAlchemyRepository[Employee]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Employee)

    def get_by_user_id(self, user_id: int) -> Employee | None:
        return self.db.scalar(select(Employee).where(Employee.user_id == user_id))

    def list_by_department(self, department_id: int) -> Sequence[Employee]:
        return self.db.scalars(select(Employee).where(Employee.department_id == department_id)).all()


class AttendanceRepository(SqlAlchemyRepository[Attendance]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Attendance)

    def get_by_employee_and_date(self, employee_id: int, work_date: date) -> Attendance | None:
        return self.db.scalar(
            select(Attendance).where(
                and_(Attendance.employee_id == employee_id, Attendance.work_date == work_date)
            )
        )

    def list_by_employee(self, employee_id: int) -> Sequence[Attendance]:
        return self.db.scalars(
            select(Attendance)
            .where(Attendance.employee_id == employee_id)
            .order_by(Attendance.work_date.desc())
        ).all()

    def list_by_employee_and_month(self, employee_id: int, year: int, month: int) -> Sequence[Attendance]:
        return self.db.scalars(
            select(Attendance).where(
                and_(
                    Attendance.employee_id == employee_id,
                    extract("year", Attendance.work_date) == year,
                    extract("month", Attendance.work_date) == month,
                )
            )
        ).all()


class VacancyRepository(SqlAlchemyRepository[Vacancy]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Vacancy)

    def list_open(self) -> Sequence[Vacancy]:
        return self.db.scalars(select(Vacancy).where(Vacancy.is_open.is_(True))).all()


class CandidateRepository(SqlAlchemyRepository[Candidate]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Candidate)

    def list_by_vacancy(self, vacancy_id: int) -> Sequence[Candidate]:
        return self.db.scalars(
            select(Candidate)
            .where(Candidate.vacancy_id == vacancy_id)
            .order_by(Candidate.applied_at.desc())
        ).all()


class LeaveRequestRepository(SqlAlchemyRepository[LeaveRequest]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, LeaveRequest)

    def list_by_employee(self, employee_id: int) -> Sequence[LeaveRequest]:
        return self.db.scalars(
            select(LeaveRequest)
            .where(LeaveRequest.employee_id == employee_id)
            .order_by(LeaveRequest.created_at.desc())
        ).all()

    def list_pending(self) -> Sequence[LeaveRequest]:
        return self.db.scalars(
            select(LeaveRequest)
            .where(LeaveRequest.status.in_([LeaveStatus.NEW, LeaveStatus.MANAGER_APPROVED]))
            .order_by(LeaveRequest.created_at.asc())
        ).all()

    def has_overlapping_leave(self, employee_id: int, start_date: date, end_date: date) -> bool:
        existing = self.db.scalar(
            select(LeaveRequest).where(
                and_(
                    LeaveRequest.employee_id == employee_id,
                    LeaveRequest.status != LeaveStatus.REJECTED,
                    LeaveRequest.start_date <= end_date,
                    LeaveRequest.end_date >= start_date,
                )
            )
        )
        return existing is not None


class DocumentRepository(SqlAlchemyRepository[Document]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Document)

    def list_by_employee(self, employee_id: int) -> Sequence[Document]:
        return self.db.scalars(
            select(Document)
            .where(Document.employee_id == employee_id)
            .order_by(Document.created_at.desc())
        ).all()


class PayrollRepository(SqlAlchemyRepository[Payroll]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Payroll)

    def get_by_employee_and_period(self, employee_id: int, year: int, month: int) -> Payroll | None:
        return self.db.scalar(
            select(Payroll).where(
                and_(
                    Payroll.employee_id == employee_id,
                    Payroll.period_year == year,
                    Payroll.period_month == month,
                )
            )
        )

    def list_by_employee(self, employee_id: int) -> Sequence[Payroll]:
        return self.db.scalars(
            select(Payroll)
            .where(Payroll.employee_id == employee_id)
            .order_by(Payroll.period_year.desc(), Payroll.period_month.desc())
        ).all()