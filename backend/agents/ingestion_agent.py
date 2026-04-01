"""
Ingestion Agent
---------------
Parses a CSV or Excel file (bytes), cleans it, adds derived features,
and returns a JSON-serialisable list of unit dicts ready for clustering.
"""

import io

import numpy as np
import pandas as pd


class IngestionAgent:
    QUALITY_MAP = {
        "Basic": 1, "Standard": 2, "Premium": 3,
        "Luxury": 4, "Ultra-Luxury": 5,
    }
    VIEW_MAP    = {"City": 1, "Garden": 2, "Sea": 3}
    LOC_MAP     = {"Cairo": 0, "North Coast": 1}

    def run(self, file_bytes: bytes, filename: str) -> list[dict]:
        # ── 1. Read file ──────────────────────────────────────────────────────
        if filename.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(file_bytes))
        else:
            df = pd.read_csv(io.BytesIO(file_bytes))

        # ── 2. Normalise column names ─────────────────────────────────────────
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        # ── 3. Drop fully empty rows ──────────────────────────────────────────
        df = df.dropna(how="all").reset_index(drop=True)

        # ── 4. Ensure all required columns exist (fill sensible defaults) ─────
        defaults: dict = {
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
        for col, val in defaults.items():
            if col not in df.columns:
                df[col] = val

        # Auto-generate unit_id if missing
        if df["unit_id"].isna().all():
            df["unit_id"] = [f"U{i+1:03d}" for i in range(len(df))]

        # ── 5. Type coercion ──────────────────────────────────────────────────
        df["price"]         = pd.to_numeric(df["price"],         errors="coerce").fillna(0).astype(float)
        df["area"]          = pd.to_numeric(df["area"],          errors="coerce").fillna(0).astype(float)
        df["delivery_year"] = pd.to_numeric(df["delivery_year"], errors="coerce").fillna(2026).astype(int)
        df["discount"]      = pd.to_numeric(df["discount"],      errors="coerce").fillna(0).astype(float)

        # Standardise string columns
        for col in ("location", "view", "quality"):
            df[col] = df[col].astype(str).str.strip().str.title()

        # ── 6. Derived / encoded features ────────────────────────────────────
        df["quality_score"]   = df["quality"].map(self.QUALITY_MAP).fillna(2).astype(int)
        df["view_score"]      = df["view"].map(self.VIEW_MAP).fillna(1).astype(int)
        df["location_score"]  = df["location"].map(self.LOC_MAP).fillna(0).astype(int)
        df["price_per_sqm"]   = np.where(df["area"] > 0, df["price"] / df["area"], 0).round(0)
        df["years_to_delivery"] = (df["delivery_year"] - 2025).clip(lower=0).astype(int)

        # Min-max normalise price and area (avoid div-by-zero)
        p_min, p_max = df["price"].min(), df["price"].max()
        a_min, a_max = df["area"].min(),  df["area"].max()
        df["price_normalized"] = ((df["price"] - p_min) / max(p_max - p_min, 1)).round(4)
        df["area_normalized"]  = ((df["area"]  - a_min) / max(a_max  - a_min, 1)).round(4)

        # ── 7. Convert to plain dicts (JSON-serialisable) ─────────────────────
        records = df.to_dict(orient="records")
        # Replace NaN / numpy types that JSON cannot serialise
        clean = []
        for rec in records:
            clean.append({
                k: (None if (isinstance(v, float) and np.isnan(v)) else
                    int(v)  if isinstance(v, (np.integer,))          else
                    float(v) if isinstance(v, (np.floating,))         else v)
                for k, v in rec.items()
            })
        return clean


if __name__ == "__main__":
    # Quick test
    agent = IngestionAgent()
    with open("backend/data/sample_units.csv", "rb") as f:
        units = agent.run(f.read(), "backend/data/sample_units.csv")
    print(units)
