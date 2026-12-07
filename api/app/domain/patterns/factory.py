from abc import ABC, abstractmethod
from datetime import date
from app.domain.enums import DocumentType
from app.infrastructure.models import Document, Employee


class DocumentFactory(ABC):
    @abstractmethod
    def create_document(self, employee: Employee, extra_details: str | None = None) -> Document:
        raise NotImplementedError


class ContractFactory(DocumentFactory):
    def create_document(self, employee: Employee, extra_details: str | None = None) -> Document:
        dept_name = employee.department.name if employee.department else f"Dept #{employee.department_id}"
        pos_title = employee.position.title if employee.position else f"Position #{employee.position_id}"
        salary = employee.position.base_salary if employee.position else "0.00"
        content = (
            f"EMPLOYMENT CONTRACT\n"
            f"Date: {date.today().isoformat()}\n"
            f"Employee: {employee.first_name} {employee.last_name}\n"
            f"Department: {dept_name}\n"
            f"Position: {pos_title}\n"
            f"Base Salary: {salary}\n"
            f"Notes: {extra_details or 'Standard full-time terms'}"
        )
        return Document(
            employee_id=employee.id,
            doc_type=DocumentType.CONTRACT,
            title=f"Employment Contract - {employee.first_name} {employee.last_name}",
            content=content,
        )


class VacationOrderFactory(DocumentFactory):
    def create_document(self, employee: Employee, extra_details: str | None = None) -> Document:
        content = (
            f"VACATION ORDER\n"
            f"Date: {date.today().isoformat()}\n"
            f"Employee: {employee.first_name} {employee.last_name}\n"
            f"Remaining Vacation Balance: {employee.vacation_days_balance} days\n"
            f"Details: {extra_details or 'Annual paid leave approved'}"
        )
        return Document(
            employee_id=employee.id,
            doc_type=DocumentType.VACATION_ORDER,
            title=f"Vacation Order - {employee.first_name} {employee.last_name}",
            content=content,
        )


class BusinessTripOrderFactory(DocumentFactory):
    def create_document(self, employee: Employee, extra_details: str | None = None) -> Document:
        content = (
            f"BUSINESS TRIP ORDER\n"
            f"Date: {date.today().isoformat()}\n"
            f"Employee: {employee.first_name} {employee.last_name}\n"
            f"Destination / Purpose: {extra_details or 'Official company assignment'}"
        )
        return Document(
            employee_id=employee.id,
            doc_type=DocumentType.BUSINESS_TRIP_ORDER,
            title=f"Business Trip Order - {employee.first_name} {employee.last_name}",
            content=content,
        )


class HiringOrderFactory(DocumentFactory):
    def create_document(self, employee: Employee, extra_details: str | None = None) -> Document:
        pos_title = employee.position.title if employee.position else f"Position #{employee.position_id}"
        content = (
            f"HIRING ORDER\n"
            f"Effective Date: {employee.hire_date.isoformat()}\n"
            f"Employee: {employee.first_name} {employee.last_name}\n"
            f"Appointed Position: {pos_title}\n"
            f"Additional Clauses: {extra_details or 'Probation period 3 months'}"
        )
        return Document(
            employee_id=employee.id,
            doc_type=DocumentType.HIRING_ORDER,
            title=f"Hiring Order - {employee.first_name} {employee.last_name}",
            content=content,
        )


def get_document_factory(doc_type: DocumentType) -> DocumentFactory:
    factories: dict[DocumentType, DocumentFactory] = {
        DocumentType.CONTRACT: ContractFactory(),
        DocumentType.VACATION_ORDER: VacationOrderFactory(),
        DocumentType.BUSINESS_TRIP_ORDER: BusinessTripOrderFactory(),
        DocumentType.HIRING_ORDER: HiringOrderFactory(),
    }
    return factories[doc_type]
