"""
agents/product_intelligence_agent.py
──────────────────────────────────────
Agent 4 — Product Intelligence Agent
Inspired by: unit characteristics (price, area, bedrooms, delivery, payment, view)

PURPOSE:
  Scores each unit type on attractiveness and derives pricing intelligence.
  Quantifies view premiums (Sea > Garden > City), discount sensitivity,
  and recommended pricing for maximum absorption rate.

INPUT:
  - project_name: str
  - unit_types: list[str]
  - base_price_per_sqm_egp: float    average starting price
  - available_views: list[str]       e.g. ["Sea View", "Garden View", "City View"]
  - persona_summary: str             (from Customer Persona Agent)

OUTPUT (ProductIntelligenceOutput):
  - unit_scores              attractiveness score + pricing per unit type
  - optimal_pricing_strategy  narrative recommendation
  - top_selling_units         ranked list
  - summary                   paragraph for executive report
"""

from llm_client import run_llm
from models.schemas import ProductIntelligenceOutput


SYSTEM_PROMPT = """
You are a real estate product pricing and portfolio analyst.
You specialise in Egyptian real estate markets and understand how unit specs,
views, and payment plans drive absorption rates and buyer decisions.
Provide concrete, actionable pricing intelligence.
"""


def run(
    project_name: str,
    unit_types: list[str],
    base_price_per_sqm_egp: float,
    available_views: list[str],
    persona_summary: str,
) -> ProductIntelligenceOutput:
    """
    Execute the Product Intelligence Agent.

    Args:
        project_name:           Project name.
        unit_types:             List of unit types in the project.
        base_price_per_sqm_egp: Starting price per sqm in EGP.
        available_views:        Views available (Sea View, Garden View, City View).
        persona_summary:        Summary text from the Customer Persona Agent.

    Returns:
        ProductIntelligenceOutput with scored units, pricing strategy, and top picks.
    """

    prompt = f"""
Project: "{project_name}"
Unit Types: {", ".join(unit_types)}
Base Price per sqm: {base_price_per_sqm_egp:,.0f} EGP
Available Views: {", ".join(available_views)}

Buyer Persona Context:
{persona_summary}

For each unit type, provide:
- attractiveness_score (0–10): how desirable is this unit to the target market?
- view_premium_pct: the percentage price uplift for the best available view vs baseline
- recommended_price_egp: optimal listing price for a typical unit of this type
- discount_sensitivity: High / Medium / Low (how much buyers respond to discounts)

Then provide:
- optimal_pricing_strategy: a 2–3 sentence narrative
- top_selling_units: ranked list (most likely to sell first)
- summary: 3-sentence executive paragraph
"""

    result: ProductIntelligenceOutput = run_llm(
        prompt=prompt,
        response_model=ProductIntelligenceOutput,
        system=SYSTEM_PROMPT,
    )
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        unit_types=["Studio", "2BR", "3BR", "Villa"],
        base_price_per_sqm_egp=35_000,
        available_views=["Sea View", "Garden View", "City View"],
        persona_summary="Primary buyers are Young Professionals and Investors seeking sea-view units.",
    )

    print("\n🏠 Product Intelligence Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
