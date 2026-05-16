# Finance Calculator (Focused Car Scenario)

Streamlit app for comparison:
- buy car by selling depot now, vs.
- lease car from monthly income while depot stays invested.

This README reflects the app as the primary deployable artifact.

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

```bash
uv run streamlit run app_car_income.py
```

Or with the activated `.venv`:

```bash
streamlit run app_car_income.py
```

## Deploy (Render)

This repo includes a `render.yaml` blueprint for the car scenario app.

Render startup command:

```bash
streamlit run app_car_income.py --server.address 0.0.0.0 --server.port $PORT --server.headless true
```

Quick flow:

1. Push repository to GitHub.
2. In Render, choose **New +** -> **Blueprint** and select this repository.
3. Render reads `render.yaml` and creates the web service.
4. Open the generated Render URL.

Minimal repo content for this app:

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

