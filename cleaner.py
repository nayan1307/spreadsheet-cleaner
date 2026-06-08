#!/usr/bin/env python3
"""
cleaner.py
==========
The cleaning engine. Each transformation is a small, independent function so
behavior is predictable and testable. `clean_dataframe` runs them in order
and returns the cleaned frame plus a report of what changed.
"""

import re
import pandas as pd

# Values that should all be treated as "missing".
NULL_TOKENS = {"", "na", "n/a", "none", "null", "nan", "-", "--", "?", "unknown"}


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """snake_case, trimmed, lowercase column names."""
    df = df.copy()
    new_cols = []
    for col in df.columns:
        c = str(col).strip().lower()
        c = c.replace("-", " ")            # hyphens act as word separators
        c = re.sub(r"[^\w\s]", "", c)      # drop remaining punctuation
        c = re.sub(r"\s+", "_", c)         # spaces -> underscores
        c = re.sub(r"_+", "_", c).strip("_")  # collapse/trim stray underscores
        new_cols.append(c)
    df.columns = new_cols
    return df


def drop_empty_rows_and_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows/columns that are entirely empty."""
    return df.dropna(axis=0, how="all").dropna(axis=1, how="all")


def normalize_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Convert assorted 'missing' markers to a true NaN."""
    df = df.copy()
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(
            lambda v: pd.NA
            if isinstance(v, str) and v.strip().lower() in NULL_TOKENS
            else v
        )
    return df


def trim_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace and collapse internal runs."""
    df = df.copy()
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(
            lambda v: re.sub(r"\s+", " ", v).strip() if isinstance(v, str) else v
        )
    return df


def standardize_text_case(df: pd.DataFrame, title_case_cols=None) -> pd.DataFrame:
    """Title-case the named columns (e.g. names, cities)."""
    df = df.copy()
    for col in (title_case_cols or []):
        if col in df.columns:
            df[col] = df[col].apply(
                lambda v: v.title() if isinstance(v, str) else v
            )
    return df


def standardize_emails(df: pd.DataFrame, email_cols=None) -> pd.DataFrame:
    """Lowercase and trim email columns."""
    df = df.copy()
    for col in (email_cols or []):
        if col in df.columns:
            df[col] = df[col].apply(
                lambda v: v.strip().lower() if isinstance(v, str) else v
            )
    return df


def standardize_phone(value: str) -> str:
    """
    Normalize a US phone number to (XXX) XXX-XXXX.
    Leaves anything that isn't 10 digits (after optional country code) untouched.
    """
    if not isinstance(value, str):
        return value
    digits = re.sub(r"\D", "", value)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return value  # not a standard US number; leave as-is


def standardize_phone_cols(df: pd.DataFrame, phone_cols=None) -> pd.DataFrame:
    df = df.copy()
    for col in (phone_cols or []):
        if col in df.columns:
            df[col] = df[col].apply(standardize_phone)
    return df


def standardize_dates(df: pd.DataFrame, date_cols=None) -> pd.DataFrame:
    """Parse messy date strings into ISO format (YYYY-MM-DD)."""
    df = df.copy()
    for col in (date_cols or []):
        if col in df.columns:
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            df[col] = parsed.dt.strftime("%Y-%m-%d")
    return df


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Drop fully-duplicate rows; report how many were removed."""
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    return df, before - len(df)


def clean_dataframe(
    df: pd.DataFrame,
    title_case_cols=None,
    email_cols=None,
    phone_cols=None,
    date_cols=None,
) -> tuple[pd.DataFrame, dict]:
    """
    Run the full cleaning pipeline. Returns (clean_df, report).
    Column-specific steps only run if you name the columns; the generic steps
    (whitespace, casing of headers, missing values, dedupe) always run.
    """
    report = {}
    rows_in = len(df)

    df = standardize_column_names(df)
    df = normalize_missing(df)
    df = drop_empty_rows_and_cols(df)
    df = trim_whitespace(df)
    df = standardize_text_case(df, title_case_cols)
    df = standardize_emails(df, email_cols)
    df = standardize_phone_cols(df, phone_cols)
    df = standardize_dates(df, date_cols)
    df, dupes_removed = remove_duplicates(df)

    report["rows_in"] = rows_in
    report["rows_out"] = len(df)
    report["duplicates_removed"] = dupes_removed
    report["missing_cells"] = int(df.isna().sum().sum())
    report["columns"] = list(df.columns)
    return df, report
