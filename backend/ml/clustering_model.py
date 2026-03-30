"""
ml/clustering_model.py
───────────────────────
Traditional AI Clustering Module

PURPOSE:
  Groups real estate units into meaningful market segments using classical ML.
  Tries KMeans, DBSCAN, and Agglomerative clustering, then selects the best
  model by Silhouette Score.

FEATURES USED:
  - price_per_sqm          (normalized)
  - area_sqm               (normalized)
  - bedrooms
  - floor_ratio            (floor / total_floors)
  - is_sea_view            (binary)
  - is_coastal             (binary)
  - down_payment_pct
  - payment_years

OUTPUT:
  - ClusteringResult dataclass with: labels, model, scaler, cluster_profiles
  - Each cluster gets a human-readable label assigned by the LLM agent later,
    but also a statistical profile generated here.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

from data.sample_units import get_dataframe


# ── Feature columns used for clustering ──────────────────────────────────
FEATURE_COLS = [
    "price_per_sqm",
    "area_sqm",
    "bedrooms",
    "floor_ratio",
    "is_sea_view",
    "is_coastal",
    "down_payment_pct",
    "payment_years",
]


@dataclass
class ClusterProfile:
    """Statistical summary of a single cluster."""
    cluster_id: int
    size: int
    pct_of_total: float
    avg_price_egp: float
    avg_price_per_sqm: float
    avg_area_sqm: float
    dominant_zone: str
    dominant_type: str
    dominant_view: str
    sea_view_pct: float
    avg_payment_years: float
    avg_down_payment_pct: float
    price_tier: str          # Budget / Mid-range / Premium / Luxury / Ultra-luxury
    unit_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "unit_ids"}


@dataclass
class ClusteringResult:
    """Full result of the clustering pipeline."""
    algorithm: str
    n_clusters: int
    silhouette_score: float
    labels: np.ndarray
    cluster_profiles: list[ClusterProfile]
    feature_cols: list[str]
    scaler: StandardScaler
    pca_coords: Optional[np.ndarray] = None   # 2D coords for visualisation

    def get_profile(self, cluster_id: int) -> Optional[ClusterProfile]:
        return next((p for p in self.cluster_profiles if p.cluster_id == cluster_id), None)


# ── Helper: determine price tier ─────────────────────────────────────────
def _price_tier(avg_price: float) -> str:
    if avg_price < 2_500_000:
        return "Budget"
    elif avg_price < 6_000_000:
        return "Mid-range"
    elif avg_price < 12_000_000:
        return "Premium"
    elif avg_price < 25_000_000:
        return "Luxury"
    else:
        return "Ultra-luxury"


# ── Build cluster profiles ────────────────────────────────────────────────
def _build_profiles(df: pd.DataFrame, labels: np.ndarray) -> list[ClusterProfile]:
    df = df.copy()
    df["cluster"] = labels
    total = len(df)
    profiles = []

    for cid in sorted(df["cluster"].unique()):
        if cid == -1:
            continue   # DBSCAN noise
        sub = df[df["cluster"] == cid]
        profile = ClusterProfile(
            cluster_id=int(cid),
            size=len(sub),
            pct_of_total=round(len(sub) / total * 100, 1),
            avg_price_egp=round(sub["price_egp"].mean(), 0),
            avg_price_per_sqm=round(sub["price_per_sqm"].mean(), 0),
            avg_area_sqm=round(sub["area_sqm"].mean(), 1),
            dominant_zone=sub["zone"].mode()[0],
            dominant_type=sub["type"].mode()[0],
            dominant_view=sub["view"].mode()[0],
            sea_view_pct=round(sub["is_sea_view"].mean() * 100, 1),
            avg_payment_years=round(sub["payment_years"].mean(), 1),
            avg_down_payment_pct=round(sub["down_payment_pct"].mean(), 1),
            price_tier=_price_tier(sub["price_egp"].mean()),
            unit_ids=sub["unit_id"].tolist(),
        )
        profiles.append(profile)

    return profiles


# ── Try multiple algorithms ───────────────────────────────────────────────
def _try_kmeans(X_scaled: np.ndarray) -> tuple[str, np.ndarray, float]:
    """Try KMeans for k=3..7, return best by silhouette."""
    best_score, best_labels, best_k = -1, None, 4
    for k in range(3, 8):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        score = silhouette_score(X_scaled, labels)
        if score > best_score:
            best_score, best_labels, best_k = score, labels, k
    return f"KMeans(k={best_k})", best_labels, best_score


def _try_agglomerative(X_scaled: np.ndarray) -> tuple[str, np.ndarray, float]:
    """Try Agglomerative for k=3..6."""
    best_score, best_labels, best_k = -1, None, 4
    for k in range(3, 7):
        agg = AgglomerativeClustering(n_clusters=k, linkage="ward")
        labels = agg.fit_predict(X_scaled)
        score = silhouette_score(X_scaled, labels)
        if score > best_score:
            best_score, best_labels, best_k = score, labels, k
    return f"Agglomerative(k={best_k})", best_labels, best_score


def _try_dbscan(X_scaled: np.ndarray) -> tuple[str, np.ndarray, float]:
    """Try DBSCAN with various eps values."""
    best_score, best_labels, best_eps = -1, None, 1.0
    for eps in [0.5, 0.8, 1.0, 1.2, 1.5]:
        db = DBSCAN(eps=eps, min_samples=3)
        labels = db.fit_predict(X_scaled)
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        n_noise = list(labels).count(-1)
        if n_clusters < 2 or n_noise > len(labels) * 0.3:
            continue
        mask = labels != -1
        if mask.sum() < 10:
            continue
        score = silhouette_score(X_scaled[mask], labels[mask])
        if score > best_score:
            best_score, best_labels, best_eps = score, labels, eps
    if best_labels is None:
        best_labels = np.zeros(len(X_scaled), dtype=int)
        best_score = 0.0
    return f"DBSCAN(eps={best_eps})", best_labels, best_score


# ── PCA for 2D visualisation ──────────────────────────────────────────────
def _pca_2d(X_scaled: np.ndarray) -> np.ndarray:
    pca = PCA(n_components=2, random_state=42)
    return pca.fit_transform(X_scaled)


# ── Main entry point ──────────────────────────────────────────────────────
def run(df: Optional[pd.DataFrame] = None) -> ClusteringResult:
    """
    Run the full clustering pipeline.

    Args:
        df: Optional pre-loaded DataFrame. If None, loads from sample_units.

    Returns:
        ClusteringResult with the best algorithm, cluster labels, and profiles.
    """
    if df is None:
        df = get_dataframe()

    # Prepare features
    X = df[FEATURE_COLS].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Run all three algorithms
    results = []
    for name, labels, score in [
        _try_kmeans(X_scaled),
        _try_agglomerative(X_scaled),
        _try_dbscan(X_scaled),
    ]:
        results.append((score, name, labels))
        print(f"  {name:<30}  silhouette={score:.3f}")

    # Pick best
    results.sort(key=lambda x: x[0], reverse=True)
    best_score, best_name, best_labels = results[0]

    print(f"\n  ✅ Best: {best_name}  (silhouette={best_score:.3f})")

    # PCA 2D projection
    pca_coords = _pca_2d(X_scaled)

    # Build profiles
    profiles = _build_profiles(df, best_labels)

    return ClusteringResult(
        algorithm=best_name,
        n_clusters=len(profiles),
        silhouette_score=round(best_score, 4),
        labels=best_labels,
        cluster_profiles=profiles,
        feature_cols=FEATURE_COLS,
        scaler=scaler,
        pca_coords=pca_coords,
    )


def print_report(result: ClusteringResult) -> None:
    """Pretty-print cluster profiles to console."""
    print(f"\n{'='*65}")
    print(f"  Clustering Report — {result.algorithm}")
    print(f"  Silhouette Score : {result.silhouette_score:.4f}  (higher = better, max 1.0)")
    print(f"  Clusters found   : {result.n_clusters}")
    print(f"{'='*65}")
    for p in result.cluster_profiles:
        print(f"\n  Cluster {p.cluster_id}  [{p.price_tier}]  — {p.size} units ({p.pct_of_total}%)")
        print(f"    Avg price       : {p.avg_price_egp:>14,.0f} EGP")
        print(f"    Avg price/sqm   : {p.avg_price_per_sqm:>14,.0f} EGP")
        print(f"    Avg area        : {p.avg_area_sqm:>14.0f} sqm")
        print(f"    Top zone        : {p.dominant_zone}")
        print(f"    Top unit type   : {p.dominant_type}")
        print(f"    Sea view %      : {p.sea_view_pct:.0f}%")
        print(f"    Avg payment     : {p.avg_payment_years:.0f} yrs / {p.avg_down_payment_pct:.0f}% down")


# ── Standalone test ───────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🔬 Clustering Pipeline")
    print("Trying KMeans, Agglomerative, DBSCAN…\n")
    result = run()
    print_report(result)
