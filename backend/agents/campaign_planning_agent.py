"""
agents/campaign_planning_agent.py
───────────────────────────────────
Agent 6 — Campaign Planning Agent
Inspired by: scenario logic (which units first, which persona, when, which channel)

PURPOSE:
  Translates the strategy into a concrete week-by-week execution roadmap.
  Decides the sequence of campaigns, persona-channel pairings, and
  priority ranking so the sales team knows exactly what to do each week.

INPUT:
  - project_name: str
  - duration_weeks: int               4, 8, or 12
  - strategy_summary: str             (from Strategy Optimization Agent)
  - persona_summary: str              (from Customer Persona Agent)
  - product_summary: str              (from Product Intelligence Agent)

OUTPUT (CampaignPlanningOutput):
  - duration_weeks
  - weekly_plan            WeekPlan per week (focus persona, channel, action, reach)
  - persona_channel_matrix persona → list of recommended channels
  - priority_ranking       ordered list of campaign priorities
  - summary                executive paragraph
"""

from llm_client import run_llm
from models.schemas import CampaignPlanningOutput


SYSTEM_PROMPT = """
You are a campaign planning specialist in Egyptian real estate marketing.
You build precise, sequenced execution plans that align media spend with
buyer journey stages. You prioritise quick wins while building long-term
brand equity.
"""


def run(
    project_name: str,
    duration_weeks: int,
    strategy_summary: str,
    persona_summary: str,
    product_summary: str,
) -> CampaignPlanningOutput:
    """
    Execute the Campaign Planning Agent.

    Args:
        project_name:      Project name.
        duration_weeks:    Campaign duration (4, 8, or 12 weeks).
        strategy_summary:  Text summary from Strategy Optimization Agent.
        persona_summary:   Text summary from Customer Persona Agent.
        product_summary:   Text summary from Product Intelligence Agent.

    Returns:
        CampaignPlanningOutput with a week-by-week execution plan.
    """

    prompt = f"""
Project: "{project_name}"
Campaign Duration: {duration_weeks} weeks

Strategy Context:
{strategy_summary}

Persona Context:
{persona_summary}

Product Context:
{product_summary}

Create a {duration_weeks}-week campaign execution plan:

For EACH week (week 1 to {duration_weeks}), provide:
- week: (int)
- focus_persona: which buyer persona is the primary target this week
- channel: the primary channel to activate
- action: one concrete action the marketing team should take (e.g. "Launch Instagram carousel ads featuring sea-view villas")
- expected_reach: realistic number of people reached this week

Also provide:
- persona_channel_matrix: for each persona, list 2–3 best channels
- priority_ranking: ordered list of top campaign priorities (most impactful first)
- summary: 3-sentence executive paragraph
"""

    result: CampaignPlanningOutput = run_llm(
        prompt=prompt,
        response_model=CampaignPlanningOutput,
        system=SYSTEM_PROMPT,
    )
    result.duration_weeks = duration_weeks
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        duration_weeks=8,
        strategy_summary="Balanced spend: 35% online ads, 20% broker commissions, 15% discounts. Key angle: sea-view lifestyle.",
        persona_summary="Young Professionals (Instagram, WhatsApp) and Investors (Email, Events) are primary.",
        product_summary="Sea-view 2BRs and Villas are hero units. Pricing at 38,000 EGP/sqm.",
    )

    print("\n📅 Campaign Planning Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
