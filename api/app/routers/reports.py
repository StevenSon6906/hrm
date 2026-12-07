from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.application.hrm_facade import HRMFacade
from app.application.schemas import (
    HeadcountReportResponse,
    LeaveReportResponse,
    PayrollReportResponse,
)
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import require_roles

router = APIRouter(prefix="/api/reports", tags=["Reports"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.get("/headcount", response_model=HeadcountReportResponse)
def headcount_report(
    department_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return HRMFacade(db).build_report("headcount", department_id=department_id)


@router.get("/payroll", response_model=PayrollReportResponse)
def payroll_report(
    year: int | None = None,
    month: int | None = None,
    department_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return HRMFacade(db).build_report("payroll", department_id=department_id, year=year, month=month)


@router.get("/leaves", response_model=LeaveReportResponse)
def leaves_report(
    department_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return HRMFacade(db).build_report("leaves", department_id=department_id)
