import pathlib
import pandas as pd, plotly.graph_objects as go, streamlit as st
from scenarios import load, scenarios

ROOT = pathlib.Path(__file__).parent
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data
def data():
    d = pd.read_csv(ROOT/"data_mart/daily.csv", keep_default_na=False, parse_dates=["date"])
    n, s, e = load()
    return d[d.date >= "2026-09-28"], n, s, e

d, n, s, e = data()

def show(fig, title, ytitle=""):
    fig.update_layout(title=title, yaxis_title=ytitle, height=380, margin=dict(l=10,r=10,t=60,b=10),
                      legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, width="stretch")

def cm_of(df, store_cost):
    return (df.net_revenue - df.rider_cost - df.packaging).sum() - store_cost

st.title("Zippto Night Owl: does the 00:00–04:00 business pay?")
st.caption("Cleaned, delivered orders since launch (28 Sep – 22 Nov 2026, 8 weeks), IST. "
           "Contribution = 22% of (GMV − discount) + delivery fee − rider − packaging − night store cost.")
cities = st.multiselect("City", sorted(d.city.unique()), default=sorted(d.city.unique()))
if not cities:
    st.info("Select at least one city."); st.stop()
d, s, n = d[d.city.isin(cities)], s[s.city.isin(cities)], n[n.city.isin(cities)]
night, day = d[d.daypart=="night"], d[d.daypart=="day"]
store_cost = s.store_cost.sum()

k = st.columns(5)
k[0].metric("Night CM per order", f"₹{cm_of(night, store_cost)/night.orders.sum():.2f}")
k[1].metric("Day CM per order", f"₹{cm_of(day, 0)/day.orders.sum():.2f}")
k[2].metric("Night total contribution", f"₹{cm_of(night, store_cost)/1e5:.2f} lakh")
k[3].metric("Night share of orders", f"{100*night.orders.sum()/d.orders.sum():.1f}%")
k[4].metric("Night on-time", f"{100*night.on_time.sum()/night.orders.sum():.1f}%",
            f"{100*(night.on_time.sum()/night.orders.sum()-day.on_time.sum()/day.orders.sum()):+.1f} pts vs day")

a, b = st.columns(2)
with a:
    fig = go.Figure()
    for part, col, df, cost in [("Night", ORANGE, night, s.groupby("city").store_cost.sum()), ("Day", BLUE, day, 0)]:
        g = df.groupby("city")[["net_revenue","rider_cost","packaging","orders"]].sum()
        v = (g.net_revenue-g.rider_cost-g.packaging-(cost if part=="Night" else 0))/g.orders
        fig.add_bar(x=v.index, y=v.round(2), name=part, marker_color=col, text=v.round(0), textposition="outside")
    show(fig, "Contribution per order by city", "₹ per order")
with b:
    o = n.groupby(["store_id","date"]).orders.sum().groupby("store_id").sum()
    per = (o / s.groupby("store_id").night.nunique()).sort_values()
    unit = n.cm1.sum()/n.orders.sum()
    fig = go.Figure(go.Bar(x=per.index, y=per.round(1), marker_color=ORANGE))
    fig.add_hline(y=2300/unit, line_dash="dash", line_color=GRAY,
                  annotation_text=f"break-even ≈ {2300/unit:.0f} orders/night")
    show(fig, "Night orders per store per night", "orders")

a, b = st.columns(2)
with a:
    wk = lambda x, c: x.groupby(x[c].pipe(pd.to_datetime).dt.to_period("W").dt.start_time)
    v = wk(n,"date").cm1.sum() - wk(s,"night").store_cost.sum()
    show(go.Figure(go.Scatter(x=v.index, y=v.round(), mode="lines+markers", line=dict(color=ORANGE, width=2))).update_yaxes(rangemode="tozero"),
         "Weekly night contribution after store cost", "₹")
with b:
    g = d.groupby(["date","daypart"]).orders.sum().unstack()
    g = g.resample("W").sum()
    fig = go.Figure()
    for part, col in [("night",ORANGE),("day",BLUE)]:
        fig.add_scatter(x=g.index, y=g[part], name=part.title(), line=dict(color=col, width=2))
    show(fig, "Weekly orders (week ending)", "orders")

st.header("Free night delivery experiment (all cities)")
u = e.users
a, b = st.columns(2)
for box, col, title, fmt in [(a,"night_orders","Night orders per assigned user",".3f"),
                             (b,"night_cm","Night contribution per assigned user (₹, before store cost)",".1f")]:
    v = e[col]/u
    with box:
        show(go.Figure(go.Bar(x=["Control (₹25 fee)","Free delivery"],
             y=[v["control"], v["free_delivery"]], marker_color=[BLUE,ORANGE],
             text=[format(v["control"],fmt), format(v["free_delivery"],fmt)], textposition="outside")), title)
st.markdown("**Free delivery lifts night orders 14.85% but cuts night contribution per user by ₹12.48** "
            "(95% CI ₹10.80 to ₹14.16).")

st.header("What would fix it? 8-week night contribution (all cities)")
ret = st.slider("Orders retained in Hyderabad and Gurugram after cutting to 2 night stores each (%)", 50, 100, 90)
sc = scenarios(*load(), retention=ret/100)
fig = go.Figure(go.Bar(y=sc.scenario, x=sc.night_contribution_inr, orientation="h",
      marker_color=[BLUE if x >= 0 else ORANGE for x in sc.night_contribution_inr],
      text=[f"₹{x/1e5:+.2f} L" for x in sc.night_contribution_inr], textposition="auto"))
fig.update_yaxes(autorange="reversed")
show(fig, "Scenarios (L = lakh)")
st.caption("Assumes rider and store costs per unit are unchanged and the experiment's fee response holds for all users. "
           "Refunds are not deducted (per the brief's definition); deducting them would turn the positive scenarios negative.")
