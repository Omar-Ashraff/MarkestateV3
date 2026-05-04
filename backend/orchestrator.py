"""
Orchestrator
------------
Coordinates all 9 agents in sequence.
Accepts a status_callback(step_key, message) so the API can
push progress updates to the polling endpoint.
Each agent's output is also written to data/outputs/ as a separate JSON file.

This file is the only existing-code edit required to integrate the new
Market Research (RAG) and Content agents.  Two small additions:
  1. The Content Agent now runs between Strategy and Campaign and its
     output is forwarded to the Campaign Agent.
  2. The Market Research (channel) agent is now passed the unit list
     so it can compute real portfolio benchmarks.
"""

import json
import os
from typing import Any, Callable

from agents.analytics_agent import AnalyticsAgent
from agents.campaign_agent import CampaignAgent
from agents.channel_agent import ChannelAgent
from agents.clustering_agent import ClusteringAgent
from agents.content_agent import ContentAgent
from agents.ingestion_agent import IngestionAgent
from agents.persona_agent import PersonaAgent
from agents.strategy_agent import StrategyAgent
from agents.visualization_agent import VisualizationAgent

_OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "data", "outputs")


def _save_output(step: str, data: Any) -> None:
    """Write a single agent's output to data/outputs/<step>.json."""
    os.makedirs(_OUTPUTS_DIR, exist_ok=True)
    path = os.path.join(_OUTPUTS_DIR, f"{step}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)

STEPS = [
    "ingestion",
    "clustering",
    "persona",
    "channel",
    "strategy",
    "content",
    "campaign",
    "analytics",
    "visualization",
]


class Orchestrator:
    """Master orchestrator — routes data through all agents."""

    def run(
        self,
        file_bytes: bytes,
        filename: str,
        weeks: int = 8,
        status_callback: Callable[[str, int, str], None] | None = None,
    ) -> dict[str, Any]:

        def notify(step_key: str, message: str):
            if status_callback:
                idx = STEPS.index(step_key) if step_key in STEPS else 0
                status_callback(step_key, idx, message)

        # Step 1: Ingest
        notify("ingestion", "Cleaning and validating dataset...")
        units = IngestionAgent().run(file_bytes, filename)
        notify("ingestion", f"Ingested {len(units)} units successfully.")
        _save_output("01_units", units)

        # Step 2: Cluster
        notify("clustering", f"Clustering {len(units)} units...")
        clusters = ClusteringAgent().run(units)
        sil = clusters[0].get("silhouette_score", "—") if clusters else "—"
        notify("clustering", f"Found {len(clusters)} clusters (silhouette: {sil})")
        _save_output("02_clusters", clusters)

        # Step 3: Personas
        notify("persona", "Generating buyer personas with LLM...")
        personas = PersonaAgent().run(clusters)
        names = ", ".join(p.get("name", "?") for p in personas)
        notify("persona", f"Personas: {names}")
        _save_output("03_personas", personas)

        # Step 4: Channel / Market Research (RAG)
        notify("channel", "Retrieving market intelligence per persona (RAG + portfolio + web)...")
        market_report = ChannelAgent().run(personas, units=units)
        notify("channel", f"Market research compiled for {len(personas)} personas.")
        _save_output("04_market_report", market_report)

        # Step 5: Strategy
        notify("strategy", "Building strategy and channel mix...")
        strategies = StrategyAgent().run(personas, market_report)
        notify("strategy", f"Strategy ready for {len(strategies)} personas.")
        _save_output("05_strategies", strategies)

        # Step 6: Content (NEW)
        notify("content", "Generating production-ready content kits per persona...")
        content_kits = ContentAgent().run(strategies, personas, market_report, units)
        notify("content", f"Content kits generated for {len(content_kits)} personas.")
        _save_output("06_content_kits", content_kits)

        # Step 7: Campaign plan
        notify("campaign", f"Building {weeks}-week campaign plan...")
        campaign_plan = CampaignAgent().run(strategies, units, weeks)
        notify("campaign", f"{weeks}-week plan created — {len(units)} units scheduled.")
        _save_output("07_campaign_plan", campaign_plan)

        # Step 8: Analytics
        notify("analytics", "Projecting ROI, revenue, and conversion rates...")
        analytics = AnalyticsAgent().run(campaign_plan, units)
        roi = analytics.get("roi", "—")
        notify("analytics", f"Projected ROI: {roi} | Conversion: {analytics.get('conversion_rate', '—')}")
        _save_output("08_analytics", analytics)

        # Step 9: Visualisation data
        notify("visualization", "Preparing chart data for dashboard...")
        result = {
            "clusters":      clusters,
            "personas":      personas,
            "market_report": market_report,
            "strategies":    strategies,
            "content_kits":  content_kits,
            "campaign_plan": campaign_plan,
            "analytics":     analytics,
        }
        viz_data = VisualizationAgent().run(result)
        result["visualizations"] = viz_data
        _save_output("09_visualizations", viz_data)
        notify("visualization", "Dashboard data ready.")

        return result

if __name__ == "__main__":
    # Quick test
    orchestrator = Orchestrator()
    with open("backend/data/sample_units.csv", "rb") as f:
        result = orchestrator.run(f.read(), "backend/data/sample_units.csv")

    # add to file for testing
    import json
    with open("backend/data/orchestrator_output.json", "w") as f:
        json.dump(result, f, indent=2)