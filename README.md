# 🛒 FMCG Sales Intelligence: Star-Schema Warehouse & Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fmcg-sales-intelligence.streamlit.app/)  
**Live demo:** https://fmcg-sales-intelligence.streamlit.app/

An end-to-end analytics project for a grocery retailer: weekly scanner-data summaries → **ETL with data-quality checks** → **star-schema data model** → **analytical SQL layer** → interactive **Streamlit** dashboard and **Power BI** report.

> The dataset is **real**: 1995 weekly scanner data from [Dominick's Finer Foods](https://www.chicagobooth.edu/research/kilts/research-data/dominicks) (Kilts Center for Marketing, University of Chicago Booth School of Business; academic-use data, please acknowledge the Kilts Center). It covers 5 Dominick's categories grouped into 3: Beverages (soft drinks, beer), Snacks (snack crackers, cookies) and Dairy (cheese), summarised to 1,232 rows (week x category x store cluster x promo flag). The raw files are not stored here. Dominick's has no sales channels, so `Channel` is the store cluster (A-D). Amounts are US dollars, not euros. Rows with missing or implausible margins are dropped.

![Streamlit dashboard with KPI cards, monthly revenue trend, category revenue and promotional uplift table](docs/dashboard.png)

## 🏗️ Architecture

```
data/dominicks.py          Dominick's download + weekly summary (CSV)
        │
        ▼
src/etl_pipeline.py        data-quality checks → dimension & fact tables
        │
        ▼
data/processed/            star schema (fact_sales + 3 dimensions)
        │
        ├──► sql/analytics_queries.sql   ◄── src/run_sql.py (SQLite)
        ├──► src/app.py                  Streamlit dashboard
        └──► FMCG_PowerBI/               Power BI report (PBIP)
```

## 🧱 Data Model

| Table | Grain / Content | Key columns |
|---|---|---|
| `fact_sales` | One row per week, category, store cluster and promo flag | `TransactionID`, `date_id`, `product_id`, `channel_id`, `UnitsSold`, `NetRevenue`, `GrossMargin`, `MarginPct`, `IsPromo` |
| `dim_date` | One row per week start date (Thursday) | `date_id`, `full_date`, `year`, `month`, `year_month`, `day_of_week` |
| `dim_product` | Product category | `product_id`, `Category` |
| `dim_channel` | Store cluster A-D (used as the sales channel) | `channel_id`, `Channel` |

## ✅ Data-Quality Checks

The ETL step stops with a clear error before loading if the raw data breaks a business rule:

- `UnitsSold` must be strictly positive
- `NetRevenue` must not be negative

## 📊 Analytical SQL Layer

[`sql/analytics_queries.sql`](sql/analytics_queries.sql) answers four business questions:

| # | Question | SQL techniques |
|---|---|---|
| 1 | Which channels drive revenue and margin? | Multi-table joins, aggregation |
| 2 | How does revenue develop month over month? | CTE, `LAG()` window function |
| 3 | How much do promotions lift unit sales per category? | Conditional aggregation |
| 4 | What share of revenue does each category contribute? | CTE, `SUM() OVER ()`, `DENSE_RANK()` |

`src/run_sql.py` loads the star schema into an in-memory SQLite database and runs every query. Sample output:

```
=== 3. Promotional Lift by Product Category ===
 Category  avg_units_promo  avg_units_base  promo_lift_pct
Beverages         68774.19        87697.54          -21.58
   Snacks         19927.14        36166.14          -44.90
    Dairy         23799.69        45710.83          -47.93
```

Each row of the data is a weekly summary of either the promo-flagged or the non-promo sales, so this compares units per summary row and is not a true promotional lift.

## 📈 Power BI Version

[`FMCG_PowerBI/`](FMCG_PowerBI/) rebuilds the analysis as a Power BI Project (`.pbip`) on the same star schema:

- **Power Query (M):** parameterised CSV loading and a data-quality table
- **Data model:** three one-to-many relationships and a marked date table
- **DAX:** 14 measures covering KPIs, promotional lift, time intelligence and ranking
- **Report:** Executive Overview, Channel Performance, Promotion and Growth, Data Quality

![Executive Overview page of the Power BI report](docs/powerbi/1-executive-overview.png)

Open `FMCG_Sales_Intelligence.pbip` in Power BI Desktop and click **Refresh**. See the
[Power BI guide](FMCG_PowerBI/README.md) for setup, expected figures and all report pages.

## 📚 Dataset

| | |
|---|---|
| **Name** | Dominick's Dataset: weekly store-level scanner data from Dominick's Finer Foods (Chicago) |
| **Source** | [Kilts Center for Marketing, University of Chicago Booth School of Business](https://www.chicagobooth.edu/research/kilts/research-data/dominicks) |
| **Used** | Calendar year 1995; movement files for soft drinks, beer, snack crackers, cookies and cheese, plus the store file for store clusters |
| **Terms** | For academic research purposes only; users must acknowledge the Kilts Center for Marketing at the University of Chicago Booth School of Business |
| **In this repo** | Only the weekly summary `data/raw_fmcg_data.csv` (1,232 rows) and the star schema in `data/processed/`. The raw files are not stored; `python -m data.dominicks --refresh` downloads them. |

## 🚀 Quickstart

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 1. (optional) re-download Dominick's (~270 MB, needs `pip install requests`) and rebuild the star schema
python -m data.dominicks --refresh
python -m src.etl_pipeline

# 2. run the SQL analytics layer
python -m src.run_sql

# 3. launch the dashboard
streamlit run src/app.py
```

Run all commands from the repository root. The processed star-schema tables are committed, so steps 2 and 3 work right after cloning.

Or run the dashboard with Docker, then open http://localhost:8501:

```bash
docker build -t fmcg-dashboard .
docker run --rm -p 8501:8501 fmcg-dashboard
```

## 🧪 Tests

```bash
pip install pytest
python -m pytest tests/
```

The tests cover the dashboard, the data-quality checks, reproducibility of the committed star schema, the
figures quoted for the SQL queries, and the consistency of the Power BI files. GitHub Actions runs them on
pushes and pull requests to `main`.

## 🛠️ Tech Stack

Python · SQL (SQLite) · Pandas · Streamlit · Plotly · Power BI (DAX, Power Query) · Docker · pytest

## 📄 License

[MIT](LICENSE)
