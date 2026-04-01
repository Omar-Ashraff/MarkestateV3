"""
Orchestrator
------------
Coordinates all 8 agents in sequence.
Accepts a status_callback(step_key, message) so the API can
push progress updates to the polling endpoint.
"""

from typing import Any, Callable

from agents.analytics_agent import AnalyticsAgent
from agents.campaign_agent import CampaignAgent
from agents.channel_agent import ChannelAgent
from agents.clustering_agent import ClusteringAgent
from agents.ingestion_agent import IngestionAgent
from agents.persona_agent import PersonaAgent
from agents.strategy_agent import StrategyAgent
from agents.visualization_agent import VisualizationAgent

STEPS = [
    "ingestion",
    "clustering",
    "persona",
    "channel",
    "strategy",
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

        # Step 2: Cluster
        notify("clustering", f"Clustering {len(units)} units...")
        clusters = ClusteringAgent().run(units)
        sil = clusters[0].get("silhouette_score", "—") if clusters else "—"
        notify("clustering", f"Found {len(clusters)} clusters (silhouette: {sil})")

        # Step 3: Personas
        notify("persona", "Generating buyer personas with LLM...")
        personas = PersonaAgent().run(clusters)
        names = ", ".join(p.get("name", "?") for p in personas)
        notify("persona", f"Personas: {names}")

        # Step 4: Channel / Market research
        notify("channel", "Retrieving market intelligence per persona...")
        market_report = ChannelAgent().run(personas)
        notify("channel", f"Channel strategy built for {len(personas)} personas.")

        # Step 5: Strategy + content
        notify("strategy", "Building strategy and generating ad content...")
        strategies = StrategyAgent().run(personas, market_report)
        notify("strategy", f"Strategy and copy ready for {len(strategies)} personas.")

        # Step 6: Campaign plan
        notify("campaign", f"Building {weeks}-week campaign plan...")
        campaign_plan = CampaignAgent().run(strategies, units, weeks)
        notify("campaign", f"{weeks}-week plan created — {len(units)} units scheduled.")

        # Step 7: Analytics
        notify("analytics", "Projecting ROI, revenue, and conversion rates...")
        analytics = AnalyticsAgent().run(campaign_plan, units)
        roi = analytics.get("roi", "—")
        notify("analytics", f"Projected ROI: {roi} | Conversion: {analytics.get('conversion_rate', '—')}")

        # Step 8: Visualisation data
        notify("visualization", "Preparing chart data for dashboard...")
        result = {
            "clusters":      clusters,
            "personas":      personas,
            "market_report": market_report,
            "strategies":    strategies,
            "campaign_plan": campaign_plan,
            "analytics":     analytics,
        }
        viz_data = VisualizationAgent().run(result)
        result["visualizations"] = viz_data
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
    