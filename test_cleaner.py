#!/usr/bin/env python3
"""
test_cleaner.py - quick sanity tests for the cleaning functions.
Run with:  python test_cleaner.py
"""

import pandas as pd
from cleaner import (
    standardize_phone,
    standardize_column_names,
    normalize_missing,
    trim_whitespace,
    clean_dataframe,
)


def test_phone_formats():
    assert standardize_phone("5551234567") == "(555) 123-4567"
    assert standardize_phone("555-123-4567") == "(555) 123-4567"
    assert standardize_phone("(555) 123.4567") == "(555) 123-4567"
    assert standardize_phone("1-555-123-4567") == "(555) 123-4567"
    assert standardize_phone("+1 555 123 4567") == "(555) 123-4567"
    # Non-standard numbers are left untouched, not mangled.
    assert standardize_phone("12345") == "12345"
    print("PASS: phone formats")


def test_column_names():
    df = pd.DataFrame(columns=["Full Name ", "Email-Address", "Phone #"])
    out = standardize_column_names(df)
    assert list(out.columns) == ["full_name", "email_address", "phone"]
    print("PASS: column names")


def test_missing_normalized():
    df = pd.DataFrame({"a": ["N/A", "x", "-", "unknown"]})
    out = normalize_missing(df)
    assert out["a"].isna().sum() == 3
    print("PASS: missing values normalized")


def test_whitespace():
    df = pd.DataFrame({"a": ["  hello   world  "]})
    out = trim_whitespace(df)
    assert out["a"].iloc[0] == "hello world"
    print("PASS: whitespace")


def test_full_pipeline_dedup():
    df = pd.DataFrame({
        "name": ["Bob", "bob", "Alice"],
        "city": ["NYC", "NYC", "LA"],
    })
    # Title-casing makes Bob/bob identical, so they should dedupe to one.
    out, report = clean_dataframe(df, title_case_cols=["name"])
    assert report["duplicates_removed"] == 1
    assert report["rows_out"] == 2
    print("PASS: full pipeline dedup")


if __name__ == "__main__":
    test_phone_formats()
    test_column_names()
    test_missing_normalized()
    test_whitespace()
    test_full_pipeline_dedup()
    print("\nAll tests passed.")
