# Battery State of Health (SOH) Pipeline

Loads NASA lithium-ion aging data (B0005, B0006, B0007, B0018),
cleans it and stores it in SQLite. 636 discharge cycles from 4 cells.

## Run
1. `pip install -r requirements.txt`
2. Put the four NASA `.mat` files in `data/`
3. `python src/ingest.py`

## Status
Done: ingestion and storage. Next: features, models, API, dashboard.
