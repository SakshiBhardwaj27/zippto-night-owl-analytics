# 🌙 Zippto Night Owl | Delivery Profitability Analytics

**AccioJob India AI Open · Data Analyst (Gen AI) · Round 2**

Do midnight grocery deliveries generate enough contribution to justify the cost of keeping stores open? This project evaluates the first eight weeks of Zippto's night-delivery launch, using 16 weeks of transaction data, operational costs and a randomized free-delivery experiment.

[**Open live dashboard**][dashboard] · [**Read the final report & CFO memo**](reports/Zippto_Night_Owl_Final_Report.pdf) · [**View all 12 SQL answers**](reports/business_question_answers.md)

**Python · Pandas · DuckDB · SQL · Plotly · Streamlit**

---

## Explore the project

[Key findings](#key-findings) · [Business questions](#business-questions) · [Data preparation](#data-preparation) · [Analytical model](#analytical-model) · [SQL analysis](#sql-analysis) · [Interactive dashboard](#interactive-dashboard) · [CFO recommendation](#cfo-recommendation) · [Run locally](#run-locally) · [Repository structure](#repository-structure)

## Key findings

> **Night delivery generates positive contribution before fixed store costs, but remains loss-making after those costs.** Customer demand is promising; the evidence supports a targeted operating pilot rather than immediate expansion.

| Cleaned delivered orders | Post-launch night share | Night CM / order | Night repeat rate |
| :---: | :---: | :---: | :---: |
| **316,981** | **16.89%** | **−₹21.52** | **85.72%** |

### Night vs. day — since launch

| Metric | 🌙 Night | ☀️ Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average gross order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Refunded GMV rate | 2.72% | 1.81% |
| Contribution per order | −₹21.52 | ₹97.17 |
| Total contribution | −₹6,31,513.43 | ₹1,40,30,313.76 |

### Night profitability by city

| City | Night orders | Contribution / night order | Total night contribution |
|---|---:|---:|---:|
| Bengaluru | 10,070 | −₹1.77 | −₹17,815.72 |
| Mumbai | 8,973 | −₹9.41 | −₹84,421.58 |
| Gurugram | 5,239 | −₹50.65 | −₹2,65,379.95 |
| Hyderabad | 5,061 | −₹52.14 | −₹2,63,896.17 |

Bengaluru is closest to break-even. Hyderabad has the lowest contribution per night order, while Gurugram records the largest total night contribution loss.

<details>
<summary><b>Explore the revenue-to-margin bridge and break-even calculation</b></summary>

<br>

| Night economics | INR |
|---|---:|
| Revenue under the supplied cost formula | 33,36,581.57 |
| Rider costs | −17,01,894.00 |
| Packaging costs | −2,05,401.00 |
| Contribution before fixed store costs | 14,29,286.57 |
| Night store costs | −20,60,800.00 |
| **Total contribution** | **−6,31,513.43** |

Night orders contribute approximately ₹48.71 each before fixed store costs. At unchanged average variable contribution and total fixed cost, estimated break-even volume is **42,308 night orders**, approximately **44.2% above** the observed 29,343 orders. This is a sensitivity calculation, not a demand forecast.

</details>

### Free-delivery experiment

| Group | Assigned users | Night orders | Orders / assigned user |
|---|---:|---:|---:|
| Free delivery | 21,098 | 15,754 | 0.746706 |
| Control | 20,902 | 13,589 | 0.650129 |

**Observed lift: +14.85%.** All 42,000 assigned users are included, including those with zero night orders. Lift measures order frequency, not statistical significance or incremental profitability.

## Business questions

The analysis uses cleaned delivered orders unless a question explicitly asks for raw-source counts. Since launch means from **28 September 2026, 00:00 IST**. Night orders are placed from **00:00 inclusive to 04:00 exclusive (IST)**.

<details>
<summary><b>Expand all 12 verified answers and their SQL queries</b></summary>

<br>

| # | Business question | Answer | SQL |
|---:|---|---|---|
| 1 | Cleaned delivered orders, all 16 weeks | 316,981 | [Q01](sql/q01.sql) |
| 2 | Post-launch net GMV by city, ranked | Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52 | [Q02](sql/q02.sql) |
| 3 | Share of post-launch night orders | 16.89% (29,343 / 173,726) | [Q03](sql/q03.sql) |
| 4 | Gross AOV by period | Night ₹475.08; day ₹575.30 | [Q04](sql/q04.sql) |
| 5 | On-time delivery by period | Night 80.31%; day 66.58% | [Q05](sql/q05.sql) |
| 6 | Contribution margin per order | Night −₹21.52; day ₹97.17 | [Q06](sql/q06.sql) |
| 7 | Lowest night contribution per order | Hyderabad: −₹52.14 | [Q07](sql/q07.sql) |
| 8 | Night customer repeat rate | 85.72% (7,687 / 8,968) | [Q08](sql/q08.sql) |
| 9 | Refunded GMV rate | Night 2.72%; day 1.81% | [Q09](sql/q09.sql) |
| 10 | Redundant order transaction rows removed | 3,702 | [Q10](sql/q10.sql) |
| 11 | Raw UTC-stamped rows | 102,224 | [Q11](sql/q11.sql) |
| 12 | Night orders per assigned user and lift | Free delivery 0.746706; control 0.650129; +14.85% lift | [Q12](sql/q12.sql) |

See the [complete answer table, SQL text and result tables](reports/business_question_answers.md) and the [final report](reports/Zippto_Night_Owl_Final_Report.pdf).

</details>

## Data preparation

The supplied dataset covers **3 August–22 November 2026** across Bengaluru, Mumbai, Gurugram and Hyderabad. The launch window is 28 September–22 November, spanning 56 nights.

### End-to-end workflow

```mermaid
flowchart TD
    A["Raw CSV files + cost sheet"] --> B["Python / Pandas<br/>Profile, standardize, validate"]
    B --> C["DuckDB<br/>Clean orders + refunds + cost calendar"]
    C --> D["12 canonical SQL queries"]
    D --> E["Analysis notebook<br/>Independent Pandas checks"]
    C --> F["Verified aggregate export"]
    D --> F
    F --> G["Streamlit + Plotly<br/>Interactive dashboard"]
    E --> H["Final report + CFO memo"]
    G --> H
    classDef input fill:#edf2ff,stroke:#5472b8,color:#182540
    classDef output fill:#e2f3ec,stroke:#33826b,color:#173d34
    class A input
    class G,H output
```

### Data quality reconciliation

| Stage | Records |
|---|---:|
| Raw transaction events | 340,249 |
| Redundant transaction-ID rows removed | −3,702 |
| Distinct transaction events | 336,547 |
| Distinct test events excluded | −900 |
| Eligible transaction events | 335,647 |
| Cancelled events excluded from delivered metrics | −8,661 |
| Refund events retained separately | −10,005 |
| **Cleaned delivered purchase orders** | **316,981** |

**Additional validations:** 102,224 raw UTC-stamped rows, 1,133 exact duplicate rows (a subset of redundant IDs), zero unmatched eligible refund events, and 896 store-night calendar records.

<details>
<summary><b>Expand cleaning decisions and data quality checks</b></summary>

<br>

- **City names:** normalized aliases, case and whitespace into four canonical cities, then checked against store metadata.
- **Timestamps:** converted legacy UTC timestamps to Asia/Kolkata; treated app timestamps as IST. Preserved the raw timestamp and derived consistent local dates and hours.
- **Duplicates:** compared normalized business attributes before deduplicating full transaction IDs. Where equivalent app and legacy records coexisted, retained the app record. Refund IDs with an `-R` suffix remain distinct.
- **Test events and statuses:** excluded distinct test transactions; retained delivered orders for KPIs and refunds for financial reconciliation. Cancelled orders are not counted as deliveries.
- **Missing values:** missing promotion codes are legitimate; undelivered-event duration fields are not imputed. Delivered-order durations and monetary fields are validated.
- **Refunds:** matched eligible refunds to their original delivered orders, aggregated refund amounts at purchase-order grain, and attributed those amounts to the original order's city/date/period.
- **Reference integrity:** checked unique and non-null dimension keys, matched orders to references, checked rider and store cities, and retained all experiment assignments.
- **Feature engineering:** derived IST day/hour, night/day, launch flag, on-time indicator, refund amount, net GMV, hourly rider cost and packaging cost.
- **Store costs:** crossed all 16 night-enabled stores with all 56 post-launch dates to retain fixed costs even if a store-night has no orders.
- **Validation:** reconciled row counts, refund matches, order uniqueness, timestamp audits and store costs in Pandas and a fresh read-only DuckDB connection.

[Open the data cleaning notebook](notebooks/01_data_cleaning.ipynb) · [Dataset setup](data/README.md)

</details>

## Analytical model

DuckDB provides a persistent, local SQL engine without installing or maintaining a separate database server. Separating the delivered-order, refund and store-night grains prevents double-counting.

<details>
<summary><b>Expand table grains and metric definitions</b></summary>

<br>

| Table | Grain / purpose |
|---|---|
| `orders_raw` | Original raw transaction event (audit population) |
| `orders_clean` | One eligible delivered purchase per order ID |
| `refunds` | One eligible refund event |
| `customers`, `stores`, `riders` | One row per respective identifier |
| `experiment_assignment` | One row per assigned customer |
| `rider_costs` | One row per local order hour |
| `cost_parameters` | Supplied cost definitions |
| `store_nights` | One row per enabled store and operating date |
| `data_quality` | One row per recorded audit measure |

**Financial and operational definitions**

| Metric | Calculation |
|---|---|
| Net GMV | Sum of gross GMV minus linked refunds |
| Average order value | Gross GMV / delivered orders |
| Net revenue | 22% × (GMV − discount) + delivery fee |
| Variable contribution | Net revenue − rider costs − packaging costs |
| Total contribution | Variable contribution − fixed night store costs |
| CM / order | Total contribution / delivered orders |
| On-time rate | Delivered within promised minutes / delivered orders |
| Night repeat rate | Customers with 2+ night orders / customers with 1+ night orders |
| Refunded GMV rate | Refunded GMV / gross GMV |
| Experiment lift | (Treatment orders/user − control orders/user) / control orders/user |

Percentages multiply the respective ratios by 100. Refunds are reflected in net GMV and refund rate; they are not an additional deduction in the supplied net-revenue formula. Rider cost depends on local order hour; packaging is ₹7 per order.

**Fixed night cost:** 16 stores × 56 nights × ₹2,300 per store-night = **₹20,60,800**. The full calendar is aggregated independently of orders and only applied to night operations.

</details>

## SQL analysis

Each question has a standalone query in `sql/`. The [analysis notebook](notebooks/02_business_analysis.ipynb) opens the Phase 1 database in read-only mode, executes all twelve queries, and independently validates the outputs with Pandas.

Techniques used include CTEs, conditional aggregation, window functions, joins, safe division using `NULLIF`, and customer-level grouping. In particular:

- Q06 and Q07 aggregate fixed costs separately from order-level variable costs to avoid multiplying store costs.
- Q08 groups by customer before calculating repeat rate.
- Q12 uses the assignment table as the base and a left join, including assigned users with no night orders in the denominator.

[Browse SQL files](sql/) · [Complete answer table](reports/business_question_answers.md)

## Interactive dashboard

[**Launch the Streamlit app**][dashboard]

The dashboard turns the verified analysis into an interactive decision-support tool with Plotly visualizations.

| Section / capability | What it shows |
|---|---|
| Overview | KPI cards, day/night comparison, daily order trend, city net GMV and city performance |
| Unit economics | Contribution per order, revenue-to-margin waterfall, night city performance and break-even sensitivity |
| Customers & service | On-time rate, refund rate, AOV, repeat-night customers and randomized experiment results |
| Verified answers | Full-scope results and SQL for all 12 mandatory questions |
| Profitability scenario simulator | What-if exploration of changes to night-delivery economics, compared with the observed baseline |

**How to explore:** select a city or multiple cities, change the date range, and switch between all orders, night and day. Inspect the unit economics and test a profitability scenario.

<details>
<summary><b>How the public dashboard stays consistent with the SQL analysis</b></summary>

<br>

The [export script](dashboard/export_dashboard_data.py) creates [analytics.json](dashboard/analytics.json), a compact snapshot with city/date/period aggregates and canonical query results. A full outer join with the fixed-cost calendar preserves store costs even for zero-order store-nights.

Before writing the snapshot, the script reconciles selected aggregate metrics with the SQL outputs, including post-launch volume, net GMV by city, fixed costs and contribution margin. The dashboard calculates weighted ratios from summed numerators and denominators rather than averaging city-level percentages.

Operational charts respond to selected filters. The day/night overview comparison uses both periods for the selected cities and dates. Experiment results, repeat rate and the 12 canonical answers retain their defined full-study scope.

The deployed app reads the aggregate snapshot; it does not require the raw CSVs or local DuckDB database. Simulator results are hypothetical sensitivities, not forecasts or replacements for the verified historical answers.

</details>

## CFO recommendation

**Continue a controlled, city-targeted operating pilot; do not scale night delivery universally yet.**

1. Prioritize Bengaluru and Mumbai for improvement, as they are closer to break-even.
2. Review store utilization and cost efficiency in Hyderabad and Gurugram.
3. Test delivery-fee and operating-cost changes with a controlled experiment, measuring incremental contribution rather than only order frequency.
4. Monitor contribution per assigned user, night volume, repeat behavior, service quality and refunds before deciding whether to expand.

The one-page CFO memo is the first page of the [final analytical report](reports/Zippto_Night_Owl_Final_Report.pdf). The rest documents the supporting evidence, all twelve answers, methodology and exact SQL.

<details>
<summary><b>Assumptions and limitations</b></summary>

<br>

- The measured contribution margin is based on the supplied costs, not full accounting profit.
- The analysis describes delivered orders and an eight-week post-launch period; it does not establish long-term habit formation.
- The randomized free-delivery experiment shows observed lift in night orders per assigned user. A lift estimate alone does not establish statistical significance or incremental profit.
- Break-even and simulator outputs depend on selected assumptions and do not model every demand response or operational constraint.
- The fixed-cost calendar follows the provided store cost and launch window, independently of transaction volume.

</details>

## Run locally

### Option A — Open only the dashboard

The committed aggregate snapshot is sufficient to run the app.

```powershell
git clone https://github.com/SakshiBhardwaj27/zippto-night-owl-analytics.git
cd zippto-night-owl-analytics

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python -m streamlit run dashboard/app.py
```

Then open the local URL printed by Streamlit. On macOS/Linux, use `source .venv/bin/activate` to activate the environment. The project was run locally with Python 3.10; install the project's pinned requirements.

### Option B — Reproduce the complete analysis

<details>
<summary><b>Expand end-to-end reproduction steps</b></summary>

<br>

1. Create and activate the virtual environment, install the requirements as above.
2. Obtain the original competition dataset from the assignment portal. Extract the CSV, JSON and documentation files directly into `data/raw/`; see [data/README.md](data/README.md).
3. Open [01_data_cleaning.ipynb](notebooks/01_data_cleaning.ipynb) in VS Code or Jupyter using the environment's Python kernel and run all cells. It generates:
   - `data/processed/zippto.duckdb`
   - `data/processed/data_quality_audit.csv`
4. Run [02_business_analysis.ipynb](notebooks/02_business_analysis.ipynb) to execute the canonical SQL and validation checks.
5. Regenerate the dashboard data from the project root:

   ```powershell
   python dashboard/export_dashboard_data.py
   ```

6. Launch the dashboard:

   ```powershell
   python -m streamlit run dashboard/app.py
   ```

7. Compare the full-study outputs with the [answer table](reports/business_question_answers.md) and [final report](reports/Zippto_Night_Owl_Final_Report.pdf).

Raw source files, the local database and generated audit CSV remain untracked. Only the aggregate dashboard snapshot is committed for the live app.

</details>

## Repository structure

```text
zippto-night-owl-analytics/
├── data/
│   ├── README.md
│   ├── raw/                          # local original dataset (untracked)
│   └── processed/                    # local DuckDB and audit (untracked)
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   └── 02_business_analysis.ipynb
├── sql/
│   └── q01.sql ... q12.sql
├── dashboard/
│   ├── app.py                        # Streamlit dashboard and simulator
│   ├── export_dashboard_data.py       # validated aggregate export
│   └── analytics.json                 # public aggregate snapshot
├── reports/
│   ├── business_question_answers.md
│   └── Zippto_Night_Owl_Final_Report.pdf
├── requirements.txt
├── .gitignore
└── README.md
```

## Development timeline

| Date | Milestone |
|---|---|
| 22 Dec 2026 | Data profiling, cleaning, refund reconciliation, DuckDB model and validation |
| 23 Dec 2026 | Twelve SQL queries, independent analytical checks and answer table |
| 24 Dec 2026 | Streamlit dashboard, deployment and profitability simulator |
| 25 Dec 2026 | Final analytical report, one-page CFO memo and consolidated documentation |

## Author

**Sakshi Kumari** · AI & Data Science graduate

Built for the AccioJob India AI Open, Data Analyst (Gen AI) — Build track. AI assistance was used for drafting and review, as permitted by the competition brief. The analytical decisions, definitions and validation checks are documented for reproducibility and walkthrough.

[Back to top](#-zippto-night-owl--delivery-profitability-analytics)

[dashboard]: https://zippto-night-owl-analytics-4iidif6guvb9kwqkkh8wm8.streamlit.app/
