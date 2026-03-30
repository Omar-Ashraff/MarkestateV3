"""
agents/customer_persona_agent.py
──────────────────────────────────
Agent 3 — Customer Persona Agent
Inspired by: customer awareness states (Unaware → Aware → Considering → Hot Lead)

PURPOSE:
  Uses LLM reasoning to generate buyer personas for each unit cluster.
  Each persona maps to: budget range, motivations, preferred channels,
  awareness stage, and conversion probability.
  Outputs a scoring matrix to prioritise which personas to target first.

INPUT:
  - project_name: str
  - market_summary: str           (from Market Intelligence Agent)
  - unit_types: list[str]
  - target_locations: list[str]

OUTPUT (CustomerPersonaOutput):
  - personas              list of Persona objects (name, age, budget, channels, …)
  - scoring_matrix        persona name → attractiveness score (0–10)
  - summary               narrative paragraph
"""

from llm_client import run_llm
from models.schemas import CustomerPersonaOutput


SYSTEM_PROMPT = """
You are a buyer behaviour specialist with expertise in Egyptian real estate.
You segment buyers by psychological state, lifestyle aspirations, and financial capacity.
You understand the spectrum from unaware prospects to hot leads ready to convert.
"""


def run(
    project_name: str,
    market_summary: str,
    unit_types: list[str],
    target_locations: list[str],
) -> CustomerPersonaOutput:
    """
    Execute the Customer Persona Agent.

    Args:
        project_name:      Project name.
        market_summary:    Plain-text summary from the Market Intelligence Agent.
        unit_types:        Available unit types to match personas against.
        target_locations:  Target zones to factor into persona geographics.

    Returns:
        CustomerPersonaOutput with rich persona definitions and a scoring matrix.
    """

    prompt = f"""
Project: "{project_name}"
Locations: {", ".join(target_locations)}
Unit Types: {", ".join(unit_types)}

Market Context:
{market_summary}

Generate 4 distinct buyer personas for this project. For each persona provide:
- name (e.g. "Young Professionals", "Growing Families", "Investors", "Luxury Buyers")
- age_range
- budget_range_egp (realistic Egyptian purchasing power, 2024-2025)
- motivations (3–5 bullet points)
- preferred_channels (e.g. Instagram, WhatsApp, Real Estate portals, Referral)
- awareness_stage: one of [Unaware, Aware, Interested, Considering, Hot Lead]
- conversion_probability: float between 0 and 1

Also produce a scoring_matrix: a dict mapping each persona name to a float score 0–10
indicating overall marketing priority.

Write a 3-sentence summary for the executive report.
"""

    result: CustomerPersonaOutput = run_llm(
        prompt=prompt,
        response_model=CustomerPersonaOutput,
        system=SYSTEM_PROMPT,
    )
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        market_summary="High demand in North Coast driven by lifestyle buyers. New Cairo is competitive with strong investor interest.",
        unit_types=["Studio", "2BR", "3BR", "Villa"],
        target_locations=["North Coast", "New Cairo"],
    )

    print("\n👥 Customer Persona Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
