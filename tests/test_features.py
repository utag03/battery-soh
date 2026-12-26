import numpy as np
import pandas as pd
from features import build_features

def make(seconds):
    t = np.arange(0, seconds + 1, 10)
    return pd.DataFrame({"cell": "X", "cycle": 1, "t_s": t,
                         "voltage": 4.2 - t / 10000,
                         "temperature": 24 + t / 100})

def test_feature_values():
    row = build_features(make(1500)).iloc[0]
    assert np.isclose(row.v_drop, 0.09)
    assert np.isclose(row.temp_rise, 10)

def test_short_cycle_is_skipped():
    assert build_features(make(500)).empty
