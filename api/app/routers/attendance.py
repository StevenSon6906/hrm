from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.attendance_service import AttendanceService
from app.application.schemas import AttendanceResponse, AttendanceScheduleCreate
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.post("/check-in", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def check_in(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return AttendanceService(db).check_in(current_user.id)


@router.post("/check-out", response_model=AttendanceResponse)
def check_out(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return AttendanceService(db).check_out(current_user.id)


@router.get("/me", response_model=list[AttendanceResponse])
def my_attendance(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return AttendanceService(db).list_my_attendance(current_user.id)


@router.post("/schedule", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def set_schedule(
    payload: AttendanceScheduleCreate,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return AttendanceService(db).set_schedule(payload)


@router.get("/employee/{employee_id}", response_model=list[AttendanceResponse])
def employee_attendance(employee_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return AttendanceService(db).list_employee_attendance(employee_id)
