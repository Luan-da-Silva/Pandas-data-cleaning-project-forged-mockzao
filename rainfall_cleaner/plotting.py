"""Plotting helpers for the rainfall pipeline.

The plotting module is intentionally thin: it relies on
:mod:`matplotlib` and never imports it at module import time when the
backend is sensitive. To stay headless-friendly the figures are written
straight to disk and closed.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib

# Use the non-interactive Agg backend so plots can be produced in
# headless environments (CI, servers without a display).
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402  (must follow backend selection)
import pandas as pd  # noqa: E402

logger = logging.getLogger(__name__)


def plot_rainfall(df: pd.DataFrame, output_path: Path) -> Path:
    """Render a rainfall-over-time line plot grouped by region.

    The DataFrame must contain ``Date``, ``Region``, and ``Rainfall(mm)``
    columns (as produced by :func:`rainfall_cleaner.clean_rainfall`).

    Args:
        df: Cleaned rainfall DataFrame.
        output_path: Destination path for the PNG figure. Parent
            directories are created if needed.

    Returns:
        The path the figure was written to.

    Raises:
        KeyError: If any of the required columns are missing.
    """
    required = {"Date", "Region", "Rainfall(mm)"}
    missing = required - set(df.columns)
    if missing:
        raise KeyError(f"Missing required columns for plot: {sorted(missing)}")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    for region, sub in df.groupby("Region"):
        ax.plot(sub["Date"], sub["Rainfall(mm)"], marker="o", label=region)
    ax.set_title("Rainfall Over Time (cleaned)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rainfall (mm)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)

    logger.info("Wrote rainfall plot: %s", output_path)
    return output_path
