# Battery State of Health (SOH) Pipeline

Loads NASA lithium-ion aging data (B0005, B0006, B0007, B0018),
cleans it and stores it in SQLite. 636 discharge cycles from 4 cells.

## Run
1. `pip install -r requirements.txt`
2. Put the four NASA `.mat` files in `data/`
3. `python src/ingest.py`

## Results
Mean absolute error in SOH points, leave-one-cell-out, early features only.

| Model | MAE |
|---|---|
| Mean guess | 8.59 |
| Linear regression | 3.82 |
| Random forest | 2.36 |

## API, dashboard and tests
- `python src/api.py`
- `streamlit run src/dashboard.py`
- `PYTHONPATH=src python -m pytest`

## Limitations
Only 4 cells from one dataset. Alert thresholds are demo values.
