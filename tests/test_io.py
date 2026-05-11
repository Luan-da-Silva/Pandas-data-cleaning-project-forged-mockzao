"""Tests for :mod:`rainfall_cleaner.io` and the full pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from rainfall_cleaner import clean_rainfall
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

MESSY_CSV_CONTENT = (
    "Date,Rainfall(mm),Region,Note\n"
    "2024-01-01, 12.5 ,North,ok\n"
    "01/02/2024,NaN,south,error\n"
    "2024/01/03,15.0,EAST,ok\n"
    ",,West,missing\n"
    '2024-01-05,"20,3",north,ok\n'
    "junk_row,junk_value,??,not needed\n"
    '2024-01-05,"20,3",north,ok\n'
)


@pytest.fixture()
def messy_csv(tmp_path: Path) -> Path:
    """Write the canonical messy rainfall fixture to ``tmp_path``."""
    path = tmp_path / "messy_rainfall.csv"
    path.write_text(MESSY_CSV_CONTENT, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# load_raw
# ---------------------------------------------------------------------------


def test_load_raw_reads_csv(messy_csv: Path) -> None:
    df = load_raw(messy_csv)
    assert df.shape == (7, 4)
    assert list(df.columns) == ["Date", "Rainfall(mm)", "Region", "Note"]


def test_load_raw_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_raw(tmp_path / "does_not_exist.csv")


# ---------------------------------------------------------------------------
# save_cleaned
# ---------------------------------------------------------------------------


def test_save_cleaned_writes_csv(tmp_path: Path) -> None:
    df = pd.DataFrame(
        {
            "Date": [pd.Timestamp("2024-01-01")],
            "Region": ["North"],
            "Rainfall(mm)": [12.5],
        }
    )
    out_path = tmp_path / "out" / "cleaned.csv"
    save_cleaned(df, out_path)

    assert out_path.exists()
    read_back = pd.read_csv(out_path)
    assert list(read_back.columns) == ["Date", "Region", "Rainfall(mm)"]
    assert read_back.iloc[0]["Region"] == "North"
    assert read_back.iloc[0]["Rainfall(mm)"] == 12.5


def test_save_cleaned_omits_index(tmp_path: Path) -> None:
    df = pd.DataFrame({"a": [1, 2]})
    out = tmp_path / "x.csv"
    save_cleaned(df, out)
    text = out.read_text(encoding="utf-8")
    # No leading "," or unnamed index column.
    assert text.splitlines()[0] == "a"


# ---------------------------------------------------------------------------
# save_summary
# ---------------------------------------------------------------------------


def test_save_summary_writes_text(tmp_path: Path) -> None:
    df = pd.DataFrame({"x": [1, 2, 3]})
    out = tmp_path / "summary.txt"
    save_summary(df, out)
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "count" in content
    assert "mean" in content


# ---------------------------------------------------------------------------
# Full pipeline integration test
# ---------------------------------------------------------------------------


def test_clean_rainfall_full_pipeline(messy_csv: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "results"
    cleaned = clean_rainfall(messy_csv, out_dir)

    # Output artifacts exist.
    assert (out_dir / "cleaned_rainfall.csv").exists()
    assert (out_dir / "summary.txt").exists()

    # Schema is the contract-specified one.
    assert list(cleaned.columns) == ["Date", "Region", "Rainfall(mm)"]

    # All dates must be parsed (no NaT survived) and sorted.
    assert cleaned["Date"].notna().all()
    assert cleaned["Date"].is_monotonic_increasing

    # Regions title-cased.
    for r in cleaned["Region"]:
        assert r == r.title()

    # No duplicate (Date, Region) pairs.
    assert not cleaned.duplicated(subset=["Date", "Region"]).any()


def test_clean_rainfall_returns_expected_rows(messy_csv: Path, tmp_path: Path) -> None:
    cleaned = clean_rainfall(messy_csv, tmp_path / "out")
    # Rows that survive the pipeline given the fixture:
    #   2024-01-01 / North / 12.5
    #   2024-01-05 / North / 20.3  (duplicate collapsed)
    assert len(cleaned) == 2
    assert set(cleaned["Region"]) == {"North"}
    assert cleaned["Rainfall(mm)"].tolist() == [12.5, 20.3]


def test_clean_rainfall_creates_output_dir(messy_csv: Path, tmp_path: Path) -> None:
    out_dir = tmp_path / "nested" / "results"
    assert not out_dir.exists()
    clean_rainfall(messy_csv, out_dir)
    assert out_dir.is_dir()


def test_clean_rainfall_missing_input(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        clean_rainfall(tmp_path / "missing.csv", tmp_path / "out")
