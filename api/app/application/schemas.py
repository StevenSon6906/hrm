from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.domain.enums import RoleName, SalaryType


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
