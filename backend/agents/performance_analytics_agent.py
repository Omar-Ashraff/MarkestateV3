"""
agents/performance_analytics_agent.py
───────────────────────────────────────
Agent 8 — Performance Analytics Agent
Inspired by: plots & metrics (revenue, ROI, units sold, strategy efficiency)

PURPOSE:
  Generates the financial forecast and performance dashboard data.
  Produces a month-by-month revenue projection, overall ROI,
  and a strategy efficiency score — the data layer that feeds the
  executive dashboard and the downloadable PDF report.

INPUT:
  - project_name: str
  - total_budget_egp: float               total marketing budget
  - conversion_summary: str               (from Conversion Prediction Agent)
  - campaign_summary: str                 (from Campaign Planning Agent)
  - avg_unit_price_egp: float
  - total_units: int
  - duration_months: int                  forecast horizon (default 3 = ~12 weeks)

OUTPUT (PerformanceAnalyticsOutput):
  - monthly_forecast       MonthlyForecast per month
  - total_revenue_egp      sum of all units sold × avg price
  - total_units_sold
  - overall_roi_pct        (revenue - budget) / budget × 100
  - strategy_efficiency_score  0–10 composite score
  - executive_kpis         dict of key KPIs for the dashboard header
  - summary                executive paragraph
"""

from llm_client import run_llm
from models.schemas import PerformanceAnalyticsOutput


SYSTEM_PROMPT = """
You are a real estate financial analyst producing investment-grade forecasts.
Your projections are realistic, rooted in Egyptian market norms, and clearly
distinguish between conservative and optimistic scenarios.
All revenue figures are in EGP.
"""


def run(
    project_name: str,
    total_budget_egp: float,
    conversion_summary: str,
    campaign_summary: str,
    avg_unit_price_egp: float,
    total_units: int,
    duration_months: int = 3,
) -> PerformanceAnalyticsOutput:
    """
    Execute the Performance Analytics Agent.

    Args:
        project_name:        Project name.
        total_budget_egp:    Total marketing budget in EGP.
        conversion_summary:  Text summary from Conversion Prediction Agent.
        campaign_summary:    Text summary from Campaign Planning Agent.
        avg_unit_price_egp:  Average unit sale price in EGP.
        total_units:         Total units available.
        duration_months:     Forecast horizon in months.

    Returns:
        PerformanceAnalyticsOutput with financial forecast and KPI dashboard data.
    """

    prompt = f"""
Project: "{project_name}"
Total Marketing Budget: {total_budget_egp:,.0f} EGP
Average Unit Price: {avg_unit_price_egp:,.0f} EGP
Total Units: {total_units}
Forecast Horizon: {duration_months} months

Conversion & Funnel Context:
{conversion_summary}

Campaign Context:
{campaign_summary}

Generate a {duration_months}-month financial performance forecast:

For EACH month (1 to {duration_months}):
- units_sold: how many units are expected to sell this month
- revenue_egp: units_sold × {avg_unit_price_egp:,.0f}
- cumulative_roi_pct: (cumulative revenue - budget so far) / budget × 100

Also provide:
- total_revenue_egp: sum of all monthly revenues
- total_units_sold: sum of all monthly units
- overall_roi_pct: (total_revenue - total_budget) / total_budget × 100
- strategy_efficiency_score: 0–10 rating of how well the strategy is expected to perform
- executive_kpis: a dict of 5 key KPIs for the dashboard header card
  (e.g. {{"Cost per Lead (EGP)": "12,500", "Lead-to-Sale Rate": "8%", ...}})
- summary: 3-sentence executive paragraph

Ensure all numbers are internally consistent.
"""

    result: PerformanceAnalyticsOutput = run_llm(
        prompt=prompt,
        response_model=PerformanceAnalyticsOutput,
        system=SYSTEM_PROMPT,
    )
    return result


# ── Quick standalone test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    output = run(
        project_name="Seashore Residences",
        total_budget_egp=5_000_000,
        conversion_summary="Optimised scenario: 32 units sold, 16% conversion rate, 112M EGP revenue.",
        campaign_summary="8-week plan. Peak activity months 1–2. Events in month 3.",
        avg_unit_price_egp=3_500_000,
        total_units=200,
        duration_months=3,
    )

    print("\n📈 Performance Analytics Agent Output")
    print("=" * 60)
    print(json.dumps(output.model_dump(), indent=2, ensure_ascii=False))
