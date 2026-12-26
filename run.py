"""Run cleaning + the 12 questions, and export the small aggregates the dashboard reads.
Usage: python run.py [path_to_dataset_folder]   (downloads the dataset if no path is given)"""
import sys, io, zipfile, urllib.request, pathlib
import duckdb, pandas as pd

ROOT = pathlib.Path(__file__).parent
URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"

def data_dir():
    if len(sys.argv) > 1:
        return pathlib.Path(sys.argv[1])
    d = ROOT / "data"
    if not list(d.rglob("orders.csv")):
        zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL).read())).extractall(d)
    return next(d.rglob("orders.csv")).parent

con = duckdb.connect()
con.execute((ROOT / "sql/01_clean.sql").read_text().replace("{data}", data_dir().as_posix()))

QUESTIONS = [l.split(". ", 1)[1] for l in [
 "1. Delivered orders after cleaning (16 weeks)", "2. Net GMV by city since launch (INR)",
 "3. Night share of orders since launch", "4. AOV since launch (INR)", "5. On-time % since launch",
 "6. Contribution margin per order since launch (INR)", "7. City with most negative CM per night order",
 "8. Night repeat rate", "9. Refund rate since launch", "10. Duplicate rows removed",
 "11. Raw rows stamped in UTC", "12. Night orders per assigned user, and lift"]]
rows = []
for i, q in enumerate(QUESTIONS, 1):
    sql = (ROOT / f"sql/questions/q{i:02d}.sql").read_text().strip()
    res = con.execute(sql).df()
    ans = "; ".join(", ".join(f"{k}={v}" for k, v in r.items()) for r in res.to_dict("records"))
    rows.append({"q": i, "question": q, "answer": ans, "query": sql})
    print(i, ans)
ans = pd.DataFrame(rows)
ans.to_csv(ROOT / "outputs/answers.csv", index=False)
md = "# Answer table\n\nShared cleaning logic: [`sql/01_clean.sql`](../sql/01_clean.sql)\n\n"
for r in rows:
    md += f"## Q{r['q']}. {r['question']}\n\n**Answer:** {r['answer']}\n\n```sql\n{r['query']}\n```\n\n"
(ROOT / "outputs/ANSWERS.md").write_text(md)

def save(name, sql):
    con.execute(sql).df().to_csv(ROOT / f"data_mart/{name}.csv", index=False)

# Additive aggregates for the dashboard (no customer-level data is published)
save("daily", """SELECT CAST(ts_ist AS DATE) AS date, city, store_id, daypart, promo_code,
  count(*) orders, sum(gmv) gmv, sum(discount) discount, sum(delivery_fee) delivery_fee,
  sum(refund_gmv) refunds, sum(net_revenue) net_revenue, sum(rider_cost) rider_cost,
  sum(packaging_cost) packaging,
  count(*) FILTER (delivered_minutes<=promised_minutes) on_time
  FROM orders_clean GROUP BY ALL ORDER BY ALL""")
save("store_nights", "SELECT * FROM store_nights ORDER BY ALL")
save("experiment", """
  WITH u AS (SELECT customer_id, experiment_group FROM assignment),
  o AS (SELECT customer_id,
     count(*) FILTER (since_launch AND daypart='night') night_orders,
     count(*) FILTER (since_launch AND daypart='day') day_orders,
     count(*) FILTER (NOT since_launch AND daypart='night') pre_night_orders,
     count(*) FILTER (NOT since_launch) pre_orders,
     coalesce(sum(net_revenue-rider_cost-packaging_cost) FILTER (since_launch AND daypart='night'),0) night_cm,
     coalesce(sum(net_revenue-rider_cost-packaging_cost) FILTER (since_launch AND daypart='day'),0) day_cm
     FROM orders_clean GROUP BY 1)
  SELECT experiment_group, count(*) users,
    sum(coalesce(night_orders,0)) night_orders, sum(coalesce(day_orders,0)) day_orders,
    sum(coalesce(pre_night_orders,0)) pre_night_orders, sum(coalesce(pre_orders,0)) pre_orders,
    sum(coalesce(night_cm,0)) night_cm, sum(coalesce(day_cm,0)) day_cm,
    var_samp(coalesce(night_orders,0)) var_night_orders,
    var_samp(coalesce(night_cm,0)) var_night_cm,
    var_samp(coalesce(day_orders,0)) var_day_orders
  FROM u LEFT JOIN o USING (customer_id) GROUP BY 1 ORDER BY 1""")
