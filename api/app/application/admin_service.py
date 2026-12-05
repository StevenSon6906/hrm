from collections.abc import Sequence
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import (
    DepartmentCreate,
    DepartmentUpdate,
    PositionCreate,
    PositionUpdate,
    UserRoleUpdate,
)
from app.infrastructure.models import Department, Position, User
from app.infrastructure.repositories import (
    DepartmentRepository,
    PositionRepository,
    RoleRepository,
    UserRepository,
)


class AdminService:
    def __init__(self, db: Session) -> None:
        self.departments = DepartmentRepository(db)
        self.positions = PositionRepository(db)
        self.users = UserRepository(db)
        self.roles = RoleRepository(db)

    def list_departments(self) -> Sequence[Department]:
        return self.departments.list_all()

    def create_department(self, payload: DepartmentCreate) -> Department:
        if self.departments.get_by_name(payload.name):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Department already exists")
        return self.departments.add(Department(**payload.model_dump()))

    def update_department(self, dept_id: int, payload: DepartmentUpdate) -> Department:
        dept = self.departments.get_by_id(dept_id)
        if not dept:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(dept, key, value)
        return self.departments.update(dept)

    def delete_department(self, dept_id: int) -> None:
        dept = self.departments.get_by_id(dept_id)
        if not dept:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        self.departments.delete(dept)

    def list_positions(self) -> Sequence[Position]:
        return self.positions.list_all()

    def create_position(self, payload: PositionCreate) -> Position:
        if self.positions.get_by_title(payload.title):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Position already exists")
        return self.positions.add(Position(**payload.model_dump()))

    def update_position(self, pos_id: int, payload: PositionUpdate) -> Position:
        pos = self.positions.get_by_id(pos_id)
        if not pos:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found")
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(pos, key, value)
        return self.positions.update(pos)

    def delete_position(self, pos_id: int) -> None:
        pos = self.positions.get_by_id(pos_id)
        if not pos:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found")
        self.positions.delete(pos)

    def list_users(self) -> Sequence[User]:
        return self.users.list_all()

    def update_user_role(self, user_id: int, payload: UserRoleUpdate) -> User:
        user = self.users.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        role = self.roles.get_by_name(payload.role)
        if not role:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role not found")
        user.role_id = role.id
        return self.users.update(user)
