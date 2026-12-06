from collections.abc import Sequence
from datetime import date, datetime
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import AttendanceScheduleCreate
from app.infrastructure.models import Attendance
from app.infrastructure.repositories import AttendanceRepository, EmployeeRepository


class AttendanceService:
    def __init__(self, db: Session) -> None:
        self.attendance = AttendanceRepository(db)
        self.employees = EmployeeRepository(db)

    def check_in(self, user_id: int) -> Attendance:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")

        today = date.today()
        existing = self.attendance.get_by_employee_and_date(employee.id, today)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already checked in today")

        record = Attendance(
            employee_id=employee.id,
            work_date=today,
            check_in=datetime.utcnow(),
        )
        return self.attendance.add(record)

    def check_out(self, user_id: int) -> Attendance:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")

        today = date.today()
        record = self.attendance.get_by_employee_and_date(employee.id, today)
        if not record:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No check-in record for today")
        if record.check_out is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already checked out today")

        record.check_out = datetime.utcnow()
        return self.attendance.update(record)

    def set_schedule(self, payload: AttendanceScheduleCreate) -> Attendance:
        if not self.employees.get_by_id(payload.employee_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        existing = self.attendance.get_by_employee_and_date(payload.employee_id, payload.work_date)
        if existing:
            existing.scheduled_hours = payload.scheduled_hours
            return self.attendance.update(existing)

        record = Attendance(
            employee_id=payload.employee_id,
            work_date=payload.work_date,
            check_in=datetime.combine(payload.work_date, datetime.min.time()),
            scheduled_hours=payload.scheduled_hours,
        )
        return self.attendance.add(record)

    def list_my_attendance(self, user_id: int) -> Sequence[Attendance]:
        employee = self.employees.get_by_user_id(user_id)
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee profile not found")
        return self.attendance.list_by_employee(employee.id)

    def list_employee_attendance(self, employee_id: int) -> Sequence[Attendance]:
        if not self.employees.get_by_id(employee_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        return self.attendance.list_by_employee(employee_id)
