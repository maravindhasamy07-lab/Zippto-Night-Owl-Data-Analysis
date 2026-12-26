"""Night P&L scenarios for the 8 weeks since launch. Reads data_mart only."""
import pandas as pd, pathlib
ROOT = pathlib.Path(__file__).parent

def load():
    d = pd.read_csv(ROOT/"data_mart/daily.csv", keep_default_na=False)
    s = pd.read_csv(ROOT/"data_mart/store_nights.csv")
    e = pd.read_csv(ROOT/"data_mart/experiment.csv").set_index("experiment_group")
    n = d[(d.daypart=="night") & (d.date>="2026-09-28")].copy()
    n["cm1"] = n.net_revenue-n.rider_cost-n.packaging
    return n, s, e

def scenarios(n, s, e, retention=1.0):
    users = e.users.sum(); c = e.loc["control"]; t = e.loc["free_delivery"]
    # scale factors taken from the experiment: "everyone behaves like group X"
    now_orders, now_cm = e.night_orders.sum(), e.night_cm.sum()
    fee_o = c.night_orders/c.users*users/now_orders
    fee_cm = c.night_cm/c.users*users/now_cm
    free_cm = t.night_cm/t.users*users/now_cm
    city_cm1 = n.groupby("city").cm1.sum()
    city_cost = s.groupby("city").store_cost.sum()
    out = []
    add = lambda name, cm1, cost: out.append({"scenario": name, "night_contribution_inr": round((cm1-cost).sum())})
    add("Today (half of users get free delivery)", city_cm1, city_cost)
    add("Free night delivery for everyone", city_cm1*free_cm, city_cost)
    add("Rs 25 night fee for everyone", city_cm1*fee_cm, city_cost)
    half = city_cost.copy()
    for k in ["Hyderabad","Gurugram"]: half[k] /= 2
    cm = city_cm1*fee_cm
    for k in ["Hyderabad","Gurugram"]: cm[k] *= retention
    add("Rs 25 fee + 2 (not 4) night stores in Hyderabad and Gurugram", cm, half)
    add("Rs 25 fee + night only in Bengaluru and Mumbai", cm[["Bengaluru","Mumbai"]], city_cost[["Bengaluru","Mumbai"]])
    add("Stop night delivery", city_cm1*0, city_cost*0)
    return pd.DataFrame(out)

if __name__ == "__main__":
    n,s,e = load()
    for r in (1.0, 0.9, 0.8):
        print("retention", r); print(scenarios(n,s,e,r).to_string(index=False))
    print(n.groupby("city").cm1.sum()/n.groupby("city").orders.sum())
