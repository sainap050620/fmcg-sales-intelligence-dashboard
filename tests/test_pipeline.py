import shutil
from pathlib import Path

import pandas as pd
import pytest

from src.etl_pipeline import check_data_quality, run_pipeline

PROCESSED = Path(__file__).resolve().parent.parent / "data" / "processed"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw_fmcg_data.csv"
TABLES = ["dim_channel", "dim_product", "dim_date", "fact_sales"]


def test_pipeline_reproduces_committed_star_schema(tmp_path, monkeypatch):
    """Transforming the committed Dominick's weekly summary must give the committed tables."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    shutil.copy(RAW, tmp_path / "data" / "raw_fmcg_data.csv")
    run_pipeline()
    for table in TABLES:
        built = pd.read_csv(tmp_path / "data" / "processed" / f"{table}.csv")
        committed = pd.read_csv(PROCESSED / f"{table}.csv")
        pd.testing.assert_frame_equal(built, committed)


def test_raw_data_is_the_1995_dominicks_summary():
    raw = pd.read_csv(RAW)
    assert raw["Date"].str.startswith("1995-").all()
    assert set(raw["Category"]) == {"Beverages", "Snacks", "Dairy"}
    assert set(raw["IsPromo"]) == {0, 1}
    assert raw["TransactionID"].is_unique
    assert not raw.isna().any().any()
    assert (raw["GrossMargin"] <= raw["NetRevenue"]).all()


@pytest.mark.parametrize(
    "units, revenue, message",
    [(0, 1.0, "units sold"), (1, -0.01, "Negative revenue")],
)
def test_bad_rows_are_rejected(units, revenue, message):
    df = pd.DataFrame({"UnitsSold": [units], "NetRevenue": [revenue]})
    with pytest.raises(ValueError, match=message):
        check_data_quality(df)


def test_valid_rows_pass():
    check_data_quality(pd.DataFrame({"UnitsSold": [1], "NetRevenue": [0.0]}))
