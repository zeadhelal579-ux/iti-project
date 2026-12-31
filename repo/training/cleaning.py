"""Row-level parsing and cleaning helpers (no dataset-wide statistics -> leakage-safe)."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from training.config import AREA_RANGE, SQM_TO_SQFT, SQYRD_TO_SQFT

_AMOUNT_MULTIPLIERS = {"lac": 1e5, "cr": 1e7}
_AREA_MULTIPLIERS = {"sqft": 1.0, "sqm": SQM_TO_SQFT, "sqyrd": SQYRD_TO_SQFT}


def parse_amount(x: object) -> float | None:
    """Parse Indian price strings ('42 Lac', '1.2 Cr') into float INR; invalid -> None."""
    if not isinstance(x, str):
        return None
    text = x.strip().lower().replace(",", "")
    for unit, mult in _AMOUNT_MULTIPLIERS.items():
        if unit in text:
            num_str = text.replace(unit, "").strip()
            try:
                val = float(num_str) * mult
                return val if np.isfinite(val) else None
            except ValueError:
                return None
    try:
        val = float(text)
        return val if np.isfinite(val) else None
    except ValueError:
        return None


def parse_area(x: object) -> float | None:
    """Parse area strings ('1200 sqft', '140 sqm', '200 sqyrd') into float sqft; unknown -> None."""
    if not isinstance(x, str):
        return None
    text = x.strip().lower().replace(",", "")
    for unit, mult in _AREA_MULTIPLIERS.items():
        if text.endswith(unit):
            num_str = text[: -len(unit)].strip()
            try:
                val = float(num_str) * mult
                return val if np.isfinite(val) else None
            except ValueError:
                return None
    try:
        val = float(text)
        return val if np.isfinite(val) else None
    except ValueError:
        return None


def parse_floor(x: object) -> int | None:
    """Parse floor strings ('3 out of 10' -> 3, 'Ground' -> 0, 'Basement' -> -1); invalid -> None."""
    if not isinstance(x, str):
        return None
    text = x.strip().lower()
    if "basement" in text:
        return -1
    if "ground" in text:
        return 0
    match = re.search(r"-?\d+", text)
    if match:
        try:
            return int(match.group(0))
        except ValueError:
            return None
    return None


def clean_raw_dataframe(
    raw: pd.DataFrame, *, preserve_index: bool = False
) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Apply deterministic row-level parsing and filtering; return cleaned df and row-count audit."""
    df = raw.copy()
    df["price_clean"] = df["Amount(in rupees)"].apply(parse_amount)

    area_carpet = df["Carpet Area"].apply(parse_area)
    area_super = df["Super Area"].apply(parse_area)
    df["carpet_area_sqft"] = area_carpet.fillna(area_super)
    df["area_source"] = np.where(area_carpet.notna(), "carpet", np.where(area_super.notna(), "super", "none"))

    df["floor_num"] = df["Floor"].apply(parse_floor)
    df["bathroom"] = pd.to_numeric(df["Bathroom"], errors="coerce")
    df["balcony"] = pd.to_numeric(df["Balcony"], errors="coerce")

    steps: list[tuple[str, int]] = [("start", len(df))]
    df = df.dropna(subset=["price_clean"])
    steps.append(("has price", len(df)))
    df = df[df["price_clean"] > 0]
    steps.append(("price > 0", len(df)))
    df = df.dropna(subset=["carpet_area_sqft"])
    steps.append(("has area", len(df)))
    df = df[df["carpet_area_sqft"].between(*AREA_RANGE)]
    steps.append(("area in range", len(df)))

    keep = [
        "price_clean",
        "carpet_area_sqft",
        "floor_num",
        "bathroom",
        "balcony",
        "location",
        "Furnishing",
        "Transaction",
        "Ownership",
        "facing",
        "area_source",
    ]
    cleaned = df[keep]
    return (cleaned if preserve_index else cleaned.reset_index(drop=True)), steps
