import pandas as pd

def load():
    return pd.read_csv("data/transactions.csv", parse_dates=["timestamp"])

def velocity(t):
    hour = t["timestamp"].dt.floor("h")
    count = t.groupby(["user_id", hour])["txn_id"].transform("count")
    return count >= 6

def structuring(t):
    hit = pd.Series(False, index=t.index)
    for limit in [10000, 25000, 50000, 100000]:
        hit = hit | ((t["amount"] < limit) & (t["amount"] >= limit - 800))
    return hit

def odd_hours(t):
    return t["timestamp"].dt.hour.between(1, 5)

def layering(t):
    money_in = t[t["txn_type"] == "cash_in"]
    money_out = t[t["txn_type"] == "cash_out"]
    pairs = money_in.merge(money_out, on="user_id", suffixes=("_in", "_out"))
    minutes = (pairs["timestamp_out"] - pairs["timestamp_in"]).dt.total_seconds() / 60
    share = pairs["amount_out"] / pairs["amount_in"]
    bad = pairs[(minutes > 0) & (minutes <= 30) & (share >= 0.85) & (share <= 1)]
    return t["user_id"].isin(bad["user_id"])

if __name__ == "__main__":
    t = load()
    score = velocity(t).astype(int) + structuring(t).astype(int) + odd_hours(t).astype(int)
    old = set(t[score >= 2]["user_id"])
    new = old | set(t[layering(t)]["user_id"])
    fraud = set(pd.read_csv("data/fraud_labels.csv")["user_id"])
    print("Old rules: caught", len(old & fraud), "of", len(fraud), "| honest users flagged", len(old - fraud))
    print("New rules: caught", len(new & fraud), "of", len(fraud), "| honest users flagged", len(new - fraud))