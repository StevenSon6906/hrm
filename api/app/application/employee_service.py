from collections.abc import Sequence
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.application.schemas import EmployeeCreate, EmployeeUpdate
from app.infrastructure.models import Employee
from app.infrastructure.repositories import (
    DepartmentRepository,
    EmployeeRepository,
    PositionRepository,
    UserRepository,
)


class EmployeeService:
    def __init__(self, db: Session) -> None:
        self.employees = EmployeeRepository(db)
        self.users = UserRepository(db)
        self.departments = DepartmentRepository(db)
        self.positions = PositionRepository(db)

    def list_employees(self, department_id: int | None = None) -> Sequence[Employee]:
        if department_id is not None:
            return self.employees.list_by_department(department_id)
        return self.employees.list_all()

    def get_employee(self, employee_id: int) -> Employee:
        emp = self.employees.get_by_id(employee_id)
        if not emp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        return emp

    def get_by_user_id(self, user_id: int) -> Employee:
        emp = self.employees.get_by_user_id(user_id)
        if not emp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")
        return emp

    def create_employee(self, payload: EmployeeCreate) -> Employee:
        if not self.users.get_by_id(payload.user_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        if self.employees.get_by_user_id(payload.user_id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Employee profile already exists")
        if not self.departments.get_by_id(payload.department_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        if not self.positions.get_by_id(payload.position_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found")

        return self.employees.add(Employee(**payload.model_dump()))

    def update_employee(self, employee_id: int, payload: EmployeeUpdate) -> Employee:
        emp = self.get_employee(employee_id)
        data = payload.model_dump(exclude_unset=True)
        if "department_id" in data and not self.departments.get_by_id(data["department_id"]):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        if "position_id" in data and not self.positions.get_by_id(data["position_id"]):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found")

        for key, value in data.items():
            setattr(emp, key, value)
        return self.employees.update(emp)

    def delete_employee(self, employee_id: int) -> None:
        emp = self.get_employee(employee_id)
        try:
            self.employees.delete(emp)
        except IntegrityError:
            self.employees.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot delete employee due to related database records",
            )
