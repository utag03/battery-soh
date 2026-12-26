import sqlite3
import joblib
import pandas as pd
from flask import Flask, jsonify
from sklearn.ensemble import RandomForestRegressor
from features import FEATURES, build_features

TRAIN_CELLS = ["B0005", "B0006", "B0007"]   # B0018 stays unseen

with sqlite3.connect("battery.db") as con:
    data = build_features(pd.read_sql("SELECT * FROM readings", con))
    data = data.merge(pd.read_sql("SELECT * FROM cycles", con), on=["cell", "cycle"])

train = data[data.cell.isin(TRAIN_CELLS)]
model = RandomForestRegressor(n_estimators=300, random_state=0)
model.fit(train[FEATURES], train.soh)
joblib.dump(model, "model.joblib")

app = Flask(__name__)

@app.get("/predict/<cell>/<int:cycle>")
def predict(cell, cycle):
    cell_data = data[data.cell == cell].sort_values("cycle")
    row = cell_data[cell_data.cycle == cycle]
    if row.empty:
        return jsonify(error="cell or cycle not found"), 404

    soh = float(model.predict(row[FEATURES])[0])
    alerts = []
    if soh < 80:
        alerts.append("SOH below 80%")
    if row.t_max.iloc[0] > 40:          # demo threshold
        alerts.append("over-temperature")
    if cell_data.v_500.iloc[0] - row.v_500.iloc[0] > 0.1:   # demo threshold
        alerts.append("voltage drift")

    return jsonify(cell=cell, cycle=cycle, predicted_soh=round(soh, 2),
                   seen_in_training=cell in TRAIN_CELLS, alerts=alerts)

if __name__ == "__main__":
    app.run(port=5001)