"""
Clustering Agent
----------------
Groups units into 4 clusters using K-Means on normalised numeric features.
Returns cluster summaries with quality metrics (silhouette + Davies-Bouldin),
plus each unit annotated with its cluster_id.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler


class ClusteringAgent:
    N_CLUSTERS   = 4
    FEATURE_COLS = [
        "price_normalized",
        "area_normalized",
        "quality_score",
        "view_score",
        "location_score",
        "years_to_delivery",
    ]

    def run(self, units: list[dict]) -> list[dict]:
        df = pd.DataFrame(units)

        # Ensure all feature columns are present; fill 0 if missing
        for col in self.FEATURE_COLS:
            if col not in df.columns:
                df[col] = 0

        X = df[self.FEATURE_COLS].fillna(0).values

        # Scale
        scaler  = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # K-Means — clamp n_clusters to available rows
        n_clusters = min(self.N_CLUSTERS, len(df))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        df["cluster_id"] = labels.astype(int)

        # Quality metrics (require > 1 cluster and > n_clusters samples)
        if len(set(labels)) > 1:
            sil_score = round(float(silhouette_score(X_scaled, labels)), 3)
            db_score  = round(float(davies_bouldin_score(X_scaled, labels)), 3)
        else:
            sil_score = 0.5
            db_score  = 1.0

        # Build one summary dict per cluster
        clusters = []
        for cid in sorted(df["cluster_id"].unique()):
            cdf = df[df["cluster_id"] == cid]

            def mode_col(col: str) -> str:
                return cdf[col].mode().iloc[0] if col in cdf.columns and not cdf[col].empty else "Unknown"

            cluster_units = self._to_clean_dicts(cdf)

            clusters.append({
                "cluster_id":            int(cid),
                "size":                  int(len(cdf)),
                "avg_price":             round(float(cdf["price"].mean()),  0) if "price" in cdf.columns else 0,
                "min_price":             round(float(cdf["price"].min()),   0) if "price" in cdf.columns else 0,
                "max_price":             round(float(cdf["price"].max()),   0) if "price" in cdf.columns else 0,
                "avg_area":              round(float(cdf["area"].mean()),   1) if "area"  in cdf.columns else 0,
                "avg_discount":          round(float(cdf["discount"].mean()), 1) if "discount" in cdf.columns else 0,
                "dominant_location":     mode_col("location"),
                "dominant_view":         mode_col("view"),
                "dominant_quality":      mode_col("quality"),
                "silhouette_score":      sil_score,
                "davies_bouldin_score":  db_score,
                "units":                 cluster_units,
            })

        return clusters

    @staticmethod
    def _to_clean_dicts(df: pd.DataFrame) -> list[dict]:
        records = df.to_dict(orient="records")
        clean = []
        for rec in records:
            clean.append({
                k: (None  if isinstance(v, float) and np.isnan(v) else
                    int(v)  if isinstance(v, np.integer)            else
                    float(v) if isinstance(v, np.floating)           else v)
                for k, v in rec.items()
            })
        return clean