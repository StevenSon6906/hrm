from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.hrm_facade import HRMFacade
from app.application.schemas import PayrollResponse, PayrollRunRequest
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/payroll", tags=["Payroll"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.post("/calculate", response_model=PayrollResponse, status_code=status.HTTP_201_CREATED)
def calculate_payroll(
    payload: PayrollRunRequest,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return HRMFacade(db).run_payroll(payload)


@router.get("/me", response_model=list[PayrollResponse])
def my_payrolls(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return HRMFacade(db).payroll.list_my_payrolls(current_user.id)


@router.get("", response_model=list[PayrollResponse])
def all_payrolls(db: Session = Depends(get_db), _: User = hr_or_admin):
    return HRMFacade(db).payroll.list_all_payrolls()
