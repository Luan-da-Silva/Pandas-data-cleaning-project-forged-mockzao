"""Rainfall Cleaner — production-ready rainfall data cleaning pipeline.

This package transforms messy rainfall CSV data into clean, analysis-ready
DataFrames. It exposes a single high-level entry point, :func:`clean_rainfall`,
plus lower-level building blocks in the :mod:`rainfall_cleaner.cleaning`,
:mod:`rainfall_cleaner.io`, and :mod:`rainfall_cleaner.plotting` modules.

Typical usage::

    from pathlib import Path
    from rainfall_cleaner import clean_rainfall

    cleaned = clean_rainfall(Path("data/messy_rainfall.csv"), Path("results"))
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary

__all__ = [
    "clean_rainfall",
    "clean_text_columns",
    "deduplicate",
    "load_raw",
    "normalize_numeric",
    "parse_dates",
    "save_cleaned",
    "save_summary",
]

__version__ = "0.1.0"

logger = logging.getLogger(__name__)


def clean_rainfall(input_path: Path, output_dir: Path) -> pd.DataFrame:
    """Run the full rainfall cleaning pipeline.

    Loads a messy rainfall CSV, applies the standard cleaning steps
    (text normalization, date parsing, numeric normalization,
    deduplication), then writes the cleaned CSV and a textual summary
    to ``output_dir``.

    Args:
        input_path: Path to the raw rainfall CSV file.
        output_dir: Directory where ``cleaned_rainfall.csv`` and
            ``summary.txt`` will be written. Created if it does not
            already exist.

    Returns:
        The cleaned :class:`pandas.DataFrame` with columns
        ``["Date", "Region", "Rainfall(mm)"]``, sorted by date and
        region.

    Raises:
        FileNotFoundError: If ``input_path`` does not exist.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Starting rainfall cleaning pipeline: %s -> %s", input_path, output_dir)

    df = load_raw(input_path)
    df = clean_text_columns(df)
    df = parse_dates(df, "Date")
    df = normalize_numeric(df, "Rainfall(mm)")
    df = deduplicate(df, subset=["Date_parsed", "Region"])

    clean = (
        df.loc[:, ["Date_parsed", "Region", "Rainfall_norm"]]
        .rename(columns={"Date_parsed": "Date", "Rainfall_norm": "Rainfall(mm)"})
        .sort_values(["Date", "Region"])
        .reset_index(drop=True)
    )

    save_cleaned(clean, output_dir / "cleaned_rainfall.csv")
    save_summary(clean, output_dir / "summary.txt")

    logger.info("Pipeline complete: %d rows written.", len(clean))
    return clean
