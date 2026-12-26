"""Independent pandas re-computation of the 12 answers (no shared code with the SQL)."""
import sys, pandas as pd
p = sys.argv[1]
r = pd.read_csv(f"{p}/orders.csv")
utc = r.created_at.str.endswith("Z")
print("Q11", utc.sum(), "Q10", len(r)-r.order_id.nunique())
r["t"] = pd.to_datetime(r.created_at.str.rstrip("Z").str.replace("T"," ")) + pd.to_timedelta(utc*330, unit="min")
u = r.drop_duplicates("order_id", keep="last")
ref = u[u.status=="REFUNDED"]; ref = ref.groupby(ref.order_id.str[:-2]).gmv.sum().abs()
o = u[(u.status=="DELIVERED") & ~u.is_test].copy()
s = pd.read_csv(f"{p}/stores.csv"); o = o.drop(columns="city").merge(s, on="store_id")
o["ref"] = o.order_id.map(ref).fillna(0); o["night"] = o.t.dt.hour < 4
print("Q1", len(o))
w = o[o.t >= "2026-09-28"].copy()
w["net"] = w.gmv-w.ref
print("Q2", w.groupby("city").net.sum().sort_values(ascending=False).round(2).to_dict())
print("Q3", round(100*w.night.mean(),2), "Q4", w.groupby("night").gmv.mean().round(2).to_dict())
w["ot"] = w.delivered_minutes <= w.promised_minutes
print("Q5", (100*w.groupby("night").ot.mean()).round(2).to_dict())
h = pd.read_csv(f"{p}/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
w["cm"] = .22*(w.gmv-w.discount)+w.delivery_fee-w.t.dt.hour.map(h)-7
nights = (w.t.max().normalize()-pd.Timestamp("2026-09-28")).days+1
cost = s[s.night_enabled].groupby("city").size()*nights*2300
g = w.groupby("night")
print("Q6 night", round((g.cm.sum()[True]-cost.sum())/g.size()[True],2), "day", round(g.cm.mean()[False],2))
c = w[w.night].groupby("city").cm
print("Q7", ((c.sum()-cost)/c.size()).round(2).sort_values().to_dict())
k = w[w.night].customer_id.value_counts()
print("Q8", round(100*(k>=2).mean(),2))
x = g[["ref","gmv"]].sum(); print("Q9", (100*x.ref/x.gmv).round(2).to_dict())
a = pd.read_csv(f"{p}/experiment_assignment.csv")
per = w[w.night].merge(a, on="customer_id").experiment_group.value_counts()/a.experiment_group.value_counts()
print("Q12", per.round(4).to_dict(), round(100*(per["free_delivery"]/per["control"]-1),2))
