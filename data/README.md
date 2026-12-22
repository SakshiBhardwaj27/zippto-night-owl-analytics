# Dataset

Extract the original competition ZIP directly into a local `data/raw/` directory.

Expected input files:

- orders.csv
- customers.csv
- stores.csv
- riders.csv
- experiment_assignment.csv
- cost_rider_by_hour.csv
- cost_sheet.json
- README.md
- questions.md

The cleaning notebook creates the `data/processed/` directory, persistent DuckDB file and audit CSV. Raw and processed directories are excluded from Git so source data and generated database files are not redistributed.
