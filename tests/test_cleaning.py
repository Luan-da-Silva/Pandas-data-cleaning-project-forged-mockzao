"""Unit tests for :mod:`rainfall_cleaner.cleaning`."""

from __future__ import annotations

import pandas as pd
import pytest

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)


def test_clean_text_columns_strips_whitespace() -> None:
    df = pd.DataFrame({"Region": ["  north ", "EAST", " South"]})
    out = clean_text_columns(df)
    assert list(out["Region"]) == ["North", "East", "South"]


def test_clean_text_columns_title_cases_region() -> None:
    df = pd.DataFrame({"Region": ["north", "south", "EAST"], "Note": ["ok", "ok", "ok"]})
    out = clean_text_columns(df)
    assert list(out["Region"]) == ["North", "South", "East"]


def test_clean_text_columns_does_not_mutate_input() -> None:
    df = pd.DataFrame({"Region": ["  north "]})
    _ = clean_text_columns(df)
    assert df.loc[0, "Region"] == "  north "


def test_clean_text_columns_no_region_column() -> None:
    df = pd.DataFrame({"Note": ["  ok ", "fine"]})
    out = clean_text_columns(df)
    assert list(out["Note"]) == ["ok", "fine"]


def test_parse_dates_drops_invalid_rows() -> None:
    df = pd.DataFrame({"Date": ["2024-01-01", "junk", "", "2024-01-05"]})
    out = parse_dates(df, "Date")
    # Empty strings become NaT after coercion, junk too.
    assert len(out) == 2
    assert "Date_parsed" in out.columns
    assert out["Date_parsed"].notna().all()


def test_parse_dates_treats_string_nan_as_invalid() -> None:
    df = pd.DataFrame({"Date": ["nan", "2024-02-03"]})
    out = parse_dates(df, "Date")
    assert len(out) == 1
    assert out["Date_parsed"].iloc[0] == pd.Timestamp("2024-02-03")


def test_parse_dates_missing_column_raises() -> None:
    df = pd.DataFrame({"Other": ["2024-01-01"]})
    with pytest.raises(KeyError):
        parse_dates(df, "Date")


def test_normalize_numeric_comma_to_dot() -> None:
    df = pd.DataFrame({"Rainfall(mm)": ["12.5", "20,3", "15.0"]})
    out = normalize_numeric(df, "Rainfall(mm)")
    assert list(out["Rainfall_norm"]) == [12.5, 20.3, 15.0]


def test_normalize_numeric_strips_whitespace() -> None:
    df = pd.DataFrame({"Rainfall(mm)": [" 12.5 ", "20,3"]})
    out = normalize_numeric(df, "Rainfall(mm)")
    assert out["Rainfall_norm"].iloc[0] == 12.5
    assert out["Rainfall_norm"].iloc[1] == 20.3


def test_normalize_numeric_imputes_median() -> None:
    df = pd.DataFrame({"Rainfall(mm)": ["10", "20", "junk", "30"]})
    out = normalize_numeric(df, "Rainfall(mm)")
    # Median of [10, 20, 30] is 20 → junk row becomes 20.
    assert out["Rainfall_norm"].iloc[2] == 20.0
    assert not out["Rainfall_norm"].isna().any()


def test_normalize_numeric_missing_column_raises() -> None:
    df = pd.DataFrame({"Other": ["1"]})
    with pytest.raises(KeyError):
        normalize_numeric(df, "Rainfall(mm)")


def test_deduplicate_removes_duplicates() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": [
                pd.Timestamp("2024-01-01"),
                pd.Timestamp("2024-01-05"),
                pd.Timestamp("2024-01-05"),
            ],
            "Region": ["North", "North", "North"],
            "Rainfall_norm": [12.5, 20.3, 20.3],
        }
    )
    out = deduplicate(df, subset=["Date_parsed", "Region"])
    assert len(out) == 2


def test_deduplicate_preserves_distinct_rows() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": [pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-02")],
            "Region": ["North", "South"],
        }
    )
    out = deduplicate(df, subset=["Date_parsed", "Region"])
    assert len(out) == 2


def test_deduplicate_missing_column_raises() -> None:
    df = pd.DataFrame({"A": [1, 2]})
    with pytest.raises(KeyError):
        deduplicate(df, subset=["A", "Missing"])
