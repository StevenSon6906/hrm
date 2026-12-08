from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.admin_service import AdminService
from app.application.schemas import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
    PositionCreate,
    PositionResponse,
    PositionUpdate,
    UserResponse,
    UserRoleUpdate,
)
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import require_roles

router = APIRouter(prefix="/api/admin", tags=["Admin"])
admin_guard = Depends(require_roles(RoleName.ADMIN))
directory_read_guard = Depends(require_roles(RoleName.ADMIN, RoleName.HR))


@router.get("/departments", response_model=list[DepartmentResponse])
def get_departments(db: Session = Depends(get_db), _: User = directory_read_guard):
    return AdminService(db).list_departments()


@router.post("/departments", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).create_department(payload)


@router.put("/departments/{dept_id}", response_model=DepartmentResponse)
def update_department(dept_id: int, payload: DepartmentUpdate, db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).update_department(dept_id, payload)


@router.delete("/departments/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(dept_id: int, db: Session = Depends(get_db), _: User = admin_guard):
    AdminService(db).delete_department(dept_id)


@router.get("/positions", response_model=list[PositionResponse])
def get_positions(db: Session = Depends(get_db), _: User = directory_read_guard):
    return AdminService(db).list_positions()


@router.post("/positions", response_model=PositionResponse, status_code=status.HTTP_201_CREATED)
def create_position(payload: PositionCreate, db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).create_position(payload)


@router.put("/positions/{pos_id}", response_model=PositionResponse)
def update_position(pos_id: int, payload: PositionUpdate, db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).update_position(pos_id, payload)


@router.delete("/positions/{pos_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_position(pos_id: int, db: Session = Depends(get_db), _: User = admin_guard):
    AdminService(db).delete_position(pos_id)


@router.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).list_users()


@router.patch("/users/{user_id}/role", response_model=UserResponse)
def patch_user_role(user_id: int, payload: UserRoleUpdate, db: Session = Depends(get_db), _: User = admin_guard):
    return AdminService(db).update_user_role(user_id, payload)
