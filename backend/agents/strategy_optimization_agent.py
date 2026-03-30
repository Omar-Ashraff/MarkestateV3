"""
agents/strategy_optimization_agent.py
───────────────────────────────────────
Agent 5 — Strategy Optimization Agent
Inspired by: marketing sliders (online ads, email, billboards, discounts, cashback, commission)

PURPOSE:
  Determines the optimal budget allocation across all marketing channels
  and defines the messaging angles per persona.
  Acts like a "strategy dial" — moves budget between channels based on
  persona preferences, zone characteristics, and the project's price positioning.

INPUT:
  - project_name: str
  - total_budget_egp: float
  - strategy_level: str              "Conservative" | "Balanced" | "Aggressive"
  - persona_summary: str             (from Customer Persona Agent)
  - product_summary: str             (from Product Intelligence Agent)
  - market_summary: str              (from Market Intelligence Agent)

OUTPUT (StrategyOptimizationOutput):
  - channel_allocations      list of ChannelAllocation (channel, budget_pct, rationale)
  - total_budget_egp         echoed for downstream agents
  - recommended_strategy_level
  - key_messaging_angles     3–5 messaging hooks
  - summary                  executive paragraph
"""

from llm_client import run_llm
from models.schemas import StrategyOptimizationOutput


SYSTEM_PROMPT = """
You are a senior marketing strategist specialising in Egyptian real estate.
You optimise media mix and messaging to maximise lead quality and conversion
within a given budget. You think in terms of CPL (cost per lead), channel ROI,
and persona-channel fit.
"""

CHANNELS = [
    "Online Ads (Meta/Google)",
    "Email Campaigns",
    "Billboards / OOH",
    "Discounts & Offers",
    "Cashback Promotions",
    "Sales Commission (Broker Network)",
    "WhatsApp/SMS Campaigns",
    "Events & Site Visits",
]


def run(
    project_name: str,
    total_budget_egp: float,
    strategy_level: str,
    persona_summary: str,
    product_summary: str,
    market_summary: str,
) -> StrategyOptimizationOutput:
    """
    Execute the Strategy Optimization Agent.

    Args:
        project_name:       Project name.
        total_budget_egp:   Total marketing budget in EGP.
        strategy_level:     Conservative / Balanced / Aggressive.
        persona_summary:    Text summary from Customer Persona Agent.
        product_summary:    Text summary from Product Intelligence Agent.
        market_summary:     Text summary from Market Intelligence Agent.

    Returns:
        StrategyOptimizationOutput with channel allocation plan and messaging angles.
    """

    prompt = f"""
Project: "{project_name}"
Total Marketing Budget: {total_budget_egp:,.0f} EGP
Strategy Level: {strategy_level}

Available Channels: {", ".join(CHANNELS)}

Market Intelligence Context:
{market_summary}

Persona Context:
{persona_summary}

Product Context:
{product_summary}

1. Allocate the budget across the channels above. budget_pct values must sum to 100.
   For each channel, provide a concise rationale (1–2 sentences).

2. Confirm or adjust the strategy_level based on the context.

3. List 3–5 key messaging angles (emotional/rational hooks) that will resonate
   with the primary buyer personas.

4. Write a 3-sentence executive summary of the recommended strategy.
"""

    result: StrategyOptimizationOutput = run_llm(
        prompt=prompt,
        response_model=StrategyOptimizationOutput,
        system=SYSTEM_PROMPT,
    )
    # Ensure total_budget_egp is propagated
    result.total_budget_egp = total_budget_egp
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        total_budget_egp=5_000_000,
        strategy_level="Balanced",
        persona_summary="Young Professionals and Investors dominate. Sea-view units are the hero product.",
        product_summary="Sea-view villas and 2BRs are top sellers. 15% view premium justified.",
        market_summary="North Coast is high opportunity. Competition is active but differentiation is possible.",
    )

    print("\n📊 Strategy Optimization Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
