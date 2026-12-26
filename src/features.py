import numpy as np
import pandas as pd

FEATURES = ["v_100", "v_500", "v_1000", "v_drop", "temp_rise"]

def build_features(readings):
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
                     "dis_time": g.t_s.max(),
                     "t_max": g.temperature[g.t_s <= 1000].max()})
    return pd.DataFrame(rows)