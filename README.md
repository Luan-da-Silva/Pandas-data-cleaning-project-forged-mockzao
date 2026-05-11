# Rainfall Cleaner

A small, production-ready Python package that turns messy rainfall CSV
files into tidy, analysis-ready DataFrames. It was extracted from a
research notebook and packaged with type hints, tests, and a clean
public API.

## Features

- Single high-level entry point: `clean_rainfall(input_path, output_dir)`
- Composable building blocks for text cleanup, date parsing, numeric
  normalization, and deduplication
- Headless-safe plotting helper (uses the matplotlib `Agg` backend)
- Pure functions — no in-place mutation, no hidden globals
- Fully type-hinted, fully tested with `pytest`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

The `[dev]` extra brings in `pytest`. Plain `pip install -e .` is
enough to use the package at runtime.

## Quick start

```python
from pathlib import Path
from rainfall_cleaner import clean_rainfall

cleaned = clean_rainfall(
    input_path=Path("data/messy_rainfall.csv"),
    output_dir=Path("results"),
)
print(cleaned.head())
```

This will produce:

- `results/cleaned_rainfall.csv` — the tidy dataset
- `results/summary.txt` — a `describe()` summary of the cleaned data

## API reference

### `rainfall_cleaner.clean_rainfall(input_path, output_dir) -> pd.DataFrame`

The full pipeline: load → clean text → parse dates → normalize numerics
→ deduplicate → save. Returns the cleaned DataFrame with columns
`["Date", "Region", "Rainfall(mm)"]`.

### `rainfall_cleaner.cleaning`

| Function | Description |
|----------|-------------|
| `clean_text_columns(df)` | Strip whitespace from object columns and title-case `Region`. |
| `parse_dates(df, col)` | Parse `col` to datetimes; drop unparseable rows. Adds `Date_parsed`. |
| `normalize_numeric(df, col)` | Coerce a numeric-looking column (handles `12,5` and `" 12.5 "`); impute median for NaN. Adds `Rainfall_norm`. |
| `deduplicate(df, subset)` | Drop duplicate rows on a subset of columns. |

### `rainfall_cleaner.io`

| Function | Description |
|----------|-------------|
| `load_raw(path)` | Read a CSV from disk into a DataFrame. |
| `save_cleaned(df, path)` | Write a DataFrame as CSV (no index). |
| `save_summary(df, path)` | Write `df.describe(include="all")` to a text file. |

### `rainfall_cleaner.plotting`

| Function | Description |
|----------|-------------|
| `plot_rainfall(df, output_path)` | Render a rainfall-over-time line plot grouped by region. |

## Running tests

```bash
.venv/bin/python -m pytest tests/ -v
```

## Project layout

```
rainfall_cleaner/
    __init__.py        # Public API: clean_rainfall
    cleaning.py        # Text, date, numeric, dedup primitives
    io.py              # CSV load / save / summary helpers
    plotting.py        # Rainfall line plot
tests/
    __init__.py
    test_cleaning.py
    test_io.py
pyproject.toml
README.md
```

## License

MIT.
