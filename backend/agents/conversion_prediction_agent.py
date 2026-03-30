"""
agents/conversion_prediction_agent.py
───────────────────────────────────────
Agent 7 — Conversion Prediction Agent
Inspired by: probabilistic purchase logic (awareness → conversion funnel)

PURPOSE:
  Models the buyer journey funnel from Unaware to Converted.
  Compares a Baseline scenario (no optimised strategy) vs Optimised scenario
  (with AI-driven strategy) to quantify the uplift.
  Also provides sensitivity notes — which factors most affect conversion.

INPUT:
  - project_name: str
  - total_units: int                    total units in the project
  - campaign_summary: str               (from Campaign Planning Agent)
  - persona_summary: str                (from Customer Persona Agent)
  - strategy_summary: str               (from Strategy Optimization Agent)
  - avg_unit_price_egp: float           average unit selling price

OUTPUT (ConversionPredictionOutput):
  - funnel              FunnelStage list (Unaware → Aware → … → Converted)
  - scenarios           Baseline vs Optimised ScenarioComparison
  - sensitivity_notes   which levers move the needle most
  - summary             executive paragraph
"""

from llm_client import run_llm
from models.schemas import ConversionPredictionOutput


SYSTEM_PROMPT = """
You are a data-driven conversion analyst specialising in real estate sales funnels.
You model buyer journeys probabilistically and quantify the revenue impact of
different marketing strategies. Your estimates are grounded in realistic
Egyptian real estate market conversion benchmarks.
"""


def run(
    project_name: str,
    total_units: int,
    campaign_summary: str,
    persona_summary: str,
    strategy_summary: str,
    avg_unit_price_egp: float,
) -> ConversionPredictionOutput:
    """
    Execute the Conversion Prediction Agent.

    Args:
        project_name:        Project name.
        total_units:         Total units available for sale.
        campaign_summary:    Text summary from Campaign Planning Agent.
        persona_summary:     Text summary from Customer Persona Agent.
        strategy_summary:    Text summary from Strategy Optimization Agent.
        avg_unit_price_egp:  Average unit price in EGP.

    Returns:
        ConversionPredictionOutput with funnel model and scenario comparison.
    """

    prompt = f"""
Project: "{project_name}"
Total Units Available: {total_units}
Average Unit Price: {avg_unit_price_egp:,.0f} EGP

Campaign Context:
{campaign_summary}

Persona Context:
{persona_summary}

Strategy Context:
{strategy_summary}

1. Model the conversion funnel with these 5 stages:
   Unaware → Aware → Interested → Considering → Converted
   For each stage provide:
   - count (how many people out of total leads reached)
   - drop_off_pct (% who don't advance to the next stage)

2. Compare two scenarios, both using the total_units and avg_unit_price above:
   BASELINE: No AI strategy, standard marketing effort
   OPTIMISED: AI-driven strategy as described in the context

   For each scenario provide:
   - expected_conversions (units sold)
   - conversion_rate_pct
   - revenue_egp (units sold × avg price)

3. List 3–5 sensitivity_notes: which factors most affect conversion probability.

4. Write a 3-sentence executive summary comparing the two scenarios.
"""

    result: ConversionPredictionOutput = run_llm(
        prompt=prompt,
        response_model=ConversionPredictionOutput,
        system=SYSTEM_PROMPT,
    )
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        total_units=200,
        campaign_summary="8-week plan targeting Young Professionals (Instagram) and Investors (Email/Events).",
        persona_summary="4 personas identified. Young Professionals have highest conversion probability (0.32).",
        strategy_summary="Balanced: 35% online ads, 20% broker commissions. Messaging: sea-view lifestyle.",
        avg_unit_price_egp=3_500_000,
    )

    print("\n🔮 Conversion Prediction Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
