import pandas as pd
import pytest

from src.run_sql import QUERIES, build_database, split_queries


@pytest.fixture(scope="module")
def results():
    conn = build_database()
    frames = [pd.read_sql_query(q, conn) for _, q in split_queries(QUERIES.read_text())]
    conn.close()
    return frames


def test_all_four_queries_run(results):
    assert [len(frame) for frame in results] == [4, 12, 3, 3]


def test_documented_figures(results):
    """These figures are quoted in the READMEs."""
    channels, months, promo, categories = results
    assert channels["total_orders"].sum() == 1_232
    assert channels["total_units_sold"].sum() == 58_115_627
    assert channels["net_revenue_usd"].sum() == pytest.approx(111570739.25)
    assert channels["gross_margin_usd"].sum() == pytest.approx(29060238.23)
    assert months.iloc[-1]["mom_growth_pct"] == pytest.approx(-13.93)
    assert promo.iloc[0]["Category"] == "Beverages"
    assert promo.iloc[0]["promo_lift_pct"] == pytest.approx(-21.58)
    assert categories.iloc[0]["Category"] == "Beverages"
    assert categories.iloc[0]["pct_of_total_revenue"] == pytest.approx(52.41)
