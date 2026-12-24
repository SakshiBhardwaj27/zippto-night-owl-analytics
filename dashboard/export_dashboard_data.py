"""Generate the public, aggregate dashboard snapshot from the verified local database."""

from pathlib import Path
import json
import math

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "zippto.duckdb"
SQL_DIR = ROOT / "sql"
OUTPUT = Path(__file__).with_name("analytics.json")

DAILY_SQL = """
WITH daily_orders AS (
    SELECT
        order_date,
        city,
        order_period,
        COUNT(*) AS orders,
        SUM(gmv) AS gmv,
        SUM(refund_amount) AS refunds,
        COUNT(*) FILTER (WHERE on_time) AS on_time_orders,
        SUM((gmv - discount) * p.gross_margin_on_goods + delivery_fee)
            AS net_revenue,
        SUM(rider_cost_per_order) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM orders_clean
    CROSS JOIN cost_parameters AS p
    WHERE since_launch
    GROUP BY order_date, city, order_period
),
daily_fixed AS (
    SELECT
        night_date AS order_date,
        city,
        COUNT(*) AS store_nights,
        COUNT(*) FILTER (WHERE night_orders = 0) AS zero_order_store_nights,
        SUM(night_store_cost) AS fixed_cost
    FROM store_nights
    GROUP BY night_date, city
)
SELECT
    CAST(COALESCE(o.order_date, f.order_date) AS VARCHAR) AS order_date,
    COALESCE(o.city, f.city) AS city,
    COALESCE(o.order_period, 'night') AS order_period,
    COALESCE(o.orders, 0) AS orders,
    COALESCE(o.gmv, 0) AS gmv,
    COALESCE(o.refunds, 0) AS refunds,
    COALESCE(o.on_time_orders, 0) AS on_time_orders,
    COALESCE(o.net_revenue, 0) AS net_revenue,
    COALESCE(o.rider_cost, 0) AS rider_cost,
    COALESCE(o.packaging_cost, 0) AS packaging_cost,
    COALESCE(f.fixed_cost, 0) AS fixed_cost,
    COALESCE(f.store_nights, 0) AS store_nights,
    COALESCE(f.zero_order_store_nights, 0) AS zero_order_store_nights
FROM daily_orders AS o
FULL OUTER JOIN daily_fixed AS f
    ON o.order_date = f.order_date
    AND o.city = f.city
    AND o.order_period = 'night'
ORDER BY order_date, city, order_period;
"""


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=10))


def main():
    if not DB.is_file():
        raise FileNotFoundError(f"Run Phase 1 first: {DB}")
    with duckdb.connect(str(DB), read_only=True) as con:
        daily = con.sql(DAILY_SQL).df()
        answers = {}
        for number in range(1, 13):
            name = f"q{number:02d}"
            query = (SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")
            answers[name] = records(con.sql(query).df())

    night = daily[daily["order_period"] == "night"]
    day = daily[daily["order_period"] == "day"]
    assert not daily.duplicated(["order_date", "city", "order_period"]).any()
    assert daily["orders"].sum() == answers["q03"][0]["total_orders"]
    assert night["orders"].sum() == answers["q03"][0]["night_orders"]
    assert day["fixed_cost"].sum() == 0
    margin = daily["net_revenue"] - daily["rider_cost"] - daily["packaging_cost"] - daily["fixed_cost"]
    for answer in answers["q06"]:
        selected = daily["order_period"].eq(answer["order_period"])
        assert math.isclose(margin[selected].sum(), answer["total_contribution_margin_inr"], abs_tol=0.01)
        assert math.isclose(daily.loc[selected, "fixed_cost"].sum(), answer["night_store_cost_inr"], abs_tol=0.01)
    for answer in answers["q02"]:
        selected = daily["city"].eq(answer["city"])
        net_gmv = (daily["gmv"] - daily["refunds"])[selected].sum()
        assert math.isclose(net_gmv, answer["net_gmv_inr"], abs_tol=0.01)
    assert night["store_nights"].sum() == 896
    assert set(daily["order_period"]) == {"day", "night"}
    payload = {
        "launch": "2026-09-28",
        "study_end": "2026-11-22",
        "daily": records(daily),
        "answers": answers,
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    print(f"Exported {len(daily):,} aggregate rows and 12 verified SQL outputs.")
    print(f"Saved {OUTPUT.name}; all reconciliation checks passed.")


if __name__ == "__main__":
    main()
