import sqlite3
import numpy as np
import pandas as pd
from scipy.io import loadmat

CELLS = ["B0005", "B0006", "B0007", "B0018"]
RATED_AH = 2.0

summaries, readings, skipped = [], [], 0

for cell in CELLS:
    raw = loadmat(f"data/{cell}.mat", simplify_cells=True)[cell]["cycle"]
    discharges = [c["data"] for c in raw if c["type"] == "discharge"]

    for number, d in enumerate(discharges, start=1):
        cap = np.ravel(d["Capacity"])
        if cap.size == 0 or not np.isfinite(cap[0]) or cap[0] <= 0.2:
            skipped += 1
            continue

        summaries.append({"cell": cell, "cycle": number,
                          "capacity": float(cap[0]),
                          "soh": 100 * float(cap[0]) / RATED_AH})

        r = pd.DataFrame({"t_s": d["Time"],
                          "voltage": d["Voltage_measured"],
                          "current": d["Current_measured"],
                          "temperature": d["Temperature_measured"]})
        r = r.replace([np.inf, -np.inf], np.nan).dropna()
        readings.append(r.assign(cell=cell, cycle=number))

with sqlite3.connect("battery.db") as con:
    pd.DataFrame(summaries).to_sql("cycles", con, if_exists="replace", index=False)
    pd.concat(readings).to_sql("readings", con, if_exists="replace", index=False)
    con.execute("CREATE INDEX idx_readings ON readings(cell, cycle)")

    print(pd.read_sql("""SELECT cell, COUNT(*) AS n, MIN(soh) AS min_soh,
                         MAX(soh) AS max_soh FROM cycles GROUP BY cell""", con))
print("cycles skipped:", skipped)