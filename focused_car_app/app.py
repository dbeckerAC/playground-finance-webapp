from __future__ import annotations

from dataclasses import replace

import streamlit as st

from focused_car_app.calc import calculate
from focused_car_app.defaults import DEFAULTS_PATH, load_defaults, save_defaults
from focused_car_app.types import CarIncomeInput
from focused_car_app.ui import banded_line_chart, comparison_table, eur, line_chart, render_formula_block


st.set_page_config(page_title="Auto: Kauf vs. Leasing", page_icon="EUR", layout="wide")


def number(label: str, value: float, min_value: float = 0.0, step: float = 100.0) -> float:
    return float(st.number_input(label, min_value=min_value, value=float(value), step=float(step)))


def rate(label: str, value: float) -> float:
    return (
        float(
            st.number_input(
                label,
                min_value=-100.0,
                max_value=100.0,
                value=value * 100.0,
                step=0.1,
                format="%.2f",
            )
        )
        / 100.0
    )


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _with_shock(input_data: CarIncomeInput, field_name: str, direction: float, shock: float) -> CarIncomeInput:
    factor = 1.0 + direction * shock
    if field_name == "investment_return_rate":
        return replace(input_data, investment_return_rate=_clamp(input_data.investment_return_rate * factor, -0.95, 5.0))
    if field_name == "monthly_lease_payment":
        return replace(input_data, monthly_lease_payment=max(0.0, input_data.monthly_lease_payment * factor))
    if field_name == "resale_value_rate":
        return replace(input_data, resale_value_rate=_clamp(input_data.resale_value_rate * factor, 0.0, 2.0))
    if field_name == "purchase_price":
        return replace(input_data, purchase_price=max(0.0, input_data.purchase_price * factor))
    if field_name == "monthly_insurance_costs":
        return replace(input_data, monthly_insurance_costs=max(0.0, input_data.monthly_insurance_costs * factor))
    if field_name == "monthly_workshop_costs":
        return replace(input_data, monthly_workshop_costs=max(0.0, input_data.monthly_workshop_costs * factor))
    return input_data


def _build_sensitivity(
    base_input: CarIncomeInput,
    fields: list[str],
    shock: float,
) -> tuple[dict[str, tuple[list[float], list[float]]], list[tuple[str, float]]]:
    base_result = calculate(base_input)
    scenarios = [base_result]
    impacts: list[tuple[str, float]] = []

    for field_name in fields:
        down_result = calculate(_with_shock(base_input, field_name, -1.0, shock))
        up_result = calculate(_with_shock(base_input, field_name, 1.0, shock))
        scenarios.extend([down_result, up_result])
        impacts.append((field_name, up_result.final_advantage_leasing - down_result.final_advantage_leasing))

    keys = ["Kaufen: Restwert + Depot", "Leasing: Depotwert"]
    bands: dict[str, tuple[list[float], list[float]]] = {}
    for key in keys:
        lows: list[float] = []
        highs: list[float] = []
        for idx in range(len(base_result.series)):
            values = [scenario.series[idx].values.get(key, 0.0) for scenario in scenarios]
            lows.append(min(values))
            highs.append(max(values))
        bands[key] = (lows, highs)

    return bands, impacts


