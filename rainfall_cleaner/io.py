"""Input/output utilities for the rainfall pipeline.

These helpers wrap the few :mod:`pandas` I/O calls used by the pipeline
so callers always pass :class:`pathlib.Path` objects and so that side
effects (directory creation, summary file writes) are centralized.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def load_raw(path: Path) -> pd.DataFrame:
    """Load a raw rainfall CSV from disk.

    Args:
        path: Path to a CSV file.

    Returns:
        The CSV loaded as a :class:`pandas.DataFrame`.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Raw input CSV not found: {path}")

    df = pd.read_csv(path)
    logger.info("Loaded raw CSV %s with shape %s", path, df.shape)
    return df


def save_cleaned(df: pd.DataFrame, path: Path) -> None:
    """Write the cleaned DataFrame to a CSV file.

    The parent directory of ``path`` is created if it does not exist.
    The index is not written.

    Args:
        df: Cleaned DataFrame.
        path: Destination path for the CSV.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Wrote cleaned CSV: %s (%d rows)", path, len(df))


def save_summary(df: pd.DataFrame, path: Path) -> None:
    """Write a textual ``describe`` summary of ``df`` to disk.

    The output is the result of ``df.describe(include="all")`` formatted
    via :py:meth:`pandas.DataFrame.to_string`, written using UTF-8.

    Args:
        df: DataFrame to summarize.
        path: Destination path for the summary text file.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    summary = df.describe(include="all").to_string()
    path.write_text(summary, encoding="utf-8")
    logger.info("Wrote summary: %s", path)
