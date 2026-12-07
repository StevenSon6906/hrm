from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.leave_service import LeaveService
from app.application.schemas import LeaveRequestCreate, LeaveRequestResponse, NotificationResponse
from app.domain.enums import RoleName
from app.domain.patterns.observer import notification_observer
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/leaves", tags=["Leaves"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.post("", response_model=LeaveRequestResponse, status_code=status.HTTP_201_CREATED)
def submit_leave(
    payload: LeaveRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return LeaveService(db).submit_leave(current_user.id, payload)


@router.get("/me", response_model=list[LeaveRequestResponse])
def my_leaves(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return LeaveService(db).list_my_leaves(current_user.id)


@router.get("/pending", response_model=list[LeaveRequestResponse])
def pending_leaves(db: Session = Depends(get_db), _: User = hr_or_admin):
    return LeaveService(db).list_pending_leaves()


@router.get("", response_model=list[LeaveRequestResponse])
def all_leaves(db: Session = Depends(get_db), _: User = hr_or_admin):
    return LeaveService(db).list_all_leaves()


@router.post("/{request_id}/approve", response_model=LeaveRequestResponse)
def approve_leave(
    request_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return LeaveService(db).process_leave(request_id, current_user, approve=True)


@router.post("/{request_id}/reject", response_model=LeaveRequestResponse)
def reject_leave(
    request_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return LeaveService(db).process_leave(request_id, current_user, approve=False)


@router.get("/notifications", response_model=list[NotificationResponse])
def list_notifications(_: User = Depends(get_current_user)):
    return notification_observer.logs
