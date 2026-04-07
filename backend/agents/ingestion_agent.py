"""
Ingestion Agent
---------------
Reads a CSV or Excel file, cleans the data, adds numeric features
for clustering, and returns a list of unit dictionaries.
"""

import io

import numpy as np
import pandas as pd


class IngestionAgent:
    # Maps text labels → numeric scores used as clustering features
    QUALITY_MAP = {"Basic": 1, "Standard": 2, "Premium": 3, "Luxury": 4, "Ultra-Luxury": 5}
    VIEW_MAP    = {"City": 1, "Garden": 2, "Sea": 3}
    LOC_MAP     = {"Cairo": 0, "North Coast": 1}

    # Columns we expect; we fill in sensible defaults if they are missing
    DEFAULTS = {
        "unit_id":       None,
        "project_name":  "Unknown",
        "location":      "Cairo",
        "price":         0,
        "area":          0,
        "view":          "City",
        "quality":       "Standard",
        "delivery_year": 2026,
        "discount":      0,
        "payment_plan":  "10% down",
    }

    def run(self, file_bytes: bytes, filename: str) -> list[dict]:
        # Step 1 – read the file into a DataFrame
        if filename.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(file_bytes))
        else:
            df = pd.read_csv(io.BytesIO(file_bytes))

        # Step 2 – clean column names (lowercase, underscores)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        # Step 3 – remove rows that are completely empty
        df = df.dropna(how="all").reset_index(drop=True)

        # Step 4 – add any missing columns with default values
        for col, default in self.DEFAULTS.items():
            if col not in df.columns:
                df[col] = default

        # Auto-generate unit IDs if the column is blank
        if df["unit_id"].isna().all():
            df["unit_id"] = [f"U{i + 1:03d}" for i in range(len(df))]

        # Step 5 – convert columns to the right data types
        df["price"]         = pd.to_numeric(df["price"],         errors="coerce").fillna(0).astype(float)
        df["area"]          = pd.to_numeric(df["area"],          errors="coerce").fillna(0).astype(float)
        df["delivery_year"] = pd.to_numeric(df["delivery_year"], errors="coerce").fillna(2026).astype(int)
        df["discount"]      = pd.to_numeric(df["discount"],      errors="coerce").fillna(0).astype(float)

        for col in ("location", "view", "quality"):
            df[col] = df[col].astype(str).str.strip().str.title()

        # Step 6 – add numeric features the clustering algorithm will use
        df["quality_score"]     = df["quality"].map(self.QUALITY_MAP).fillna(2).astype(int)
        df["view_score"]        = df["view"].map(self.VIEW_MAP).fillna(1).astype(int)
        df["location_score"]    = df["location"].map(self.LOC_MAP).fillna(0).astype(int)
        df["price_per_sqm"]     = np.where(df["area"] > 0, df["price"] / df["area"], 0).round(0)
        df["years_to_delivery"] = (df["delivery_year"] - 2025).clip(lower=0).astype(int)

        # Min-max normalise price and area so they are on the same scale
        df["price_normalized"] = self._minmax(df["price"])
        df["area_normalized"]  = self._minmax(df["area"])

        # Step 7 – convert to plain Python dicts (JSON-safe)
        return self._to_clean_dicts(df)

    # ── helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _minmax(series: pd.Series) -> pd.Series:
        lo, hi = series.min(), series.max()
        return ((series - lo) / max(hi - lo, 1)).round(4)

    @staticmethod
    def _to_clean_dicts(df: pd.DataFrame) -> list[dict]:
        """Convert DataFrame rows to plain dicts, replacing numpy types with Python types."""
        clean = []
        for rec in df.to_dict(orient="records"):
            clean.append({
                k: (None   if isinstance(v, float) and np.isnan(v) else
                    int(v)  if isinstance(v, np.integer)            else
                    float(v) if isinstance(v, np.floating)           else v)
                for k, v in rec.items()
            })
        return clean
