"""Zippto Night Owl: interactive, aggregate-only business dashboard."""

import json
import math
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Zippto | Night Owl", page_icon="🌙", layout="wide")

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "analytics.json"
SQL_DIR = HERE.parent / "sql"
COLORS = {"Night": "#3659B6", "Day": "#12A594"}
NEGATIVE = "#D55A5B"
POSITIVE = "#12A594"
FIELDS = ["orders", "gmv", "refunds", "on_time_orders", "net_revenue",
          "rider_cost", "packaging_cost", "fixed_cost", "store_nights", "zero_order_store_nights"]

st.markdown("""
<style>
.block-container {padding-top: 1.7rem; padding-bottom: 2rem; max-width: 1450px;}
[data-testid="stMetric"] {
    background: rgba(83, 124, 180, .065);
    border: 1px solid rgba(83, 124, 180, .18);
    border-radius: 12px;
    padding: 15px 17px;
}
[data-testid="stMetricValue"] {font-weight: 650; font-size: 1.65rem;}
h1 {letter-spacing: -1.1px;}
h2,h3 {letter-spacing: -.35px;}
[data-testid="stSidebar"] {border-right: 1px solid rgba(120,130,150,.12);}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_snapshot(path):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    daily = pd.DataFrame(payload["daily"])
    daily["order_date"] = pd.to_datetime(daily["order_date"])
    return payload, daily


def ratio(numerator, denominator):
    if denominator == 0:
        return None
    return float(numerator) / float(denominator)


def inr(value, decimals=2):
    if value is None or pd.isna(value):
        return "—"
    return f"{'−' if value < 0 else ''}₹{abs(value):,.{decimals}f}"


def pct(value):
    return "—" if value is None or pd.isna(value) else f"{value:.2f}%"


def summary(frame):
    totals = frame[FIELDS].sum()
    orders = totals["orders"]
    cm = totals["net_revenue"] - totals["rider_cost"] - totals["packaging_cost"] - totals["fixed_cost"]
    return {
        **totals.to_dict(),
        "net_gmv": totals["gmv"] - totals["refunds"],
        "aov": ratio(totals["gmv"], orders),
        "on_time_pct": ratio(totals["on_time_orders"] * 100, orders),
        "refund_pct": ratio(totals["refunds"] * 100, totals["gmv"]),
        "margin": cm,
        "margin_per_order": ratio(cm, orders),
    }


def grouped(frame, by):
    rows = []
    for key, group in frame.groupby(by, sort=True):
        rows.append({by: key, **summary(group)})
    return pd.DataFrame(rows)


def chart(fig, title=None, height=320):
    fig.update_layout(
        height=height, margin=dict(l=12, r=15, t=22 if not title else 45, b=15),
        title=title, legend_title_text="", hoverlabel=dict(namelength=-1),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def metric_row(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)


def result(question):
    return pd.DataFrame(payload["answers"][question])


if not DATA_FILE.is_file():
    st.error("Dashboard snapshot is missing. Run python dashboard/export_dashboard_data.py and commit analytics.json.")
    st.stop()

payload, daily = load_snapshot(str(DATA_FILE))
start = pd.Timestamp(payload["launch"]).date()
end = pd.Timestamp(payload["study_end"]).date()
cities = sorted(daily["city"].unique())

with st.sidebar:
    st.header("Analysis filters")
    selected_cities = st.multiselect("City", cities, default=cities)
    dates = st.date_input("Order dates (IST)", (start, end), min_value=start, max_value=end)
    period = st.radio("Order period", ["All orders", "Night", "Day"])
    st.divider()
    st.caption("Night: 00:00–04:00 IST (04:00 excluded).")
    st.caption("Operational and financial charts respond to filters. The overview comparison uses both periods. Experiment results, repeat rate and verified answers retain their full study scope.")

st.title("Zippto | Night Owl")
st.markdown("**Late-night delivery economics** · 28 September – 22 November 2026")
st.caption("Contribution margin, operational quality and customer engagement | Currency: INR")

valid_dates = isinstance(dates, (tuple, list)) and len(dates) == 2
if not valid_dates:
    st.warning("Select both a start and an end date.")
    st.stop()
if not selected_cities:
    st.info("Select at least one city to display analysis.")
    st.stop()

city_dates = daily[
    daily["city"].isin(selected_cities)
    & daily["order_date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
]
selected = city_dates if period == "All orders" else city_dates[city_dates["order_period"] == period.lower()]
if selected.empty:
    st.info("No data matches the selected scope.")
    st.stop()

s = summary(selected)
night = selected[selected["order_period"] == "night"]
night_city_dates = city_dates[city_dates["order_period"] == "night"]
night_share = ratio(night_city_dates["orders"].sum() * 100, city_dates["orders"].sum())
scope = f"{len(selected_cities)} of {len(cities)} cities · {dates[0]:%d %b}–{dates[1]:%d %b} · {period}"
st.caption(scope)

overview, finance, simulator, customer, answers = st.tabs([
    "Overview",
    "Unit economics",
    "What-if simulator",
    "Customers & service",
    "Verified answers"
])

with overview:
    metric_row([
        ("Delivered orders", f"{int(s['orders']):,}"),
        ("Net GMV", inr(s["net_gmv"], 0)),
        ("Average order value", inr(s["aov"])),
        ("Margin / order", inr(s["margin_per_order"])),
    ])
    st.markdown("**Day vs night · selected cities and dates, both periods**")
    compared_night = summary(night_city_dates)
    compared_day = summary(city_dates[city_dates["order_period"] == "day"])
    metric_row([
        ("Night order share", pct(night_share)),
        ("Night CM / order", inr(compared_night["margin_per_order"])),
        ("Day CM / order", inr(compared_day["margin_per_order"])),
    ])
    left, right = st.columns([1.65, 1])
    with left:
        st.subheader("Daily delivered orders")
        trend = selected.groupby(["order_date", "order_period"], as_index=False)["orders"].sum()
        trend["Period"] = trend["order_period"].str.title()
        fig = px.line(trend, x="order_date", y="orders", color="Period", color_discrete_map=COLORS,
                      labels={"order_date": "Date", "orders": "Orders"})
        fig.update_traces(line_width=2.5)
        chart(fig, height=350)
    with right:
        st.subheader("Net GMV by city")
        city = grouped(selected, "city").sort_values("net_gmv")
        fig = px.bar(city, x="net_gmv", y="city", orientation="h", text_auto=".3s",
                     color_discrete_sequence=["#3659B6"], labels={"net_gmv": "Net GMV (₹)", "city": "City"})
        chart(fig, height=350)
    st.subheader("City performance")
    city_table = grouped(selected, "city")[["city", "orders", "net_gmv", "aov", "on_time_pct", "margin_per_order"]]
    city_table.columns = ["City", "Orders", "Net GMV (₹)", "AOV (₹)", "On-time (%)", "CM / order (₹)"]
    st.dataframe(city_table.round(2), hide_index=True, width="stretch")

with finance:
    st.subheader("Contribution margin under the selected scope")
    metric_row([
        ("Net revenue", inr(s["net_revenue"], 0)),
        ("Fixed night cost", inr(s["fixed_cost"], 0)),
        ("Total contribution", inr(s["margin"])),
        ("Contribution / order", inr(s["margin_per_order"])),
    ])
    st.caption("Net revenue = 22% × (GMV − discount) + delivery fee. Refunds are measured separately, following the supplied cost sheet.")
    left, right = st.columns(2)
    with left:
        st.markdown("**Contribution per order by period**")
        periods = grouped(selected, "order_period")
        periods["Period"] = periods["order_period"].str.title()
        periods["Status"] = periods["margin_per_order"].map(lambda x: "Loss" if x < 0 else "Positive")
        fig = px.bar(periods, x="Period", y="margin_per_order", color="Status",
                     color_discrete_map={"Loss": NEGATIVE, "Positive": POSITIVE},
                     text_auto=".2f", labels={"margin_per_order": "Contribution / order (₹)"})
        fig.add_hline(y=0, line_color="#94A3B8")
        chart(fig)
    with right:
        target = night if not night.empty else selected
        target_label = "Night" if not night.empty else period
        t = summary(target)
        st.markdown(f"**{target_label} revenue-to-margin bridge**")
        fig = go.Figure(go.Waterfall(
            x=["Revenue", "Rider", "Packaging", "Store cost", "CM"],
            measure=["absolute", "relative", "relative", "relative", "total"],
            y=[t["net_revenue"], -t["rider_cost"], -t["packaging_cost"], -t["fixed_cost"], 0],
            connector={"line": {"color": "#94A3B8"}},
            increasing={"marker": {"color": POSITIVE}},
            decreasing={"marker": {"color": NEGATIVE}},
            totals={"marker": {"color": "#3659B6"}},
        ))
        fig.update_yaxes(title="INR")
        chart(fig)

    if not night.empty:
        st.subheader("Night economics by city")
        city_night = grouped(night, "city").sort_values("margin_per_order", ascending=True)
        city_night["Status"] = city_night["margin_per_order"].map(lambda x: "Loss" if x < 0 else "Positive")
        fig = px.bar(city_night, x="city", y="margin_per_order", text_auto=".2f", color="Status",
                     color_discrete_map={"Loss": NEGATIVE, "Positive": POSITIVE},
                     labels={"city": "City", "margin_per_order": "Night CM / order (₹)"})
        fig.add_hline(y=0, line_color="#94A3B8")
        chart(fig, height=320)

        st.subheader("Break-even sensitivity")
        n = summary(night)
        variable_per_order = ratio(n["net_revenue"] - n["rider_cost"] - n["packaging_cost"], n["orders"])
        target_orders = math.ceil(n["fixed_cost"] / variable_per_order) if variable_per_order and variable_per_order > 0 else None
        current_per_store = ratio(n["orders"], n["store_nights"])
        target_per_store = ratio(target_orders, n["store_nights"]) if target_orders is not None else None
        metric_row([
            ("Contribution before fixed / order", inr(variable_per_order)),
            ("Actual orders / store-night", f"{current_per_store:.2f}" if current_per_store is not None else "—"),
            ("Break-even orders", f"{target_orders:,}" if target_orders is not None else "—"),
            ("Break-even / store-night", f"{target_per_store:.2f}" if target_per_store is not None else "—"),
        ])
        st.caption(f"Scenario assumes unchanged average variable contribution and total store cost (not a forecast). "
                   f"{int(n['store_nights']):,} store-nights, including {int(n['zero_order_store_nights']):,} with no orders.")
    else:
        st.info("Select Night or All orders to view night-city economics and break-even sensitivity.")
        
with simulator:
    st.subheader("Night delivery profitability simulator")

    st.caption(
        "Night-only analysis based on the selected cities "
        "and date range, independent of the order-period filter."
    )

    baseline = summary(night_city_dates)

    if baseline["orders"] == 0 or baseline["store_nights"] == 0:
        st.info("Insufficient night order data for simulation.")

    else:
        base_orders = int(baseline["orders"])
        store_nights = int(baseline["store_nights"])

        base_revenue = (
            baseline["net_revenue"] / base_orders
        )

        base_packaging = (
            baseline["packaging_cost"] / base_orders
        )

        base_rider = (
            baseline["rider_cost"] / base_orders
        )

        base_fixed = (
            baseline["fixed_cost"] / store_nights
        )

        base_margin = baseline["margin"]

        st.markdown("### Scenario assumptions")

        col1, col2 = st.columns(2)

        with col1:
            volume_change = st.slider(
                "Change in order volume (%)",
                min_value=-50,
                max_value=150,
                value=0,
                step=5
            )

            rider_cost = st.slider(
                "Rider cost per order (₹)",
                min_value=20.0,
                max_value=100.0,
                value=float(round(base_rider, 2)),
                step=1.0
            )

        with col2:
            additional_fee = st.slider(
                "Additional delivery fee per order (₹)",
                min_value=0,
                max_value=30,
                value=0,
                step=1
            )

            fixed_cost = st.slider(
                "Fixed cost per store-night (₹)",
                min_value=0,
                max_value=4000,
                value=int(round(base_fixed)),
                step=50
            )

        projected_orders = round(
            base_orders * (1 + volume_change / 100)
        )

        variable_margin = (
            base_revenue
            + additional_fee
            - rider_cost
            - base_packaging
        )

        projected_fixed_cost = (
            fixed_cost * store_nights
        )

        projected_margin = (
            variable_margin * projected_orders
            - projected_fixed_cost
        )

        projected_margin_per_order = ratio(
            projected_margin,
            projected_orders
        )

        margin_improvement = (
            projected_margin - base_margin
        )

        st.divider()
        st.markdown("### Scenario results")

        metric_row([
            (
                "Projected orders",
                f"{projected_orders:,}"
            ),
            (
                "Projected contribution",
                inr(projected_margin)
            ),
            (
                "Projected CM / order",
                inr(projected_margin_per_order)
            ),
            (
                "Change in contribution",
                inr(margin_improvement)
            )
        ])

        comparison = go.Figure(
            go.Bar(
                x=["Actual margin", "Projected margin"],
                y=[base_margin, projected_margin],
                marker_color=[
                    NEGATIVE if base_margin < 0 else POSITIVE,
                    NEGATIVE if projected_margin < 0 else POSITIVE
                ],
                text=[
                    inr(base_margin),
                    inr(projected_margin)
                ],
                textposition="auto"
            )
        )

        comparison.add_hline(
            y=0,
            line_color="#94A3B8"
        )

        comparison.update_yaxes(
            title="Total contribution margin (₹)"
        )

        chart(comparison, height=350)

        if variable_margin > 0:
            required_orders = math.ceil(
                projected_fixed_cost / variable_margin
            )

            st.metric(
                "Estimated break-even orders",
                f"{required_orders:,}"
            )
        else:
            st.warning(
                "Break-even is not achievable with "
                "non-positive variable contribution per order."
            )

        if projected_margin >= 0:
            st.success(
                "The selected scenario reaches non-negative "
                "contribution margin."
            )
        else:
            st.warning(
                f"The selected scenario generates a contribution "
                f"loss of {inr(abs(projected_margin))}."
            )

        st.caption(
            "Sensitivity analysis, not a forecast. Average "
            "merchandise revenue and packaging cost are held "
            "constant. Changes in delivery fees do not "
            "automatically model changes in customer demand. "
            "The number of store-nights remains unchanged."
        )
with customer:
    st.subheader("Service quality")
    metrics = grouped(selected, "order_period")
    metrics["Period"] = metrics["order_period"].str.title()
    metric_row([
        ("On-time deliveries", pct(s["on_time_pct"])),
        ("Refunded GMV rate", pct(s["refund_pct"])),
        ("Average gross order value", inr(s["aov"])),
    ])
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(metrics, x="Period", y="on_time_pct", color="Period", color_discrete_map=COLORS,
                     text_auto=".2f", labels={"on_time_pct": "On-time delivery (%)"})
        fig.update_yaxes(range=[0, 100])
        chart(fig, height=300)
    with c2:
        fig = px.bar(metrics, x="Period", y="refund_pct", color="Period", color_discrete_map=COLORS,
                     text_auto=".2f", labels={"refund_pct": "Refunded GMV (%)"})
        chart(fig, height=300)
    st.divider()
    st.subheader("Customer retention & randomized free-delivery experiment")
    st.caption("Fixed full post-launch cohort across all four cities; not affected by operational filters.")
    repeat = result("q08").iloc[0]
    exp = result("q12").iloc[0]
    metric_row([
        ("Night repeat rate", pct(repeat["night_repeat_rate_pct"])),
        ("Repeat night customers", f"{int(repeat['repeat_night_customers']):,}"),
        ("Observed experiment lift", f"+{exp['lift_pct']:.2f}%" if exp["lift_pct"] >= 0 else pct(exp["lift_pct"])),
    ])
    experiment = pd.DataFrame({
        "Group": ["Control", "Free delivery"],
        "Orders / assigned user": [exp["control_night_orders_per_user"], exp["free_delivery_night_orders_per_user"]],
        "Assigned users": [int(exp["control_users"]), int(exp["free_delivery_users"])],
        "Night orders": [int(exp["control_night_orders"]), int(exp["free_delivery_night_orders"])],
    })
    c1, c2 = st.columns([1.5, 1])
    with c1:
        chart(px.bar(experiment, x="Group", y="Orders / assigned user", color="Group",
                     color_discrete_map={"Control": "#94A3B8", "Free delivery": "#12A594"},
                     text_auto=".4f"), height=300)
    with c2:
        st.dataframe(experiment.round(6), hide_index=True, width="stretch")
        st.caption("All assigned users are included, including non-ordering users. Observed lift alone does not establish statistical significance or profitability.")

with answers:
    st.subheader("Canonical SQL answers")
    st.caption("Full study scope defined by each business question. These answers do not change with the sidebar filters.")
    metric_row([
        ("Cleaned delivered orders", f"{int(result('q01').iloc[0]['delivered_orders']):,}"),
        ("Duplicates removed", f"{int(result('q10').iloc[0]['duplicate_rows_removed']):,}"),
        ("Raw UTC rows", f"{int(result('q11').iloc[0]['raw_utc_rows']):,}"),
    ])
    questions = [
        "Cleaned delivered orders (all 16 weeks)", "Net GMV by city since launch",
        "Night share of post-launch orders", "Average gross order value",
        "On-time delivery rate", "Contribution margin per order", "City with lowest night margin / order",
        "Night repeat rate", "Refunded GMV rate", "Duplicate rows removed", "Raw UTC rows",
        "Free-delivery experiment lift",
    ]
    for i, question in enumerate(questions, 1):
        q = f"q{i:02d}"
        with st.expander(f"Q{i:02d} · {question}", expanded=False):
            st.dataframe(result(q), hide_index=True, width="stretch")
            path = SQL_DIR / f"{q}.sql"
            if path.is_file():
                st.code(path.read_text(encoding="utf-8"), language="sql")
            else:
                st.caption(f"Source query: sql/{q}.sql")

st.divider()
st.caption("Source: Zippto challenge dataset, validated Phase 1 DuckDB pipeline and Phase 2 SQL. "
           "Public snapshot contains aggregate measures only. Contribution margin is not full accounting profit.")
