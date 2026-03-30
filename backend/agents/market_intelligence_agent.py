"""
agents/market_intelligence_agent.py
─────────────────────────────────────
Agent 2 — Market Intelligence Agent
Inspired by: environment zones (mall, club, coast, Cairo vs North Coast)

PURPOSE:
  Analyzes the real estate market environment across target zones.
  Pulls competitor pricing, demand signals, and regional performance differences
  to produce a location-based opportunity heatmap.

INPUT:
  - project_name: str
  - target_locations: list[str]   e.g. ["New Cairo", "North Coast", "Sheikh Zayed"]
  - unit_types: list[str]         e.g. ["Studio", "2BR", "Villa"]

OUTPUT (MarketIntelligenceOutput):
  - location_demand        per-zone demand levels + key drivers
  - competitor_insights    top competitors with strengths/weaknesses/pricing
  - opportunity_heatmap    zone → opportunity score label
  - summary                narrative paragraph for the executive report
"""

from llm_client import run_llm
from models.schemas import MarketIntelligenceOutput


SYSTEM_PROMPT = """
You are a senior real estate market analyst specialising in Egyptian property markets.
You have deep knowledge of zone-level demand dynamics, competitor landscape, and
buyer sentiment across Cairo districts and North Coast developments.
Always respond with precise, data-grounded insights.
"""


def run(project_name: str, target_locations: list[str], unit_types: list[str]) -> MarketIntelligenceOutput:
    """
    Execute the Market Intelligence Agent.

    Args:
        project_name:      Name of the real estate project.
        target_locations:  Zones/cities to analyse.
        unit_types:        Unit types in the project portfolio.

    Returns:
        MarketIntelligenceOutput with demand analysis, competitor benchmarks,
        and an opportunity heatmap.
    """

    prompt = f"""
You are analysing the real estate market for project: "{project_name}".

Target Locations: {", ".join(target_locations)}
Unit Types in Portfolio: {", ".join(unit_types)}

Please provide:
1. Location demand analysis for each zone (demand level: High/Medium/Low, key demand drivers)
2. At least 2 competitor insights (competitor name, strengths, weaknesses, avg price per sqm in EGP)
3. An opportunity heatmap: for each zone, rate the investment opportunity as a label
   (e.g. "High Opportunity", "Emerging", "Saturated", "Niche")
4. A concise executive summary paragraph (3-4 sentences)

Base your analysis on realistic Egyptian real estate market conditions (2024-2025).
"""

    result: MarketIntelligenceOutput = run_llm(
        prompt=prompt,
        response_model=MarketIntelligenceOutput,
        system=SYSTEM_PROMPT,
    )
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        target_locations=["North Coast", "New Cairo", "Sheikh Zayed"],
        unit_types=["Studio", "2BR", "3BR", "Villa"],
    )

    print("\n📍 Market Intelligence Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
