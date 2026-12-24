# Zippto Night Owl — Business Analytics

An analytical project evaluating whether Zippto's post-midnight delivery service generates sustainable contribution margins while encouraging customer engagement.
strimlit url - https://zippto-night-owl-analytics-4iidif6guvb9kwqkkh8wm8.streamlit.app/
## Project scope

The supplied data spans 16 weeks (3 August–22 November 2026) across Bengaluru, Mumbai, Gurugram and Hyderabad. Night delivery launched on 28 September 2026. The analysis uses IST and defines night as 00:00 inclusive to 04:00 exclusive.

The SQL analysis evaluates order volume, city-level net GMV, order value, on-time delivery, contribution margin, customer repeat behavior, refunds and the randomized free-delivery experiment.

## Phase 1: Data preparation

Phase 1 establishes a reproducible data-cleaning and validation pipeline in Python and DuckDB.

- Standardizes city aliases and mixed UTC/IST timestamps.
- Validates business attributes before removing duplicate transaction IDs.
- Excludes test transactions and separates delivered, refunded and cancelled events.
- Reconciles refunds to original delivered orders without changing the order-level grain.
- Validates reference-table keys, time boundaries and cost coverage.
- Generates a full store-night operating-cost calendar and persists analytical tables.

| Data quality measure | Result |
|---|---:|
| Raw transaction rows | 340,249 |
| Redundant transaction rows removed | 3,702 |
| Distinct test transactions removed | 900 |
| Cleaned delivered orders | 316,981 |
| Eligible refund events | 10,005 |
| Unmatched refunds | 0 |
| Raw UTC-stamped rows | 102,224 |
| Night-enabled store-date combinations | 896 |

## Phase 2: SQL business analysis

All 12 requested business questions are implemented as separate, reproducible DuckDB SQL files. The analysis notebook runs the canonical queries and reconciles order totals, fixed costs, margins, raw audit counts and experiment denominators.

| Key metric since launch | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average gross order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Contribution margin/order | −₹21.52 | +₹97.17 |
| Refunded GMV rate | 2.72% | 1.81% |

Night orders account for 16.89% of post-launch deliveries. The repeat-night customer rate is 85.72%. The free-delivery group recorded 0.746706 night orders per assigned user, versus 0.650129 in control, an observed lift of 14.85%.

Contribution margin uses the supplied formula and separately aggregates all fixed store-night costs; it is not full accounting profit. Repeat rate and observed experiment lift do not by themselves establish long-term retention or profitable incremental growth.

[Business question answer table and complete SQL](reports/business_question_answers.md)

## Phase 3: Interactive Dashboard

Developed a Streamlit dashboard with Plotly
visualizations to evaluate late-night delivery
operations and financial performance.

Features:
- Interactive city, date and order-period filters.
- Executive KPI overview and city comparisons.
- Contribution margin and cost breakdown.
- Break-even sensitivity analysis.
- Customer repeat behavior and experiment results.
- Verified outputs for all 12 SQL business questions.
- Interactive what-if profitability simulator for
- evaluating changes in order volume, rider costs,
- delivery fees and fixed store-night costs.

The dashboard uses aggregate data generated from
DuckDB, without publishing raw transaction records.


## Repository structure

```
Zippto_Night_Owl_Analytics/
├── data/
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   └── 02_business_analysis.ipynb
├── sql/
│   ├── q01.sql
│   ├── ...
│   └── q12.sql
├── reports/
├── dashboard/
│   ├── app.py
│   └── export_dashboard_data.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Reproduction

1. Use Python 3.12 (the tested runtime). Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   ```

   Activate the environment (Windows PowerShell: `.\.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`), then install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Extract the supplied Zippto dataset into `data/raw/`. Retain the original input files without modification.
3. Open `notebooks/01_data_cleaning.ipynb` using the environment's Python kernel. Execute cells in sequence.
4. The notebook builds `data/processed/zippto.duckdb` and `data/processed/data_quality_audit.csv`.
5. Confirm the final reconciliation and read-only SQL validation pass.
6. Execute `notebooks/02_business_analysis.ipynb`. It reads the SQL files from `sql/` and runs all 12 business queries against the Phase 1 database.
7. Verify the cross-query reconciliation and compare with the answer table.
8. python dashboard/export_dashboard_data.py
9. python -m streamlit run dashboard/app.py

## Analytical model

| Table | Grain |
|---|---|
| orders_raw | Raw transaction event |
| orders_clean | One eligible delivered purchase per order ID |
| refunds | One eligible refund event |
| customers, stores, riders | One row per respective identifier |
| experiment_assignment | One row per assigned customer |
| rider_costs | One row per hour |
| cost_parameters | Cost definition |
| store_nights | One row per enabled store and operating date |
| data_quality | One row per audit metric |

Separate order and store-night grains prevent fixed store costs from being duplicated when financial metrics are aggregated. Raw and generated data remain local; the notebook recreates them from the provided dataset.

## Next milestone

final CFO memo and submission report.

## Development note

AI assistance was used for code and documentation drafting and review, as permitted by the competition brief. The pipeline is reproducible, with explicit data quality checks and documented assumptions.
