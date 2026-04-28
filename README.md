# HealthClaims ETL Pipeline

HealthClaims ETL Pipeline is an end-to-end data processing project that ingests raw healthcare insurance claim CSV files, validates and transforms them, and loads curated outputs into SQLite for reporting and dashboarding. It matters for healthcare data processing because claims data quality directly impacts reimbursement accuracy, operational efficiency, and compliance; this pipeline provides a repeatable way to catch data issues early, monitor processing SLAs, and make claims performance visible to both technical and business stakeholders.

## Tech Stack

- Python
- pandas
- SQLite
- Streamlit
- Bash

## Architecture

```text
Raw CSV
   |
   v
Extractor
   |
   v
Transformer
   |
   v
Loader
   |
   v
SQLite DB
  / \
 v   v
Reports   Dashboard
```

## Setup Instructions

1. Clone the repository and move into the project folder.
   ```bash
   git clone <your-repo-url>
   cd healthclaims-etl
   ```
2. (Optional but recommended) create and activate a virtual environment.
   ```bash
   python -m venv .venv
   # Linux/macOS
   source .venv/bin/activate
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   ```
3. Install Python dependencies.
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run the ETL pipeline on the sample data.
   ```bash
   python -m etl.pipeline --file data/raw/claims_sample.csv
   ```
5. Launch the Streamlit dashboard.
   ```bash
   python -m streamlit run dashboard/app.py
   ```

## Key Features

- Automated validation for required fields, numeric integrity, and date parsing
- SLA monitoring with breach flagging when claim processing exceeds threshold
- Rejection tracking with row-level rejection reasons for failed records
- Scheduled execution support via Bash scripts, cron guidance, and folder watch automation
- Interactive dashboard for KPIs, status trends, SLA views, and run history

## Sample Output

![Alt Text](https://github.com/Nirmalkhadka/healthclaims-etl-pipeline/blob/6c50fbdb471331ceb0af117f2b172a0ea836d5ae/Screenshot%20(453).png)`
