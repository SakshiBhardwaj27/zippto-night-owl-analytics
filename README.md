# Zippto Night Owl — Business Analytics

An analytical project evaluating whether Zippto's post-midnight delivery service generates sustainable contribution margins while encouraging customer engagement.

## Project scope

The supplied data spans 16 weeks (3 August–22 November 2026) across Bengaluru, Mumbai, Gurugram and Hyderabad. Night delivery launched on 28 September 2026. The analysis uses IST and defines night as 00:00 inclusive to 04:00 exclusive.

The project will evaluate order volume, city-level net GMV, order value, on-time delivery, contribution margin, customer repeat behavior, refunds and the randomized free-delivery experiment.

## Current milestone: Data preparation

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

## Repository structure

```text
notebooks/
  01_data_cleaning.ipynb
data/
  README.md
  raw/          # local source files, not tracked
  processed/    # generated database and audit CSV, not tracked
requirements.txt
.gitignore
README.md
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

Business-question SQL queries and financial/experiment analysis are pending. Dashboard development and the CFO report follow the completed analysis.

## Development note

AI assistance was used for code and documentation drafting and review, as permitted by the competition brief. The pipeline is reproducible, with explicit data quality checks and documented assumptions.
