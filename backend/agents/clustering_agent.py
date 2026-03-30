"""
agents/clustering_agent.py
───────────────────────────
Agent — Clustering Agent

PURPOSE:
  Runs the traditional ML clustering model (KMeans / DBSCAN / Agglomerative)
  on the ingested units dataset.
  Then uses LLM to assign a human-readable persona name to each cluster
  (e.g. "Budget First-Time Buyers", "North Coast Lifestyle Investors").

  This is the bridge between traditional AI (ML) and generative AI (LLM).

INPUT:
  - IngestionResult from ingestion_agent
  - Optional: project_name for context

OUTPUT (ClusteringAgentResult):
  - clustering: ClusteringResult from ML model
  - cluster_labels: dict mapping cluster_id → human persona label
  - cluster_descriptions: dict mapping cluster_id → 2-sentence description
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from dataclasses import dataclass
from pydantic import BaseModel

from llm_client import run_llm
from ml.clustering_model import run as run_clustering, ClusteringResult, ClusterProfile
from agents.ingestion_agent import IngestionResult


class ClusterLabel(BaseModel):
    cluster_id: int
    persona_name: str       # e.g. "North Coast Lifestyle Buyers"
    description: str        # 2 sentences
    marketing_hook: str     # single compelling headline for this segment


class ClusterLabels(BaseModel):
    labels: list[ClusterLabel]


@dataclass
class ClusteringAgentResult:
    clustering: ClusteringResult
    labeled_clusters: list[ClusterLabel]

    def get_label(self, cluster_id: int) -> ClusterLabel | None:
        return next((l for l in self.labeled_clusters if l.cluster_id == cluster_id), None)

    def summary(self) -> str:
        lines = []
        for label in self.labeled_clusters:
            profile = self.clustering.get_profile(label.cluster_id)
            size_info = f"{profile.size} units ({profile.pct_of_total}%)" if profile else ""
            lines.append(f"  Cluster {label.cluster_id}: {label.persona_name} — {size_info}")
        return "\n".join(lines)


def run(ingestion: IngestionResult, project_name: str = "") -> ClusteringAgentResult:
    """
    Run clustering + LLM labeling.

    Args:
        ingestion:     IngestionResult from ingestion_agent.run()
        project_name:  Optional project name for LLM context.

    Returns:
        ClusteringAgentResult with ML clusters + human-readable labels.
    """
    print("  [Clustering Agent] Running ML clustering …")
    clustering = run_clustering(ingestion.dataframe)

    print(f"  [Clustering Agent] Found {clustering.n_clusters} clusters (silhouette={clustering.silhouette_score:.3f})")
    print("  [Clustering Agent] Asking LLM to label clusters …")

    # Build cluster profiles summary for LLM
    profiles_text = ""
    for p in clustering.cluster_profiles:
        profiles_text += f"""
Cluster {p.cluster_id}:
  - Size: {p.size} units ({p.pct_of_total}% of portfolio)
  - Price tier: {p.price_tier}
  - Avg price: {p.avg_price_egp:,.0f} EGP
  - Avg price/sqm: {p.avg_price_per_sqm:,.0f} EGP
  - Avg area: {p.avg_area_sqm:.0f} sqm
  - Dominant unit type: {p.dominant_type}
  - Dominant zone: {p.dominant_zone}
  - Dominant view: {p.dominant_view}
  - Sea view %: {p.sea_view_pct:.0f}%
  - Avg payment: {p.avg_payment_years:.0f} years, {p.avg_down_payment_pct:.0f}% down
"""

    prompt = f"""
You are a real estate marketing strategist analyzing ML-clustered units{f' for project "{project_name}"' if project_name else ''}.

The clustering algorithm found {clustering.n_clusters} natural market segments.
Here are their statistical profiles:

{profiles_text}

For EACH cluster, provide:
1. persona_name: A short (3-5 word) market segment name that captures the buyer profile
   (e.g. "Young Professional Investors", "North Coast Sea View Seekers", "Affordable First-Home Buyers")
2. description: Exactly 2 sentences describing this segment and who typically buys here
3. marketing_hook: A single compelling ad headline (max 12 words) that would resonate with this segment

The names should be distinct, actionable, and reflect Egyptian real estate market realities.
"""

    result = run_llm(prompt, ClusterLabels)

    return ClusteringAgentResult(
        clustering=clustering,
        labeled_clusters=result.labels,
    )


if __name__ == "__main__":
    from agents.ingestion_agent import run as run_ingestion

    print("\n🔬 Clustering Agent Test")
    print("=" * 60)

    ingestion = run_ingestion()
    result = run(ingestion, project_name="Seashore Residences")

    print(f"\n✅ Clustering complete:")
    print(f"   Algorithm: {result.clustering.algorithm}")
    print(f"   Silhouette: {result.clustering.silhouette_score:.4f}")
    print(f"\nLabeled Clusters:")
    print(result.summary())

    print("\nDetailed Labels:")
    for label in result.labeled_clusters:
        print(f"\n  [{label.cluster_id}] {label.persona_name}")
        print(f"       {label.description}")
        print(f"       Hook: '{label.marketing_hook}'")
