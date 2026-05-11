"""Cleaning primitives for the rainfall pipeline.

This module provides the small, composable functions that the high-level
:func:`rainfall_cleaner.clean_rainfall` pipeline chains together.

Each function is pure with respect to its inputs: it returns a new
:class:`pandas.DataFrame` and never mutates the argument in place.
"""

from __future__ import annotations

import logging
from typing import Iterable

import pandas as pd

logger = logging.getLogger(__name__)


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace from every object column and title-case ``Region``.

    All columns of dtype ``object`` are cast to ``str`` and stripped of
    leading/trailing whitespace. If the DataFrame contains a ``Region``
    column it is additionally normalized with :py:meth:`str.title` so
    values such as ``"north"`` and ``"NORTH"`` collapse to ``"North"``.

    Args:
        df: Input DataFrame. Not modified.

    Returns:
        A new DataFrame with cleaned text columns.
    """
    out = df.copy()
    obj_cols = out.select_dtypes(include="object").columns
    for col in obj_cols:
        out[col] = out[col].astype(str).str.strip()

    if "Region" in out.columns:
        out["Region"] = out["Region"].str.title()

    logger.debug("Cleaned text columns: %s", list(obj_cols))
    return out


def parse_dates(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Parse a date column safely, dropping rows where parsing fails.

    A new column ``Date_parsed`` is added that holds the parsed
    :class:`pandas.Timestamp` values. Any row where ``col`` cannot be
    interpreted as a date (including string ``"nan"`` or junk values)
    is dropped from the result.

    Args:
        df: Input DataFrame. Not modified.
        col: Name of the column containing raw date strings.

    Returns:
        A new DataFrame with the added ``Date_parsed`` column and only
        rows whose dates parsed successfully.

    Raises:
        KeyError: If ``col`` is not present in ``df``.
    """
    if col not in df.columns:
        raise KeyError(f"Column {col!r} not found in DataFrame")

    out = df.copy()
    out["Date_parsed"] = pd.to_datetime(out[col], errors="coerce")
    before = len(out)
    out = out[out["Date_parsed"].notna()].copy()
    after = len(out)
    logger.info("Dropped %d rows with invalid dates.", before - after)
    return out


def normalize_numeric(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Normalize a numeric-looking column and impute NaN with the median.

    The source column is cast to ``str``, then commas are replaced with
    dots (European decimal style) and all whitespace is removed before
    being coerced to a number. Any value that fails to coerce becomes
    ``NaN`` and is then filled with the median of the successfully
    parsed values. The cleaned values are written to ``Rainfall_norm``.

    Args:
        df: Input DataFrame. Not modified.
        col: Name of the column containing the raw numeric strings.

    Returns:
        A new DataFrame with the added ``Rainfall_norm`` column.

    Raises:
        KeyError: If ``col`` is not present in ``df``.
    """
    if col not in df.columns:
        raise KeyError(f"Column {col!r} not found in DataFrame")

    out = df.copy()
    normalized = (
        out[col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    out["Rainfall_norm"] = pd.to_numeric(normalized, errors="coerce")
    median = out["Rainfall_norm"].median(skipna=True)
    out["Rainfall_norm"] = out["Rainfall_norm"].fillna(median)
    logger.debug("Normalized numeric column %r (median=%s)", col, median)
    return out


def deduplicate(df: pd.DataFrame, subset: Iterable[str]) -> pd.DataFrame:
    """Drop duplicate rows based on the given subset of columns.

    Args:
        df: Input DataFrame. Not modified.
        subset: Iterable of column names that together form the
            deduplication key.

    Returns:
        A new DataFrame with duplicate rows removed (first occurrence
        kept).

    Raises:
        KeyError: If any column in ``subset`` is missing from ``df``.
    """
    subset_list = list(subset)
    missing = [c for c in subset_list if c not in df.columns]
    if missing:
        raise KeyError(f"Columns not found in DataFrame: {missing}")

    before = len(df)
    out = df.drop_duplicates(subset=subset_list).copy()
    logger.info("Dropped %d duplicate rows.", before - len(out))
    return out
