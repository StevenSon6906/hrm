from enum import Enum


class RoleName(str, Enum):
    ADMIN = "Admin"
    HR = "HR"
    EMPLOYEE = "Employee"


class SalaryType(str, Enum):
    FIXED = "fixed"
    HOURLY = "hourly"


class LeaveType(str, Enum):
    VACATION = "vacation"
    SICK = "sick"
    BUSINESS_TRIP = "business_trip"


class LeaveStatus(str, Enum):
    NEW = "new"
    MANAGER_APPROVED = "manager_approved"
    APPROVED = "approved"
    REJECTED = "rejected"


class CandidateStage(str, Enum):
    NEW = "new"
    INTERVIEW = "interview"
    OFFER = "offer"
    HIRED = "hired"
    REJECTED = "rejected"


class DocumentType(str, Enum):
    CONTRACT = "contract"
    VACATION_ORDER = "vacation_order"
    BUSINESS_TRIP_ORDER = "business_trip_order"
    HIRING_ORDER = "hiring_order"
