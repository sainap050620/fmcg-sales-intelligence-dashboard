"""Real FMCG sales data from the Dominick's Finer Foods scanner dataset.

Source: Kilts Center for Marketing, University of Chicago Booth School of Business,
"Dominick's Dataset" (store-level weekly scanner data, Chicago, 1989-1997):
https://www.chicagobooth.edu/research/kilts/research-data/dominicks
The data is for academic research purposes only; please acknowledge the Kilts Center
when you reuse it. The raw files are NOT stored in this repo.

`python -m data.dominicks --refresh` downloads the category movement files (about 270 MB) and
the store file, keeps calendar year 1995 and writes a small weekly summary,
`data/raw_fmcg_data.csv`, which the ETL reads. Each row is one week x category x store cluster
x promo flag:

    TransactionID  key built from week, category, cluster and promo flag
    Date           first day (Thursday) of the Dominick's week
    Category       Beverages (soft drinks, beer), Snacks (snack crackers, cookies), Dairy (cheese)
    Channel        store cluster A-D from the Dominick's store file. The dataset has no sales
                   channels, so the store cluster is the closest real segmentation of the stores
    UnitsSold      sum of MOVE (units sold)
    NetRevenue     sum of PRICE * MOVE / QTY
    GrossMargin    NetRevenue * PROFIT / 100 (PROFIT is Dominick's gross margin percent)
    IsPromo        1 if the retailer flagged a deal (SALE = B bonus buy, C coupon, S price reduction)

Rows with a missing or implausible margin (PROFIT <= 0 or >= 100), invalid records (OK = 0)
and stores without a cluster are dropped.
"""
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

BASE = "https://www.chicagobooth.edu"
MOVEMENT = BASE + "/-/media/enterprise/centers/kilts/datasets/dominicks-dataset/movement_csv-files/{}.zip"
DEMO = BASE + "/boothsitecore/docs/dff/store-demos-customer-count/demo_stata.zip"
CATEGORIES = {"wsdr": "Beverages", "wber": "Beverages", "wsna": "Snacks", "wcoo": "Snacks", "wche": "Dairy"}
WEEK1 = pd.Timestamp("1989-09-14")  # Dominick's week 1 starts on this Thursday
YEAR = 1995
OUT_PATH = Path(__file__).resolve().parent / "raw_fmcg_data.csv"


def _get(url: str) -> bytes:
    import requests

    resp = requests.get(url, timeout=900)
    resp.raise_for_status()
    return resp.content


def store_clusters() -> pd.Series:
    with zipfile.ZipFile(io.BytesIO(_get(DEMO))) as z:
        demo = pd.read_stata(z.open("demo.dta"))
    demo = demo[demo["store"].notna() & demo["scluster"].str.strip().ne("")]
    return demo.set_index(demo["store"].astype(int))["scluster"].str.strip()


def summarise(movement: pd.DataFrame, category: str, clusters: pd.Series) -> pd.DataFrame:
    weeks = pd.Series(WEEK1 + pd.to_timedelta((movement["WEEK"] - 1) * 7, unit="D"), index=movement.index)
    m = movement[(weeks.dt.year == YEAR) & (movement["OK"] == 1) & (movement["PROFIT"] > 0)
                 & (movement["PROFIT"] < 100) & (movement["MOVE"] > 0) & (movement["PRICE"] > 0)].copy()
    m["Date"] = weeks[m.index].dt.strftime("%Y-%m-%d")
    m["Channel"] = "Store cluster " + m["STORE"].map(clusters)
    m = m.dropna(subset=["Channel"])
    m["NetRevenue"] = m["PRICE"] * m["MOVE"] / m["QTY"]
    m["GrossMargin"] = m["NetRevenue"] * m["PROFIT"] / 100
    m["IsPromo"] = m["SALE"].notna().astype(int)
    out = (m.groupby(["Date", "Channel", "IsPromo"], as_index=False)
             .agg(UnitsSold=("MOVE", "sum"), NetRevenue=("NetRevenue", "sum"), GrossMargin=("GrossMargin", "sum")))
    out["Category"] = category
    return out


def build_raw(out_path: Path = OUT_PATH) -> pd.DataFrame:
    clusters = store_clusters()
    parts = []
    for code, category in CATEGORIES.items():
        with zipfile.ZipFile(io.BytesIO(_get(MOVEMENT.format(code)))) as z:
            movement = pd.read_csv(z.open(f"{code}.csv"),
                                   usecols=["STORE", "WEEK", "MOVE", "QTY", "PRICE", "SALE", "PROFIT", "OK"])
        parts.append(summarise(movement, category, clusters))
        print(f"{code}: {len(parts[-1])} summary rows")
    df = pd.concat(parts).groupby(["Date", "Category", "Channel", "IsPromo"], as_index=False).sum(numeric_only=True)
    df["UnitsSold"] = df["UnitsSold"].astype(int)
    df[["NetRevenue", "GrossMargin"]] = df[["NetRevenue", "GrossMargin"]].round(2)
    df = df.sort_values(["Date", "Category", "Channel", "IsPromo"]).reset_index(drop=True)
    df.insert(0, "TransactionID", ("W" + df["Date"].str.replace("-", "") + "-" + df["Category"].str[:3].str.upper()
                                   + "-" + df["Channel"].str[-1] + "-" + df["IsPromo"].astype(str)))
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} weekly summary rows -> {out_path}")
    return df


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        build_raw()
    else:
        print("Run `python -m data.dominicks --refresh` to rebuild data/raw_fmcg_data.csv from the source.")
