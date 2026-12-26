import sqlite3
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from features import build_features

with sqlite3.connect("battery.db") as con:
    readings = pd.read_sql("SELECT * FROM readings", con)
    cycles = pd.read_sql("SELECT * FROM cycles", con)

df = build_features(readings).merge(
    cycles,
    on=["cell", "cycle"]
)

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