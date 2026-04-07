"""
Campaign Agent
--------------
Builds a week-by-week marketing campaign plan using a single LLM prompt.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class CampaignAgent:

    def run(self, strategies: list[dict], units: list[dict], weeks: int = 8) -> dict:
        # Prepare context for the prompt
        persona_names = list({s.get("persona_name", "") for s in strategies})

        strategy_lines = "\n".join(
            f"  - {s.get('persona_name','?')}: channels={', '.join(s.get('channels', []))}, "
            f"CTA=\"{s.get('cta','')}\""
            for s in strategies
        )

        budget_lines = "\n".join(
            f"  - {s.get('persona_name','?')}: {s.get('budget_allocation', {})}"
            for s in strategies
        )

        unit_lines = "\n".join(
            f"  - {u.get('unit_id','?')}: {u.get('project_name','?')} | "
            f"{u.get('location','?')} | EGP {u.get('price',0):,.0f} | "
            f"{u.get('quality','?')} | {u.get('view','?')} view | "
            f"discount {u.get('discount',0)}% | delivery {u.get('delivery_year',2026)}"
            for u in units[:40]  # cap for token limits
        )

        half = weeks // 2

        prompt = f"""You are a real estate campaign strategist creating a {weeks}-week campaign.

PERSONAS TO TARGET: {", ".join(persona_names)}

STRATEGIES:
{strategy_lines}

BUDGET ALLOCATIONS:
{budget_lines}

AVAILABLE UNITS:
{unit_lines}

Build a {weeks}-week plan. Score each unit's marketing priority from 0.00 to 1.00
(high = most marketable / easiest to sell). Consider quality, view, price, delivery, discount.

Return ONLY a JSON object:
{{
  "phase_structure": {{
    "phase_1": "Weeks 1-2: theme and goal in Egyptian style",
    "phase_2": "Weeks 3-{half}: theme and goal in Egyptian style",
    "phase_3": "Weeks {half+1}-{weeks}: theme and goal in Egyptian style"
  }},
  "weekly_schedule": [
    {{
      "week"              : <week number>,
      "theme"             : "Week theme in Egyptian style (3-5 words)",
      "persona_focus"     : "Persona name from the list above",
      "unit_ids"          : ["actual unit IDs from the data above"],
      "channels"          : ["channels from persona's strategy"],
      "action"            : "Specific campaign action in Egyptian style (1 sentence)",
      "content_type"      : "Content format in Egyptian style",
      "budget_percentage" : <integer>
    }}
  ],
  "priority_units": [
    {{
      "unit_id"        : "actual unit ID",
      "project"        : "actual project name",
      "priority_score" : <float 0.00-1.00>,
      "reason"         : "Why this unit is prioritised, in Egyptian style"
    }}
  ],
  "budget_breakdown": <averaged allocation across all persona strategies as channel:percentage object>
}}

Include exactly {weeks} entries in weekly_schedule.
Include top 8 units in priority_units using real unit IDs from the data above.
budget_percentage values must sum to ~100.
Budget_breakdown should reflect the averaged allocation from the persona strategies above.
No extra text — valid JSON only."""

        raw = run_llm(prompt, max_tokens=2500)
        plan = parse_json_from_llm(raw)

        # Ensure top-level keys exist
        plan.setdefault("duration_weeks", weeks)
        plan.setdefault("total_weeks", weeks)
        plan.setdefault("total_units", len(units))
        return plan
