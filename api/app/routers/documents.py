from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.document_service import DocumentService
from app.application.schemas import DocumentGenerateRequest, DocumentResponse
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/documents", tags=["Documents"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.post("/generate", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def generate_document(
    payload: DocumentGenerateRequest,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return DocumentService(db).generate_document(payload)


@router.get("/me", response_model=list[DocumentResponse])
def my_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return DocumentService(db).list_my_documents(current_user.id)


@router.get("/employee/{employee_id}", response_model=list[DocumentResponse])
def employee_documents(employee_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return DocumentService(db).list_employee_documents(employee_id)


@router.get("", response_model=list[DocumentResponse])
def all_documents(db: Session = Depends(get_db), _: User = hr_or_admin):
    return DocumentService(db).list_all_documents()
