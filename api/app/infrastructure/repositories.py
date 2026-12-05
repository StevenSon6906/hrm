from collections.abc import Sequence
from typing import Generic, TypeVar
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.domain.enums import RoleName
from app.domain.repositories import IRepository
from app.infrastructure.models import Department, Employee, Position, Role, User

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
