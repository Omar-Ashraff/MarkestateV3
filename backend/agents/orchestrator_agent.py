"""
agents/orchestrator_agent.py
──────────────────────────────
Agent 1 — Orchestrator Agent (Central Brain)

PURPOSE:
  The master coordinator. Calls all 7 specialist agents in sequence,
  passes outputs between them as context, and assembles the final
  integrated FinalStrategyReport.

  This is the only file the end user (or the main.py entrypoint) calls.
  All routing logic, data plumbing, and coherence checks live here.

PIPELINE ORDER:
  1. Market Intelligence Agent    → market context
  2. Customer Persona Agent       → buyer personas
  3. Product Intelligence Agent   → unit scoring & pricing
  4. Strategy Optimization Agent  → channel allocation & messaging
  5. Campaign Planning Agent      → week-by-week execution plan
  6. Conversion Prediction Agent  → funnel model & scenarios
  7. Performance Analytics Agent  → revenue forecast & KPIs

OUTPUT (FinalStrategyReport):
  Full integrated report — see models/schemas.py for the schema.
"""

import json
from dataclasses import dataclass

from agents import campaign_planning_agent, conversion_prediction_agent, customer_persona_agent, market_research_agent_rag, performance_analytics_agent, product_intelligence_agent, strategy_optimization_agent
from models.schemas import FinalStrategyReport
from llm_client import run_llm
from pydantic import BaseModel

@dataclass
class ProjectInputs:
    """
    All user-supplied inputs needed to kick off the full pipeline.
    Pass an instance of this to `run()`.
    """
    project_name: str
    total_budget_egp: float
    target_locations: list[str]          # e.g. ["North Coast", "New Cairo"]
    unit_types: list[str]                # e.g. ["Studio", "2BR", "3BR", "Villa"]
    available_views: list[str]           # e.g. ["Sea View", "Garden View"]
    base_price_per_sqm_egp: float        # e.g. 35_000
    avg_unit_price_egp: float            # e.g. 3_500_000
    total_units: int                     # e.g. 200
    strategy_level: str = "Balanced"     # Conservative | Balanced | Aggressive
    campaign_duration_weeks: int = 8     # 4, 8, or 12
    forecast_months: int = 3


class TopRecommendations(BaseModel):
    recommendations: list[str]


def _summarise(obj) -> str:
    """Return the .summary field if present, else a compact JSON snippet."""
    if hasattr(obj, "summary"):
        return obj.summary
    return json.dumps(obj.model_dump(), ensure_ascii=False)[:500]


def run(inputs: ProjectInputs) -> FinalStrategyReport:
    """
    Execute the full 7-agent pipeline and return the integrated strategy report.

    Args:
        inputs: ProjectInputs dataclass with all user-supplied configuration.

    Returns:
        FinalStrategyReport — the complete, integrated marketing strategy.
    """

    print(f"\n🚀  Starting pipeline for: {inputs.project_name}")
    print("=" * 70)

    # ── Step 1: Market Intelligence ───────────────────────────────────────
    print("  [1/7] 📍 Market Intelligence Agent …")
    market = market_research_agent_rag.run(
        project_name=inputs.project_name,
        target_locations=inputs.target_locations,
        unit_types=inputs.unit_types,
    )
    
    # ── Step 2: Customer Personas ─────────────────────────────────────────
    print("  [2/7] 👥 Customer Persona Agent …")
    personas = customer_persona_agent.run(
        project_name=inputs.project_name,
        market_summary=market.market_output.summary,
        unit_types=inputs.unit_types,
        target_locations=inputs.target_locations,
    )

    # ── Step 3: Product Intelligence ──────────────────────────────────────
    print("  [3/7] 🏠 Product Intelligence Agent …")
    product = product_intelligence_agent.run(
        project_name=inputs.project_name,
        unit_types=inputs.unit_types,
        base_price_per_sqm_egp=inputs.base_price_per_sqm_egp,
        available_views=inputs.available_views,
        persona_summary=personas.summary,
    )

    # ── Step 4: Strategy Optimization ─────────────────────────────────────
    print("  [4/7] 📊 Strategy Optimization Agent …")
    strategy = strategy_optimization_agent.run(
        project_name=inputs.project_name,
        total_budget_egp=inputs.total_budget_egp,
        strategy_level=inputs.strategy_level,
        persona_summary=personas.summary,
        product_summary=product.summary,
        market_summary=market.market_output.summary,
    )

    # ── Step 5: Campaign Planning ──────────────────────────────────────────
    print("  [5/7] 📅 Campaign Planning Agent …")
    campaign = campaign_planning_agent.run(
        project_name=inputs.project_name,
        duration_weeks=inputs.campaign_duration_weeks,
        strategy_summary=strategy.summary,
        persona_summary=personas.summary,
        product_summary=product.summary,
    )

    # ── Step 6: Conversion Prediction ─────────────────────────────────────
    print("  [6/7] 🔮 Conversion Prediction Agent …")
    conversion = conversion_prediction_agent.run(
        project_name=inputs.project_name,
        total_units=inputs.total_units,
        campaign_summary=campaign.summary,
        persona_summary=personas.summary,
        strategy_summary=strategy.summary,
        avg_unit_price_egp=inputs.avg_unit_price_egp,
    )

    # ── Step 7: Performance Analytics ─────────────────────────────────────
    print("  [7/7] 📈 Performance Analytics Agent …")
    analytics = performance_analytics_agent.run(
        project_name=inputs.project_name,
        total_budget_egp=inputs.total_budget_egp,
        conversion_summary=conversion.summary,
        campaign_summary=campaign.summary,
        avg_unit_price_egp=inputs.avg_unit_price_egp,
        total_units=inputs.total_units,
        duration_months=inputs.forecast_months,
    )

    # ── Final integration: top recommendations ─────────────────────────────
    print("  [✓] 🧠 Orchestrator synthesising final recommendations …")
    rec_prompt = f"""
Based on the following AI-generated marketing analysis for "{inputs.project_name}":

Market: {market.market_output.summary}
Personas: {personas.summary}
Product: {product.summary}
Strategy: {strategy.summary}
Campaign: {campaign.summary}
Conversion: {conversion.summary}
Analytics: {analytics.summary}

List the top 5 strategic recommendations the developer/sales team should act on immediately.
Be specific and actionable.
"""
    recs = run_llm(rec_prompt, TopRecommendations)

    report = FinalStrategyReport(
        project_name=inputs.project_name,
        executive_summary=(
            f"{market.market_output.summary} "
            f"{personas.summary} "
            f"{analytics.summary}"
        ),
        market_intelligence=market.market_output,
        customer_personas=personas,
        product_intelligence=product,
        strategy_optimization=strategy,
        campaign_plan=campaign,
        conversion_prediction=conversion,
        performance_analytics=analytics,
        top_recommendations=recs.recommendations,
    )

    print("\n✅  Pipeline complete!")
    return report

if __name__ == "__main__":
    import json

    inputs = ProjectInputs(
        project_name="Seashore Residences Phase 2",
        total_budget_egp=5_000_000,
        target_locations=["North Coast", "New Cairo", "Sheikh Zayed"],
        unit_types=["Studio", "1BR", "2BR", "3BR", "Villa"],
        available_views=["Sea View", "Garden View", "City View"],
        base_price_per_sqm_egp=35_000,
        avg_unit_price_egp=3_500_000,
        total_units=200,
        strategy_level="Balanced",
        campaign_duration_weeks=8,
        forecast_months=3,
    )

    report = run(inputs)
    print("\n👥 Final Report Executive Summary:")
    print(report.executive_summary)