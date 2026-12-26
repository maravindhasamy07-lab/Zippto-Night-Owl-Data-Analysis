# Zippto Night Owl: does night delivery pay?

**Finding:** night delivery loses ₹21.52 per order (day earns ₹97.17). Free night delivery lifts orders 14.85% but lowers night contribution per user by ₹12.48.

- Live dashboard: https://aravindhasamy07-lab-zippto-night-owl-data-analysis-app-hlanil.streamlit.app
- Report with CFO memo: [report/Zippto_Night_Owl_Report.pdf](report/Zippto_Night_Owl_Report.pdf)
- Answer table with queries: [outputs/ANSWERS.md](outputs/ANSWERS.md)

## Run it
```bash
pip install -r requirements.txt
python run.py          # downloads the data, cleans it, answers Q1-Q12, rebuilds data_mart/
python verify.py data  # independent pandas check of the 12 answers
streamlit run app.py
```

## Layout
| Path | What it is |
|---|---|
| `sql/01_clean.sql` | Cleaning layer (DuckDB) |
| `sql/questions/` | One query per question |
| `scenarios.py` | Night P&L scenarios |
| `app.py` | Streamlit dashboard |
| `data_mart/` | Aggregates the dashboard reads (no customer-level rows, raw data not committed) |

## Key decisions
- UTC (`Z`) timestamps converted to IST before any night/day or launch filter.
- One row per `order_id`; test and cancelled orders excluded; city from the store master.
- Refunds follow the parent order's time.
- Store cost is charged for every night-enabled store-night, including empty ones.
- Contribution follows the brief and does not deduct refunds; the report shows why that matters.
