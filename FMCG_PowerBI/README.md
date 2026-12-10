# FMCG Sales Intelligence: Power BI version

A Power BI rebuild of the Streamlit dashboard in this repo. It uses the same star schema
(`fact_sales` + `dim_date`, `dim_product`, `dim_channel`) and answers the same four SQL questions with DAX.

| Layer | What it shows |
|---|---|
| **Power Query (M)** | One reusable `GetCsv` function, a `DataBaseUrl` parameter (GitHub URL or local folder), typed columns, derived columns, and a `dq_checks` query that rebuilds the ETL assertions plus key-integrity checks |
| **Data model** | Star schema, 3 one-to-many relationships, marked date table (`dim_date[full_date]`), hidden keys, `Month Name` sorted by month number |
| **DAX** | 14 measures in 4 display folders: core KPIs, promotion, time intelligence (`DATEADD`, `TOTALYTD`), mix and ranking (`ALLSELECTED`, `RANKX`) |
| **Report** | 4 pages: Executive Overview, Channel Performance, Promotion and Growth, Data Quality |

## Open it

1. Use a current version of Power BI Desktop (tested with 2.160, November 2026, with no preview
   settings changed). An older version may need the Power BI Project (.pbip), TMDL and PBIR preview
   features switched on under File, Options and settings, Options, Preview features.
2. Open `FMCG_Sales_Intelligence.pbip`.
3. A PBIP stores no data, so click **Refresh**. When asked how to connect to
   `raw.githubusercontent.com`, choose **Anonymous**.
   If Power BI then asks for **privacy levels**, choose **Public** (the data is public and synthetic)
   and click **Save**.
4. To load local files instead: Home, Transform data, Manage parameters, set `DataBaseUrl`
   to the full path of `data\processed` in your clone (for example
   `C:\Users\you\fmcg-sales-intelligence-dashboard\data\processed`).
5. Save as `.pbix` (File, Save as) if you want a single file to share or publish.

If the project will not open, use `fallback/`: create a blank report, paste each query from
`PowerQuery_queries.m` (create `DataBaseUrl` as a text parameter first), set the relationships and
mark `dim_date` as a date table, then paste the measures from `DAX_measures.dax`.

## Check it against the SQL (expected values from the committed data)

The data is real (Dominick's Finer Foods scanner data, 1995, summarised per week, store cluster and promo flag); see the main README. Amounts are US dollars. "Orders" counts the 1,232 weekly summary rows, and "Channel" is the Dominick's store cluster.

Headline KPIs with no filters: net revenue **111,570,739.25**, gross margin **29,060,238.23**,
gross margin % **26.05%**, units **58,115,627**, orders **1,232**.

**Channel performance (SQL query 1)**

| Channel | Orders | Units | Net revenue | Gross margin | Margin % |
|---|---|---|---|---|---|
| Store cluster D | 308 | 19,268,591 | 38,038,727.57 | 9,882,947.34 | 25.98% |
| Store cluster A | 308 | 15,711,688 | 30,864,477.56 | 8,248,516.66 | 26.72% |
| Store cluster C | 308 | 14,119,992 | 26,221,012.89 | 6,662,610.46 | 25.41% |
| Store cluster B | 308 | 9,015,356 | 16,446,521.23 | 4,266,163.77 | 25.94% |

**Month-over-month revenue (SQL query 2)**

| Month | Revenue | Previous month | MoM % |
|---|---|---|---|
| 1995-01 | 8,990,568.36 |  |  |
| 1995-02 | 7,632,563.49 | 8,990,568.36 | -15.10% |
| 1995-03 | 10,789,478.97 | 7,632,563.49 | 41.36% |
| 1995-04 | 9,067,222.13 | 10,789,478.97 | -15.96% |
| 1995-05 | 8,127,509.99 | 9,067,222.13 | -10.36% |
| 1995-06 | 11,487,536.00 | 8,127,509.99 | 41.34% |
| 1995-07 | 8,279,594.31 | 11,487,536.00 | -27.93% |
| 1995-08 | 11,564,243.91 | 8,279,594.31 | 39.67% |
| 1995-09 | 9,598,184.23 | 11,564,243.91 | -17.00% |
| 1995-10 | 6,969,270.55 | 9,598,184.23 | -27.39% |
| 1995-11 | 10,245,941.66 | 6,969,270.55 | 47.02% |
| 1995-12 | 8,818,625.65 | 10,245,941.66 | -13.93% |

**Promotional lift (SQL query 3)**

Each summary row holds only the promo-flagged (or only the non-promo) sales of one week and cluster, so this compares
average units per summary row and is **not** a true promotional lift. It comes out negative here.

| Category | Avg units promo | Avg units base | Promo lift % |
|---|---|---|---|
| Beverages | 68,774.19 | 87,697.54 | -21.58% |
| Snacks | 19,927.14 | 36,166.14 | -44.90% |
| Dairy | 23,799.69 | 45,710.83 | -47.93% |

**Category contribution (SQL query 4)**

| Category | Net revenue | % of total | Rank |
|---|---|---|---|
| Beverages | 58,472,243.05 | 52.41% | 1 |
| Dairy | 29,133,821.47 | 26.11% | 2 |
| Snacks | 23,964,674.73 | 21.48% | 3 |

Data Quality page: all six checks should show PASS with 0 violations.

> The figures above come from the real 1995 data and were computed with SQL on the committed CSVs. The Verification
> section and screenshots below predate the switch from synthetic data and have not been re-run in Power BI Desktop.

## Verification

Tested in Power BI Desktop 2.160 on Windows: the project opens, refreshes from GitHub, all 14
measures evaluate without errors, every data-quality check passes, and the figures queried from the loaded
model match an independent calculation in pandas. The screenshots below come from that run.

`tests/test_powerbi.py` checks the files' consistency on every CI run; it does not start Power BI.

## Screenshots

**Executive Overview**

![Executive Overview page in Power BI Desktop](../docs/powerbi/1-executive-overview.png)

**Channel Performance**

![Channel Performance page in Power BI Desktop](../docs/powerbi/2-channel-performance.png)

**Promotion and Growth**

![Promotion and Growth page in Power BI Desktop](../docs/powerbi/3-promotion-and-growth.png)

**Data Quality**

![Data Quality page in Power BI Desktop](../docs/powerbi/4-data-quality.png)

## Notes

- Measures are explicit (implicit measures are discouraged), so always use the measure, not the raw column.
- `Revenue MoM %` is blank for January because there is no December 1994 in the data, same as `LAG()` in SQL.
- The refresh uses `Web.Contents(..., [RelativePath = ...])` so the source stays a static URL
  and can be refreshed in the Power BI service later.
