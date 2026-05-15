from __future__ import annotations

from focused_car_app.types import CarIncomeInput, CarIncomeResult, TimeSeriesPoint


def _monthly_rate(annual_rate: float) -> float:
    return (1.0 + annual_rate) ** (1.0 / 12.0) - 1.0


def calculate(input_data: CarIncomeInput) -> CarIncomeResult:
    months = input_data.years * 12
    lease_depot_balance = input_data.purchase_price
    buy_savings_depot_balance = 0.0
    monthly_rate = _monthly_rate(input_data.investment_return_rate)

    total_buy_monthly_cashflow = 0.0
    total_lease_monthly_cashflow = 0.0
    series: list[TimeSeriesPoint] = []

    for month in range(1, months + 1):
        lease_depot_balance *= 1.0 + monthly_rate
        buy_monthly_cost = input_data.monthly_insurance_costs + input_data.monthly_workshop_costs
        lease_monthly_cost = input_data.monthly_insurance_costs + input_data.monthly_lease_payment
        buy_monthly_savings = max(0.0, lease_monthly_cost - buy_monthly_cost)
        buy_savings_depot_balance = buy_savings_depot_balance * (1.0 + monthly_rate) + buy_monthly_savings

        total_buy_monthly_cashflow += buy_monthly_cost
        total_lease_monthly_cashflow += lease_monthly_cost

        if month % 12 == 0:
            year = month // 12
            resale_value = input_data.purchase_price * (input_data.resale_value_rate ** (year / input_data.years))
            series.append(
                TimeSeriesPoint(
                    year=year,
                    values={
                        "Kaufen: Restwert": resale_value,
                        "Kaufen: monatlich gespartes Depot": buy_savings_depot_balance,
                        "Kaufen: Restwert + Depot": resale_value + buy_savings_depot_balance,
                        "Leasing: Depotwert": lease_depot_balance,
                    },
                )
            )

    final_resale_value = input_data.purchase_price * input_data.resale_value_rate
    final_buy_position = final_resale_value + buy_savings_depot_balance
    final_advantage_leasing = lease_depot_balance - final_buy_position
    formulas = [
        ("Depotverkauf beim Kauf", r"Depot_0 = Kaufpreis,\quad Depot\ wird\ fuer\ den\ Kauf\ verkauft"),
        ("Depot bleibt beim Leasing investiert", r"Depot_t = Depot_{t-1}(1+r_m)"),
        ("Monatliche Kosten beim Kauf", r"Monat_{Kauf} = Versicherung_m + Werkstattkosten_m"),
        ("Monatliche Kosten beim Leasing", r"Monat_{Leasing} = Versicherung_m + Leasingrate_m"),
        ("ETF-Sparrate beim Kauf", r"Sparrate^{Kauf}_m = \max(0, Monat_{Leasing}-Monat_{Kauf})"),
        ("Depotaufbau beim Kauf", r"Depot^{Kauf}_t = Depot^{Kauf}_{t-1}(1+r_m)+Sparrate^{Kauf}_m"),
        ("Restwert des Fahrzeugs", r"Restwert_y = Kaufpreis \cdot q^{y/Y}"),
        ("Endvergleich", r"Vorteil_{Leasing}=Depot^{Leasing}_Y-(Restwert_Y+Depot^{Kauf}_Y)"),
    ]
    return CarIncomeResult(
        final_buy_position=final_buy_position,
        final_lease_depot_value=lease_depot_balance,
        final_advantage_leasing=final_advantage_leasing,
        total_buy_monthly_cashflow=total_buy_monthly_cashflow,
        total_lease_monthly_cashflow=total_lease_monthly_cashflow,
        series=series,
        formulas=formulas,
    )
