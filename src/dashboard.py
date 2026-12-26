import sqlite3
import pandas as pd
import requests
import streamlit as st

con = sqlite3.connect("battery.db")
cycles = pd.read_sql("SELECT * FROM cycles", con)

st.title("Battery Health Dashboard")
cell = st.selectbox("Cell", cycles.cell.unique(), index=3)
history = cycles[cycles.cell == cell]
cycle = st.slider("Cycle", 1, int(history.cycle.max()), 100)

try:
    reply = requests.get(f"http://127.0.0.1:5001/predict/{cell}/{cycle}", timeout=5)
    reply.raise_for_status()
    res = reply.json()
except requests.RequestException:
    st.error("Prediction service unavailable. Start it with: python src/api.py")
    st.stop()
actual = history[history.cycle == cycle].soh.iloc[0]
a, b = st.columns(2)
a.metric("Predicted SOH (%)", res["predicted_soh"])
b.metric("Actual SOH (%)", round(actual, 2))
for alert in res["alerts"]:
    st.error(alert)

r = pd.read_sql("SELECT * FROM readings WHERE cell=? AND cycle=?",
                con, params=(cell, cycle))
st.line_chart(r, x="t_s", y="voltage")
st.line_chart(r, x="t_s", y="temperature")
st.line_chart(history, x="cycle", y="soh")