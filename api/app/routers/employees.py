from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.employee_service import EmployeeService
from app.application.schemas import EmployeeCreate, EmployeeResponse, EmployeeUpdate
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/employees", tags=["Employees"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.get("/me", response_model=EmployeeResponse)
def get_my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return EmployeeService(db).get_by_user_id(current_user.id)


@router.get("", response_model=list[EmployeeResponse])
def list_employees(
    department_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return EmployeeService(db).list_employees(department_id)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return EmployeeService(db).get_employee(employee_id)


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db), _: User = hr_or_admin):
    return EmployeeService(db).create_employee(payload)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    payload: EmployeeUpdate,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return EmployeeService(db).update_employee(employee_id, payload)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    EmployeeService(db).delete_employee(employee_id)
