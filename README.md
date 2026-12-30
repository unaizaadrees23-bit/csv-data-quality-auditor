# CSV Data Quality & Validation Auditor

A lightweight Python CLI tool that automatically inspects CSV datasets for common data quality issues— **missing values**, **duplicate rows**, and **out-of-range numeric entries**—and exports every flagged record to a separate CSV for investigation.

## Features
- **Duplicate Detection:** Counts and flags exact duplicate records.
- **Missing Value Audit:** Summarizes null/blank counts per column.
- **Rule-Based Range Validation:** Checks numeric columns against configurable `(min,max)` thresholds.
- **Automated Reporting:** Prints a clean console summary and exports flagged rows to `flagged_records.csv`.

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
