import sqlite3
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

with sqlite3.connect("battery.db") as con:
    readings = pd.read_sql("SELECT * FROM readings", con)
    cycles = pd.read_sql("SELECT * FROM cycles", con)

rows = []
for (cell, cycle), g in readings.groupby(["cell", "cycle"]):
    g = g.sort_values("t_s")
    if g.t_s.max() < 1000:
        continue
    v = np.interp([100, 500, 1000], g.t_s, g.voltage)
    temp = np.interp([0, 1000], g.t_s, g.temperature)
    rows.append({"cell": cell, "cycle": cycle,
                 "v_100": v[0], "v_500": v[1], "v_1000": v[2],
                 "v_drop": v[0] - v[2], "temp_rise": temp[1] - temp[0],
                 "dis_time": g.t_s.max()})

df = pd.DataFrame(rows).merge(cycles, on=["cell", "cycle"])

early = ["v_100", "v_500", "v_1000", "v_drop", "temp_rise"]
feature_sets = {"early_only": early, "with_dis_time": early + ["dis_time"]}
models = {"mean_guess": DummyRegressor(),
          "linear": LinearRegression(),
          "random_forest": RandomForestRegressor(n_estimators=300, random_state=0)}

results = []
for test_cell in df.cell.unique():
    train, test = df[df.cell != test_cell], df[df.cell == test_cell]
    for fname, feats in feature_sets.items():
        for mname, model in models.items():
            model.fit(train[feats], train.soh)
            mae = mean_absolute_error(test.soh, model.predict(test[feats]))
            results.append({"features": fname, "model": mname,
                            "test_cell": test_cell, "mae": mae})

res = pd.DataFrame(results)
res.to_csv("results.csv", index=False)
print("rows used:", len(df))
print(res.pivot_table(index=["features", "model"], columns="test_cell",
                      values="mae", margins=True).round(2))