def main() -> None:
    defaults = load_defaults()

    st.title("Auto kaufen vs. leasen")
    st.markdown(
        "Dieses Tool vergleicht zwei Wege, ein Auto zu finanzieren: Beim Kauf wird ein Depot in "
        "Höhe des Kaufpreises verkauft. Beim Leasing bleibt dieses Depot investiert, während die "
        "Leasingrate aus dem laufenden Einkommen bezahlt wird. Die monatliche Ersparnis im Kauf-Fall "
        "wird als ETF-Sparplan angelegt."
    )
    st.caption(
        "Depotwerte werden als nicht realisierte Bruttowerte gezeigt. Keine Steuer auf ETF-Gewinne "
        "wird abgezogen, weil kein Verkauf am Ende angenommen wird."
    )
    st.caption(
        "Rechenannahmen und Einordnung: Inflation [1], Kapitalerträge [2], Teilfreistellung [3], "
        "Zinsumfeld [4], Fahrzeug-Wertverlust [5], Gebrauchtwagenpreise [6]."
    )
    st.warning(
        "Hinweis zur Vergleichbarkeit: Ein gekaufter Wagen kann deutlich günstiger (z. B. gebraucht) "
        "sein, während Leasing oft einen Neuwagen abbildet. Das kann Leasing im Modell benachteiligen, "
        "ist aber als reale Entscheidungsoption bewusst zulässig."
    )

    st.subheader("Parameter")
    scenario_cols = st.columns(2)
    with scenario_cols[0]:
        years = int(st.slider("Betrachtungszeitraum in Jahren", 1, 50, int(defaults["years"]), key="years"))
    with scenario_cols[1]:
        investment_return_rate_percent = st.number_input(
            "Erwartete ETF-Rendite p.a. (%)",
            min_value=-50.0,
            max_value=100.0,
            value=float(defaults["investment_return_rate_percent"]),
            step=0.1,
            key="investment_return_rate_percent",
        )

    input_cols = st.columns(3)
    with input_cols[0]:
        purchase_price = number("Kaufpreis des Fahrzeugs / Depotwert", defaults["purchase_price"], step=1_000)
        resale_value_rate = rate("Restwert in % des Kaufpreises am Ende", defaults["resale_value_rate_percent"] / 100.0)
    with input_cols[1]:
        monthly_lease_payment = number("Monatliche Leasingrate", defaults["monthly_lease_payment"], step=25)
        monthly_insurance_costs = number("Versicherung pro Monat", defaults["monthly_insurance_costs"], step=10)
    with input_cols[2]:
        monthly_workshop_costs = number(
            "Werkstatt- und Reparaturkosten beim Kauf pro Monat", defaults["monthly_workshop_costs"], step=25
        )

    st.caption(
        "Der Depotwert wird als frei verfügbarer Betrag behandelt. Steuern beim Verkauf dieses "
        "bestehenden Depots zum Autokauf werden noch nicht abgefragt."
    )
    st.info(
        "Versicherung ist in beiden Varianten gleich. Die ETF-Sparrate beim Kauf entspricht "
        "der Leasingrate abzüglich Werkstatt- und Reparaturkosten."
    )
    if st.button("Parameter speichern"):
        current_defaults = {
            "years": float(years),
            "investment_return_rate_percent": float(investment_return_rate_percent),
            "purchase_price": float(purchase_price),
            "monthly_lease_payment": float(monthly_lease_payment),
            "monthly_insurance_costs": float(monthly_insurance_costs),
            "monthly_workshop_costs": float(monthly_workshop_costs),
            "resale_value_rate_percent": float(resale_value_rate * 100.0),
        }
        save_defaults(current_defaults)
        st.success(f"Gespeichert in {DEFAULTS_PATH.relative_to(DEFAULTS_PATH.parent.parent)}")

    input_data = CarIncomeInput(
        purchase_price=purchase_price,
        monthly_lease_payment=monthly_lease_payment,
        monthly_insurance_costs=monthly_insurance_costs,
        monthly_workshop_costs=monthly_workshop_costs,
        resale_value_rate=resale_value_rate,
        years=years,
        investment_return_rate=investment_return_rate_percent / 100.0,
    )
    result = calculate(input_data)
    sensitivity_options = {
        "ETF-Rendite": "investment_return_rate",
        "Leasingrate": "monthly_lease_payment",
        "Restwert": "resale_value_rate",
        "Kaufpreis": "purchase_price",
        "Versicherung": "monthly_insurance_costs",
        "Werkstattkosten": "monthly_workshop_costs",
    }
    st.subheader("Sensitivitätsanalyse")
    sens_cols = st.columns(2)
    with sens_cols[0]:
        selected_labels = st.multiselect(
            "Parameter für Sensitivität",
            options=list(sensitivity_options.keys()),
            default=["ETF-Rendite", "Leasingrate", "Restwert"],
        )
    with sens_cols[1]:
        shock_percent = st.slider("Abweichung je Parameter (± %)", 1, 50, 10)
    selected_fields = [sensitivity_options[label] for label in selected_labels]
    bands, impacts = _build_sensitivity(input_data, selected_fields, shock_percent / 100.0) if selected_fields else ({}, [])

    leasing_monthly_extra = monthly_lease_payment - monthly_workshop_costs
    winner = "Leasing + Depot behalten" if result.final_advantage_leasing > 0 else "Kaufen"

    st.subheader("Vergleich")
    result_cols = st.columns(2)
    with result_cols[0]:
        comparison_table(
            [
                ("Endbestand Kauf: Auto-Restwert + ETF-Sparplan", result.final_buy_position),
                ("Endbestand Leasing: ursprüngliches Depot, nicht verkauft", result.final_lease_depot_value),
                ("Differenz zugunsten Leasing", result.final_advantage_leasing),
            ]
        )
        st.info(f"Ergebnis: {winner} liegt nach {years} Jahren um {eur(abs(result.final_advantage_leasing))} vorne.")
    with result_cols[1]:
        comparison_table(
            [
                ("Kaufen pro Monat aus Einkommen", monthly_insurance_costs + monthly_workshop_costs),
                ("Leasing pro Monat aus Einkommen", monthly_insurance_costs + monthly_lease_payment),
                ("ETF-Sparrate beim Kauf", max(0.0, leasing_monthly_extra)),
                ("Kaufen: laufende Kosten gesamt", result.total_buy_monthly_cashflow),
                ("Leasing: laufende Kosten gesamt", result.total_lease_monthly_cashflow),
            ]
        )
        st.caption(
            "Die laufenden Kosten sind Kontext für die monatliche Belastung. "
            "Das Ergebnis kommt aus dem Endbestand: Leasing-Depot minus Kauf-Endbestand."
        )

    st.plotly_chart(
        banded_line_chart(
            result.series,
            bands=bands,
            keys=["Kaufen: Restwert + Depot", "Leasing: Depotwert"],
            title="Endbestand über Zeit (mit Sensitivitätsband)",
        ),
        use_container_width=True,
    )
    if impacts:
        impact_rows = []
        for field_name, spread in sorted(impacts, key=lambda x: abs(x[1]), reverse=True):
            label = next((k for k, v in sensitivity_options.items() if v == field_name), field_name)
            impact_rows.append((f"Sensitivität {label} (Spanne in EUR)", spread))
        comparison_table(impact_rows)
    st.plotly_chart(
        line_chart(
            result.series,
            ["Kaufen: Restwert", "Kaufen: monatlich gespartes Depot"],
            "Kauf-Szenario: Restwert und ETF-Sparplan",
        ),
        use_container_width=True,
    )
    render_formula_block(result.formulas)
    st.markdown("---")
    st.caption("Quellen")
    st.markdown(
        "1. [Destatis: Verbraucherpreisindex](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html)\n"
        "2. [EStG § 20: Einkünfte aus Kapitalvermögen](https://www.gesetze-im-internet.de/estg/__20.html)\n"
        "3. [InvStG § 20: Teilfreistellung](https://www.gesetze-im-internet.de/invstg_2018/__20.html)\n"
        "4. [Bundesbank: Notenbankzinssätze](https://www.bundesbank.de/de/statistiken/geld-und-kapitalmaerkte/zinssaetze-und-renditen/notenbankzinssaetze)\n"
        "5. [ADAC: Neuwagen und Wertverlust](https://www.adac.de/fahrzeugwelt/faq/faq-auto/neuwagen-und-wertverlust/)\n"
        "6. [ADAC: Gebrauchtwagenpreise](https://www.adac.de/rund-ums-fahrzeug/auto-kaufen-verkaufen/gebrauchtwagenkauf/gebrauchtwagenpreise/)"
    )


if __name__ == "__main__":
    main()
