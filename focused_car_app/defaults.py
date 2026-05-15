from __future__ import annotations

import json
from pathlib import Path

DEFAULTS_PATH = Path(__file__).parent / "defaults.json"
FALLBACK_DEFAULTS = {
    "years": 10,
    "investment_return_rate_percent": 6.0,
    "purchase_price": 45_000.0,
    "monthly_lease_payment": 450.0,
    "monthly_insurance_costs": 120.0,
    "monthly_workshop_costs": 150.0,
    "resale_value_rate_percent": 45.0,
}


def load_defaults() -> dict[str, float]:
    if not DEFAULTS_PATH.exists():
        return FALLBACK_DEFAULTS.copy()
    with DEFAULTS_PATH.open("r", encoding="utf-8") as file:
        saved_defaults = json.load(file)
    return FALLBACK_DEFAULTS | saved_defaults


def save_defaults(defaults: dict[str, float]) -> None:
    DEFAULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DEFAULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(defaults, file, indent=2, ensure_ascii=False)
        file.write("\n")
