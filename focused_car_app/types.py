from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CarIncomeInput:
    purchase_price: float
    monthly_lease_payment: float
    monthly_insurance_costs: float
    monthly_workshop_costs: float
    resale_value_rate: float
    years: int
    investment_return_rate: float


@dataclass(frozen=True)
class TimeSeriesPoint:
    year: int
    values: dict[str, float]


@dataclass(frozen=True)
class CarIncomeResult:
    final_buy_position: float
    final_lease_depot_value: float
    final_advantage_leasing: float
    total_buy_monthly_cashflow: float
    total_lease_monthly_cashflow: float
    series: list[TimeSeriesPoint]
    formulas: list[tuple[str, str]] = field(default_factory=list)
