from __future__ import annotations

import streamlit as st

from focused_car_app.calc import calculate
from focused_car_app.defaults import DEFAULTS_PATH, load_defaults, save_defaults
from focused_car_app.types import CarIncomeInput
from focused_car_app.ui import comparison_table, eur, line_chart, render_formula_block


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


def main() -> None:
    defaults = load_defaults()

    # Optional per-user defaults from URL query params (bookmark/share link).
    qp = st.query_params
    url_defaults: dict[str, float] = {}
    for key in defaults:
        if key in qp:
            try:
                url_defaults[key] = float(qp[key])
            except ValueError:
                pass
    defaults = defaults | url_defaults

    # Per-session overrides win over file/url defaults.
    session_defaults = st.session_state.get("user_defaults")
    if isinstance(session_defaults, dict):
        defaults = defaults | session_defaults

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
    if st.button("Aktuelle Eingaben als Standard speichern"):
        current_defaults = {
            "years": float(years),
            "investment_return_rate_percent": float(investment_return_rate_percent),
            "purchase_price": float(purchase_price),
            "monthly_lease_payment": float(monthly_lease_payment),
            "monthly_insurance_costs": float(monthly_insurance_costs),
            "monthly_workshop_costs": float(monthly_workshop_costs),
            "resale_value_rate_percent": float(resale_value_rate * 100.0),
        }
        st.session_state["user_defaults"] = current_defaults
        st.success("Standards für diese Sitzung gespeichert.")

    save_cols = st.columns(2)
    with save_cols[0]:
        if st.button("Als URL-Standard speichern"):
            current_defaults = {
                "years": float(years),
                "investment_return_rate_percent": float(investment_return_rate_percent),
                "purchase_price": float(purchase_price),
                "monthly_lease_payment": float(monthly_lease_payment),
                "monthly_insurance_costs": float(monthly_insurance_costs),
                "monthly_workshop_costs": float(monthly_workshop_costs),
                "resale_value_rate_percent": float(resale_value_rate * 100.0),
            }
            st.query_params.clear()
            for key, value in current_defaults.items():
                st.query_params[key] = str(value)
            st.success("URL-Parameter gesetzt. Link kopieren oder als Lesezeichen speichern.")
    with save_cols[1]:
        if st.button("Projekt-Standarddatei speichern (Server)"):
            save_defaults(
                {
                    "years": years,
                    "investment_return_rate_percent": investment_return_rate_percent,
                    "purchase_price": purchase_price,
                    "monthly_lease_payment": monthly_lease_payment,
                    "monthly_insurance_costs": monthly_insurance_costs,
                    "monthly_workshop_costs": monthly_workshop_costs,
                    "resale_value_rate_percent": resale_value_rate * 100.0,
                }
            )
            st.success(f"Standards in Datei gespeichert: {DEFAULTS_PATH.relative_to(DEFAULTS_PATH.parent.parent)}")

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
        line_chart(result.series, ["Kaufen: Restwert + Depot", "Leasing: Depotwert"], "Endbestand über Zeit"),
        use_container_width=True,
    )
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
