# Finance Calculator

Streamlit web app for personal finance decisions in Germany and in EUR.

## Features

- Real estate purchase vs. renting and ETF investment
- Car leasing vs. buying
- Sparplan calculator with monthly contributions
- Editable assumptions for inflation, capital gains tax, solidarity surcharge, church tax, partial exemption, costs, and returns
- LaTeX-rendered formulas and transparent calculation logic
- Separate Python calculation modules with tests

Note: The tax logic is intentionally simplified. The German Sparer-Pauschbetrag, Vorabpauschale, and special Anlage KAP cases are not fully modeled yet.

## Setup

Recommended with `uv`:

```bash
uv sync --dev
```

Fallback with built-in Python tooling:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

Legacy full app (all scenarios):

```bash
uv run streamlit run app.py
```

Or with the activated `.venv`:

```bash
streamlit run app.py
```

Focused car scenario only:

```bash
uv run streamlit run app_car_income.py
```

Or with the activated `.venv`:

```bash
streamlit run app_car_income.py
```

## Deploy (Render)

This repo includes a `render.yaml` blueprint for the focused car scenario app.

Render startup command:

```bash
streamlit run app_car_income.py --server.address 0.0.0.0 --server.port $PORT --server.headless true
```

Quick flow:

1. Push repository to GitHub.
2. In Render, choose **New +** -> **Blueprint** and select this repository.
3. Render reads `render.yaml` and creates the web service.
4. Open the generated Render URL.

If you later want a minimal dedicated repo for only current functionality, keep only:

- `app_car_income.py`
- `focused_car_app/`
- `requirements.txt`
- `render.yaml`
- `README.md`

Defaults for the focused car scenario are stored in:

```text
focused_car_app/defaults.json
```

You can edit that file directly or use the in-app `Aktuelle Eingaben als Standard speichern` button.

## Tests

```bash
uv run pytest
```

Or with the activated `.venv`:

```bash
pytest
```
