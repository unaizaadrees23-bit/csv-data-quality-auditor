"""
CSV Data Quality & Validation Auditor
Audits a CSV dataset for missing values, duplicate rows, and out-of-range
numeric values based on configurable rules, then exports a flagged report.
"""

import argparse
import os
import pandas as pd


def load_dataset(file_path: str) -> pd.DataFrame:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return pd.read_csv(file_path)


def audit_dataset(df: pd.DataFrame, rules: dict) -> tuple[dict, pd.DataFrame]:
    """Run quality checks and return a summary dictionary and flagged rows."""
    flagged_indices = set()

    # 1. Duplicate check
    duplicate_mask = df.duplicated(keep=False)
    duplicate_count = int(df.duplicated().sum())
    flagged_indices.update(df.index[duplicate_mask].tolist())

    # 2. Missing value check
    missing_by_col = {col: int(count) for col, count in df.isna().sum().items() if count > 0}
    missing_mask = df.isna().any(axis=1)
    flagged_indices.update(df.index[missing_mask].tolist())

    # 3. Numeric range validation
    out_of_range = {}
    for col, (min_val, max_val) in rules.items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        invalid_mask = series.notna() & ((series < min_val) | (series > max_val))
        count = int(invalid_mask.sum())
        if count > 0:
            out_of_range[col] = {
                "count": count,
                "expected_range": f"[{min_val}, {max_val}]",
            }
            flagged_indices.update(df.index[invalid_mask].tolist())

    summary = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "duplicate_rows": duplicate_count,
        "missing_values": missing_by_col,
        "out_of_range": out_of_range,
        "flagged_rows_count": len(flagged_indices),
    }

    flagged_df = df.loc[sorted(flagged_indices)].copy()
    return summary, flagged_df


def print_report(summary: dict) -> None:
    print("=" * 45)
    print("       DATA QUALITY AUDIT REPORT")
    print("=" * 45)
    print(f"Total rows audited : {summary['total_rows']}")
    print(f"Total columns      : {summary['total_columns']}")
    print(f"Duplicate rows     : {summary['duplicate_rows']}")
    print(f"Total flagged rows : {summary['flagged_rows_count']}")

    print("\nMissing Values by Column:")
    if summary["missing_values"]:
        for col, count in summary["missing_values"].items():
            print(f"  - {col}: {count}")
    else:
        print("  - None")

    print("\nOut-of-Range Values:")
    if summary["out_of_range"]:
        for col, info in summary["out_of_range"].items():
            print(f"  - {col}: {info['count']} row(s) outside {info['expected_range']}")
    else:
        print("  - None")
    print("=" * 45)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit a CSV file for data quality issues.")
    parser.add_argument("input_csv", help="Path to the input CSV file")
    parser.add_argument(
        "--output",
        default="flagged_records.csv",
        help="Path to save flagged rows (default: flagged_records.csv)",
    )
    args = parser.parse_args()

    # Example validation rules (customize these for any dataset)
    validation_rules = {
        "pH": (6.5, 8.5),
        "temperature_c": (0.0, 45.0),
        "tds_ppm": (0.0, 1000.0),
    }

    df = load_dataset(args.input_csv)
    summary, flagged_df = audit_dataset(df, validation_rules)
    print_report(summary)

    if not flagged_df.empty:
        flagged_df.to_csv(args.output, index=False)
        print(f"\nSaved {len(flagged_df)} flagged row(s) to '{args.output}'.")
    else:
        print("\nNo issues found. Dataset passed all checks!")


if __name__ == "__main__":
    main()
