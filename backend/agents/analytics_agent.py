"""
Analytics Agent
---------------
Asks the LLM to project campaign KPIs: conversion rate, ROI,
revenue forecast, scenario comparison, and a narrative insight.
Prompt-only — no hardcoded math or fallback logic.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class AnalyticsAgent:

    def run(self, campaign_plan: dict, units: list[dict]) -> dict:
        # Basic portfolio facts to feed the prompt
        n_units     = len(units)
        total_value = sum(u.get("price", 0) for u in units)
        avg_price   = total_value / n_units if n_units else 0
        weeks       = campaign_plan.get("total_weeks", 8)
        locations   = list({u.get("location", "Cairo") for u in units})
        qualities   = list({u.get("quality", "Standard") for u in units})

        budget_breakdown = campaign_plan.get("budget_breakdown", {})
        n_priority_units = len(campaign_plan.get("priority_units", []))

        prompt = f"""You are a real estate marketing analytics expert for the Egyptian market.

PORTFOLIO SUMMARY:
  Total units      : {n_units}
  Total value      : EGP {total_value:,.0f}
  Average price    : EGP {avg_price:,.0f}
  Quality mix      : {", ".join(qualities)}
  Locations        : {", ".join(locations)}
  Campaign weeks   : {weeks}
  Priority units   : {n_priority_units}
  Budget channels  : {budget_breakdown}

Project realistic campaign KPIs for two scenarios:
  1. Baseline (manual marketing): ~4% conversion rate, ~35% ROI
  2. Optimised (AI-driven MARKESTATE): realistic AI-optimised rates for Egypt

Compute all numbers based on the portfolio above. Include a weekly cumulative
revenue forecast for both scenarios (slight S-curve for optimised).

Return ONLY a JSON object with this exact structure:
{{
  "units_analyzed"        : {n_units},
  "roi"                   : "projected ROI as percentage string",
  "conversion_rate"       : "projected conversion rate as percentage string",
  "revenue_forecast"      : "projected revenue as EGP string",
  "cpa"                   : "cost per acquisition as EGP string",
  "total_leads_projected" : <integer>,
  "total_sales_projected" : <integer>,
  "campaign_weeks"        : {weeks},
  "narrative"             : "2 concise sentences explaining the projected results for a non-technical real estate developer",

  "baseline": {{
    "label"           : "Baseline (Manual Marketing)",
    "units_sold"      : <integer based on 4% conversion>,
    "revenue"         : <integer in EGP>,
    "roi"             : 0.35,
    "cpa"             : <integer in EGP>,
    "conversion_rate" : 0.04,
    "leads"           : <integer>
  }},
  "optimised": {{
    "label"           : "Optimised (MARKESTATE AI)",
    "units_sold"      : <integer based on optimised conversion>,
    "revenue"         : <integer in EGP>,
    "roi"             : <float>,
    "cpa"             : <integer in EGP>,
    "conversion_rate" : <float>,
    "leads"           : <integer>
  }},

  "weekly_revenue_forecast": {{
    "weeks"     : [{", ".join(str(w) for w in range(1, weeks + 1))}],
    "baseline"  : [<{weeks} cumulative revenue integers>],
    "optimised" : [<{weeks} cumulative revenue integers, slight S-curve>]
  }},

  "lift_summary": {{
    "conversion_lift" : "+XX%",
    "roi_lift"        : "+XX%",
    "revenue_lift"    : "+XX%",
    "lead_volume"     : "N targeted leads"
  }}
}}

Use realistic numbers based on the portfolio data above.
The weekly arrays must have exactly {weeks} entries each.
All monetary values must be plain numbers (no strings) in the baseline/optimised/weekly objects.
No extra text — valid JSON only."""

        raw    = run_llm(prompt, max_tokens=2500)
        result = parse_json_from_llm(raw)

        # Ensure essential keys
        result.setdefault("units_analyzed",   n_units)
        result.setdefault("campaign_weeks",   weeks)
        return result
