"""
Clustering Agent
----------------
Groups units into buyer segments using K-Means clustering.
Automatically picks the best number of clusters (k) by testing
k = 2..5 and choosing the one with the highest silhouette score.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler


class ClusteringAgent:
    # Numeric columns fed into the clustering model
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

        # Make sure every feature column exists (fill 0 if missing)
        for col in self.FEATURE_COLS:
            if col not in df.columns:
                df[col] = 0

        # Scale features so no single column dominates by magnitude
        X = df[self.FEATURE_COLS].fillna(0).values
        X_scaled = StandardScaler().fit_transform(X)

        # Choose the best k, then cluster
        k = self._best_k(X_scaled)
        labels = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(X_scaled)
        df["cluster_id"] = labels.astype(int)

        # Compute quality metrics for the resulting clusters
        if len(set(labels)) > 1:
            sil = round(float(silhouette_score(X_scaled, labels)), 3)
            db  = round(float(davies_bouldin_score(X_scaled, labels)), 3)
        else:
            sil, db = 0.5, 1.0

        # Build one summary dict per cluster
        clusters = []
        for cid in sorted(df["cluster_id"].unique()):
            group = df[df["cluster_id"] == cid]
            clusters.append({
                "cluster_id":           int(cid),
                "size":                 int(len(group)),
                "avg_price":            self._col_mean(group, "price"),
                "min_price":            self._col_min(group, "price"),
                "max_price":            self._col_max(group, "price"),
                "avg_area":             self._col_mean(group, "area", decimals=1),
                "avg_discount":         self._col_mean(group, "discount", decimals=1),
                "dominant_location":    self._mode(group, "location"),
                "dominant_view":        self._mode(group, "view"),
                "dominant_quality":     self._mode(group, "quality"),
                "silhouette_score":     sil,
                "davies_bouldin_score": db,
                "units":                self._to_clean_dicts(group),
            })

        return clusters

    # ── helpers ───────────────────────────────────────────────────────────────

    def _best_k(self, X_scaled: np.ndarray) -> int:
        """Try k = 2..5; return the k with the highest silhouette score."""
        best_k, best_score = 2, -1.0
        for k in range(2, min(6, len(X_scaled))):
            labels = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(X_scaled)
            if len(set(labels)) < 2:
                continue
            score = silhouette_score(X_scaled, labels)
            if score > best_score:
                best_score, best_k = score, k
        return best_k

    @staticmethod
    def _mode(df: pd.DataFrame, col: str) -> str:
        if col in df.columns and not df[col].empty:
            return df[col].mode().iloc[0]
        return "Unknown"

    @staticmethod
    def _col_mean(df: pd.DataFrame, col: str, decimals: int = 0) -> float:
        return round(float(df[col].mean()), decimals) if col in df.columns else 0

    @staticmethod
    def _col_min(df: pd.DataFrame, col: str) -> float:
        return round(float(df[col].min()), 0) if col in df.columns else 0

    @staticmethod
    def _col_max(df: pd.DataFrame, col: str) -> float:
        return round(float(df[col].max()), 0) if col in df.columns else 0

    @staticmethod
    def _to_clean_dicts(df: pd.DataFrame) -> list[dict]:
        """Convert DataFrame rows to plain Python dicts (JSON-safe)."""
        clean = []
        for rec in df.to_dict(orient="records"):
            clean.append({
                k: (None   if isinstance(v, float) and np.isnan(v) else
                    int(v)  if isinstance(v, np.integer)            else
                    float(v) if isinstance(v, np.floating)           else v)
                for k, v in rec.items()
            })
        return clean
