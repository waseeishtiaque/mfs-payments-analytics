import pandas as pd
import streamlit as st
import rules

@st.cache_data
def prepare():
    t = rules.load()
    t["velocity"] = rules.velocity(t)
    t["structuring"] = rules.structuring(t)
    t["odd_hours"] = rules.odd_hours(t)
    t["layering"] = rules.layering(t)
    fraud = set(pd.read_csv("data/fraud_labels.csv")["user_id"])
    return t, fraud

t, fraud = prepare()

st.title("Catch fraud without blocking honest customers")
st.write("Turn the rules on or off and see what happens. The data is made up, not from real people.")

st.subheader("1. Choose your rules")
signs = []
if st.checkbox("Many payments in one hour (6 or more)", value=True):
    signs.append("velocity")
if st.checkbox("Amounts just under a round limit (like 9,700)", value=True):
    signs.append("structuring")
if st.checkbox("Payments between 1 and 6 in the morning", value=True):
    signs.append("odd_hours")
needed = st.slider("How many of these signs before we flag someone?", 1, 3, 2)
use_layering = st.checkbox("Money in, then almost all out within 30 minutes (flags on its own)", value=False)

flagged = set(t[t[signs].sum(axis=1) >= needed]["user_id"])
if use_layering:
    flagged = flagged | set(t[t["layering"]]["user_id"])

caught = len(flagged & fraud)
honest = len(flagged - fraud)

st.subheader("2. See the result")
left, right = st.columns(2)
left.metric("Fraud users caught", f"{caught} of {len(fraud)}")
right.metric("Honest customers flagged", honest)

if honest > 200:
    st.error("Too strict: many honest customers would be angry.")
elif caught < 20:
    st.warning("Too relaxed: most fraud gets through.")
else:
    st.success("A fair balance. Can you do better?")