from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from app.domain.enums import (
    CandidateStage,
    DocumentType,
    LeaveStatus,
    LeaveType,
    RoleName,
    SalaryType,
)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    role: RoleName = RoleName.EMPLOYEE


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RoleResponse(BaseModel):
    id: int
    name: RoleName
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    role: RoleResponse

    model_config = ConfigDict(from_attributes=True)


class UserRoleUpdate(BaseModel):
    role: RoleName


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=255)
    manager_id: int | None = None


class DepartmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=255)
    manager_id: int | None = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    description: str | None
    manager_id: int | None

    model_config = ConfigDict(from_attributes=True)


class PositionCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    base_salary: Decimal = Field(default=Decimal("0.00"), ge=0)
    hourly_rate: Decimal = Field(default=Decimal("0.00"), ge=0)
    salary_type: SalaryType = SalaryType.FIXED


class PositionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    base_salary: Decimal | None = Field(default=None, ge=0)
    hourly_rate: Decimal | None = Field(default=None, ge=0)
    salary_type: SalaryType | None = None


class PositionResponse(BaseModel):
    id: int
    title: str
    base_salary: Decimal
    hourly_rate: Decimal
    salary_type: SalaryType

    model_config = ConfigDict(from_attributes=True)


class EmployeeCreate(BaseModel):
    user_id: int
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=30)
    hire_date: date = Field(default_factory=date.today)
    department_id: int
    position_id: int
    vacation_days_balance: int = Field(default=24, ge=0)


class EmployeeUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=30)
    department_id: int | None = None
    position_id: int | None = None
    vacation_days_balance: int | None = Field(default=None, ge=0)


class EmployeeResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    phone: str | None
    hire_date: date
    department_id: int
    position_id: int
    vacation_days_balance: int
    department: DepartmentResponse | None = None
    position: PositionResponse | None = None
    model_config = ConfigDict(from_attributes=True)


class AttendanceScheduleCreate(BaseModel):
    employee_id: int
    work_date: date
    scheduled_hours: Decimal = Field(default=Decimal("8.00"), gt=0, le=24)


class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    work_date: date
    check_in: datetime
    check_out: datetime | None
    scheduled_hours: Decimal

    model_config = ConfigDict(from_attributes=True)


class VacancyCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    department_id: int
    position_id: int
    description: str = Field(min_length=5)
    is_open: bool = True


class VacancyUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, min_length=5)
    is_open: bool | None = None


class VacancyResponse(BaseModel):
    id: int
    title: str
    department_id: int
    position_id: int
    description: str
    is_open: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CandidateCreate(BaseModel):
    vacancy_id: int
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    notes: str | None = None


class CandidateResponse(BaseModel):
    id: int
    vacancy_id: int
    full_name: str
    email: EmailStr
    phone: str | None
    stage: CandidateStage
    notes: str | None
    applied_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeaveRequestCreate(BaseModel):
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str = Field(min_length=3)

    @model_validator(mode="after")
    def validate_dates(self) -> "LeaveRequestCreate":
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")
        return self


class LeaveRequestResponse(BaseModel):
    id: int
    employee_id: int
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus
    current_approver_role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationResponse(BaseModel):
    event: str
    message: str
    timestamp: datetime


class DocumentGenerateRequest(BaseModel):
    employee_id: int
    doc_type: DocumentType
    extra_details: str | None = None


class DocumentResponse(BaseModel):
    id: int
    employee_id: int
    doc_type: DocumentType
    title: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PayrollRunRequest(BaseModel):
    employee_id: int
    period_year: int = Field(ge=2000, le=2100)
    period_month: int = Field(ge=1, le=12)
    bonus: Decimal = Field(default=Decimal("0.00"), ge=0)


class PayrollResponse(BaseModel):
    id: int
    employee_id: int
    period_year: int
    period_month: int
    worked_hours: Decimal
    base_amount: Decimal
    bonus: Decimal
    total_amount: Decimal
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HeadcountReportItem(BaseModel):
    department_id: int
    department_name: str
    employee_count: int


class HeadcountReportResponse(BaseModel):
    total_employees: int
    items: list[HeadcountReportItem]


class PayrollReportItem(BaseModel):
    department_id: int
    department_name: str
    employees_paid: int
    total_payroll_cost: Decimal


class PayrollReportResponse(BaseModel):
    period_year: int | None
    period_month: int | None
    grand_total: Decimal
    items: list[PayrollReportItem]


class LeaveReportItem(BaseModel):
    leave_type: LeaveType
    requests_count: int
    total_days: int


class LeaveReportResponse(BaseModel):
    department_id: int | None
    total_requests: int
    items: list[LeaveReportItem]