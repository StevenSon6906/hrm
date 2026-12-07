from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
from app.domain.enums import SalaryType
from app.infrastructure.models import Employee


class PayrollStrategy(ABC):
    @abstractmethod
    def calculate(self, employee: Employee, worked_hours: Decimal) -> Decimal:
        raise NotImplementedError


class FixedSalaryStrategy(PayrollStrategy):
    def calculate(self, employee: Employee, worked_hours: Decimal) -> Decimal:
        base = employee.position.base_salary if employee.position else Decimal("0.00")
        return Decimal(base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class HourlySalaryStrategy(PayrollStrategy):
    def calculate(self, employee: Employee, worked_hours: Decimal) -> Decimal:
        rate = employee.position.hourly_rate if employee.position else Decimal("0.00")
        total = Decimal(rate) * Decimal(worked_hours)
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_payroll_strategy(salary_type: SalaryType) -> PayrollStrategy:
    strategies: dict[SalaryType, PayrollStrategy] = {
        SalaryType.FIXED: FixedSalaryStrategy(),
        SalaryType.HOURLY: HourlySalaryStrategy(),
    }
    return strategies[salary_type]
