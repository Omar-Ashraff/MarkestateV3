"""
agents/market_research_agent_rag.py
─────────────────────────────────────
Agent — Market Research Agent (RAG)
This is the upgraded version of market_intelligence_agent.py.

HOW IT WORKS:
  1. Runs the traditional ML clustering model on the units dataset
  2. For each cluster profile, queries the RAG retriever to find
     grounded market intelligence from the 10 research documents
  3. Combines cluster stats + retrieved context into a rich LLM prompt
  4. Returns a fully grounded MarketIntelligenceOutput

This is the "RAG Store" node from your architecture diagram —
the agent that pulls competitor pricing, demand trends, and market insights
from a real knowledge base rather than relying on hallucination.

INPUT:
  - project_name: str
  - target_locations: list[str]
  - unit_types: list[str]
  - Optional: pre-loaded ClusteringResult (skips re-running clustering)

OUTPUT:
  - MarketIntelligenceOutput (same schema as market_intelligence_agent)
  - Also returns ClusteringResult so downstream agents can use cluster labels
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from dataclasses import dataclass
from typing import Optional

from llm_client import run_llm
from models.schemas import MarketIntelligenceOutput
from ml.clustering_model import run as run_clustering, ClusteringResult, print_report
from rag.retriever import get_retriever
from data.sample_units import get_dataframe


SYSTEM_PROMPT = """
You are a senior real estate market analyst with access to real Egyptian market intelligence.
The [RETRIEVED MARKET INTELLIGENCE] sections below contain real data from surveys, 
developer reports, and market studies. Use them as your primary source of truth.
Never contradict them. Fill gaps with your knowledge of Egyptian real estate (2024-2025).
"""


@dataclass
class RAGMarketResearchResult:
    """Combined output: LLM market analysis + ML clusters + raw retrieval."""
    market_output: MarketIntelligenceOutput
    clustering: ClusteringResult
    retrieved_context_used: str


def _build_cluster_summary(result: ClusteringResult) -> str:
    """Convert ClusteringResult into a plain-text summary for the prompt."""
    lines = [
        f"ML Clustering Results ({result.algorithm}, silhouette={result.silhouette_score:.3f}):",
        f"Found {result.n_clusters} natural market segments:\n",
    ]
    for p in result.cluster_profiles:
        lines.append(
            f"Cluster {p.cluster_id} [{p.price_tier}] — {p.size} units ({p.pct_of_total}%)\n"
            f"  Avg price: {p.avg_price_egp:,.0f} EGP | {p.avg_price_per_sqm:,.0f} EGP/sqm\n"
            f"  Avg area: {p.avg_area_sqm:.0f} sqm | Bedrooms dominant: {p.dominant_type}\n"
            f"  Top zone: {p.dominant_zone} | Sea view: {p.sea_view_pct:.0f}%\n"
            f"  Payment: {p.avg_payment_years:.0f} yrs / {p.avg_down_payment_pct:.0f}% down\n"
        )
    return "\n".join(lines)


def run(
    project_name: str,
    target_locations: list[str],
    unit_types: list[str],
    clustering_result: Optional[ClusteringResult] = None,
) -> RAGMarketResearchResult:
    """
    Execute the RAG-powered Market Research Agent.

    Steps:
      1. Run (or reuse) ML clustering on the units dataset
      2. Query RAG for relevant market intelligence
      3. Combine into a grounded LLM prompt
      4. Return MarketIntelligenceOutput + ClusteringResult

    Args:
        project_name:       Name of the real estate project.
        target_locations:   Zones to focus the analysis on.
        unit_types:         Unit types in the project.
        clustering_result:  Pre-computed ClusteringResult (optional).

    Returns:
        RAGMarketResearchResult with all three components.
    """
    retriever = get_retriever()

    # ── Step 1: Run clustering if not pre-computed ─────────────────────────
    if clustering_result is None:
        print("  [RAG Agent] Running ML clustering …")
        df = get_dataframe()
        clustering_result = run_clustering(df)
    else:
        print("  [RAG Agent] Using pre-computed clustering result")

    cluster_summary = _build_cluster_summary(clustering_result)

    # ── Step 2: RAG retrieval — 3 targeted queries ─────────────────────────
    print("  [RAG Agent] Retrieving market intelligence …")

    location_str = ", ".join(target_locations)
    queries = [
        f"real estate demand pricing {location_str}",
        f"buyer personas marketing channels Egypt",
        f"EGP devaluation investment returns real estate",
    ]

    context_parts = []
    for q in queries:
        chunks = retriever.search(q, k=2)
        context_parts.append(retriever.format_context(chunks, max_chars=2000))

    full_context = "\n\n".join(context_parts)

    # ── Step 3: LLM prompt with grounded context ──────────────────────────
    prompt = f"""
Project: "{project_name}"
Target Locations: {location_str}
Unit Types: {", ".join(unit_types)}

{full_context}

{cluster_summary}

Using the retrieved market intelligence above AND the ML cluster analysis,
provide a comprehensive market research output for this project:

1. Location demand for each target location:
   - demand_level: High / Medium / Low (based on retrieved data)
   - key_drivers: 3–5 specific drivers from the retrieved context

2. Competitor insights (2–3 competitors relevant to the target locations):
   - competitor_name: real Egyptian developer or project
   - strengths: based on retrieved data
   - weaknesses: based on retrieved data
   - avg_price_per_sqm: realistic EGP value from retrieved pricing data

3. Opportunity heatmap: for each location, one of:
   High Opportunity / Emerging / Competitive / Saturated

4. Summary: 3-sentence executive paragraph grounded in the retrieved data.
   Include specific numbers from the retrieved context where relevant.

IMPORTANT: Your answer must be consistent with the retrieved data above.
If the retrieved data states CPL is 350-800 EGP for Meta ads, don't contradict that.
"""

    print("  [RAG Agent] Calling LLM with grounded context …")
    market_output = run_llm(
        prompt=prompt,
        response_model=MarketIntelligenceOutput,
        system=SYSTEM_PROMPT,
    )

    return RAGMarketResearchResult(
        market_output=market_output,
        clustering=clustering_result,
        retrieved_context_used=full_context,
    )


# ── Standalone test ───────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🔬 RAG Market Research Agent")
    print("=" * 60)

    result = run(
        project_name="Seashore Residences Phase 2",
        target_locations=["North Coast", "New Cairo", "Sheikh Zayed"],
        unit_types=["Studio", "2BR", "3BR", "Villa"],
    )

    print("\n📊 Cluster Summary:")
    print_report(result.clustering)

    print("\n\n🌍 Market Intelligence Output:")
    print(json.dumps(result.market_output.model_dump(), indent=2, ensure_ascii=False))
