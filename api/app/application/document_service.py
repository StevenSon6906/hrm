from collections.abc import Sequence
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import DocumentGenerateRequest
from app.domain.patterns.factory import get_document_factory
from app.infrastructure.models import Document
from app.infrastructure.repositories import DocumentRepository, EmployeeRepository


class DocumentService:
    def __init__(self, db: Session) -> None:
        self.documents = DocumentRepository(db)
        self.employees = EmployeeRepository(db)

    def generate_document(self, payload: DocumentGenerateRequest) -> Document:
        employee = self.employees.get_by_id(payload.employee_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        factory = get_document_factory(payload.doc_type)
        doc = factory.create_document(employee, payload.extra_details)
        return self.documents.add(doc)

    def list_employee_documents(self, employee_id: int) -> Sequence[Document]:
        if not self.employees.get_by_id(employee_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        return self.documents.list_by_employee(employee_id)

    def list_my_documents(self, user_id: int) -> Sequence[Document]:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")
        return self.documents.list_by_employee(employee.id)

    def list_all_documents(self) -> Sequence[Document]:
        return self.documents.list_all()
