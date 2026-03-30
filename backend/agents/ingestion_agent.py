"""
agents/ingestion_agent.py
──────────────────────────
Agent — Ingestion Agent

PURPOSE:
  Processes and cleans the units dataset.
  Extracts features (price, area, bedrooms, delivery, payment, etc.)
  Sends structured data to the Clustering Agent.

  Corresponds to the "Ingestion Agent" box in your architecture diagram.

INPUT:
  - Optional path to a custom CSV/Excel units file.
    If None, uses the built-in 48-unit sample dataset.

OUTPUT (IngestionResult):
  - dataframe:    cleaned pandas DataFrame ready for ML
  - feature_cols: list of feature column names used
  - stats:        dict of basic dataset statistics
  - issues:       list of any data quality warnings
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from dataclasses import dataclass, field

from data.sample_units import get_dataframe


FEATURE_COLS_ML = [
    "price_per_sqm", "area_sqm", "bedrooms", "floor_ratio",
    "is_sea_view", "is_coastal", "down_payment_pct", "payment_years",
]


@dataclass
class IngestionResult:
    dataframe: pd.DataFrame
    feature_cols: list[str]
    stats: dict
    issues: list[str] = field(default_factory=list)

    def summary(self) -> str:
        return (
            f"{self.stats['n_units']} units | "
            f"{self.stats['n_zones']} zones | "
            f"Price range: {self.stats['price_min']:,.0f}–{self.stats['price_max']:,.0f} EGP"
        )


def run(csv_path: str | None = None) -> IngestionResult:
    """
    Load, validate, and prepare the units dataset.

    Args:
        csv_path: Optional path to a CSV file. If None, uses built-in sample.

    Returns:
        IngestionResult with clean DataFrame and metadata.
    """
    issues = []

    # ── Load ────────────────────────────────────────────────────────────
    if csv_path:
        print(f"  [Ingestion] Loading from: {csv_path}")
        df = pd.read_csv(csv_path)
    else:
        print("  [Ingestion] Using built-in 48-unit Egyptian dataset")
        df = get_dataframe()

    # ── Validate ─────────────────────────────────────────────────────────
    required = ["price_egp", "area_sqm", "zone", "type", "view"]
    for col in required:
        if col not in df.columns:
            issues.append(f"Missing column: {col}")

    # Check for nulls in feature cols
    for col in FEATURE_COLS_ML:
        if col in df.columns and df[col].isna().any():
            n = df[col].isna().sum()
            df[col] = df[col].fillna(df[col].median())
            issues.append(f"Filled {n} nulls in '{col}' with median")

    # Price sanity check
    if "price_egp" in df.columns:
        outliers = df[df["price_egp"] > 100_000_000]
        if len(outliers):
            issues.append(f"{len(outliers)} units with price > 100M EGP (verify)")

    # ── Stats ─────────────────────────────────────────────────────────────
    stats = {
        "n_units": len(df),
        "n_zones": df["zone"].nunique() if "zone" in df.columns else 0,
        "n_types": df["type"].nunique() if "type" in df.columns else 0,
        "price_min": df["price_egp"].min() if "price_egp" in df.columns else 0,
        "price_max": df["price_egp"].max() if "price_egp" in df.columns else 0,
        "price_mean": df["price_egp"].mean() if "price_egp" in df.columns else 0,
        "zones": df["zone"].value_counts().to_dict() if "zone" in df.columns else {},
    }

    print(f"  [Ingestion] {stats['n_units']} units loaded across {stats['n_zones']} zones")
    if issues:
        for issue in issues:
            print(f"  [Ingestion] ⚠️  {issue}")

    return IngestionResult(
        dataframe=df,
        feature_cols=FEATURE_COLS_ML,
        stats=stats,
        issues=issues,
    )


if __name__ == "__main__":
    result = run()
    print(f"\n✅ Ingestion complete: {result.summary()}")
    print(f"   Zones: {result.stats['zones']}")
    if result.issues:
        print(f"   Issues: {result.issues}")
