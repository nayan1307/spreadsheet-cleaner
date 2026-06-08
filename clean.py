#!/usr/bin/env python3
"""
clean.py - Spreadsheet Cleaner
==============================
Take a messy CSV or Excel file and produce a clean, standardized version.

Usage:
    python clean.py messy.csv
    python clean.py data.xlsx --out cleaned.xlsx
    python clean.py contacts.csv \\
        --title-case name city --email email --phone phone --date signup_date

Cleaning applied automatically:
  - standardized column names (snake_case)
  - trimmed/collapsed whitespace
  - unified missing-value markers (NA, N/A, -, ?, etc. -> blank)
  - removed fully-empty rows and columns
  - removed duplicate rows

Optional, when you name the columns:
  - --title-case : proper-case names/cities
  - --email      : lowercase emails
  - --phone      : format US phones as (XXX) XXX-XXXX
  - --date       : parse mixed date formats to YYYY-MM-DD
"""

import argparse
import os
import sys
import pandas as pd

from cleaner import clean_dataframe


def read_any(path: str) -> pd.DataFrame:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=str)
    if ext in (".csv", ".tsv", ".txt"):
        sep = "\t" if ext == ".tsv" else ","
        return pd.read_csv(path, dtype=str, sep=sep, keep_default_na=False)
    raise ValueError(f"Unsupported file type: {ext}")


def write_any(df: pd.DataFrame, path: str) -> None:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xls"):
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False)


def main() -> None:
    p = argparse.ArgumentParser(description="Clean a messy CSV/Excel file.")
    p.add_argument("input", help="Path to the messy CSV or Excel file.")
    p.add_argument("--out", help="Output path (default: <input>_cleaned.<ext>).")
    p.add_argument("--title-case", nargs="*", default=[], help="Columns to proper-case.")
    p.add_argument("--email", nargs="*", default=[], help="Email columns to lowercase.")
    p.add_argument("--phone", nargs="*", default=[], help="Phone columns to format.")
    p.add_argument("--date", nargs="*", default=[], help="Date columns to standardize.")
    args = p.parse_args()

    if not os.path.exists(args.input):
        print(f"File not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    df = read_any(args.input)

    # Column names get standardized inside the pipeline, so normalize the
    # user's column arguments the same way for matching.
    def norm(names):
        return [n.strip().lower().replace(" ", "_") for n in names]

    clean_df, report = clean_dataframe(
        df,
        title_case_cols=norm(args.title_case),
        email_cols=norm(args.email),
        phone_cols=norm(args.phone),
        date_cols=norm(args.date),
    )

    if args.out:
        out_path = args.out
    else:
        base, ext = os.path.splitext(args.input)
        out_path = f"{base}_cleaned{ext}"

    write_any(clean_df, out_path)

    print("Cleaning complete.")
    print(f"  Rows in:            {report['rows_in']}")
    print(f"  Rows out:           {report['rows_out']}")
    print(f"  Duplicates removed: {report['duplicates_removed']}")
    print(f"  Remaining blanks:   {report['missing_cells']}")
    print(f"  Columns:            {', '.join(report['columns'])}")
    print(f"  Saved to:           {out_path}")


if __name__ == "__main__":
    main()
