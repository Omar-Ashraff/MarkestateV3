"""
Campaign Agent
--------------
Builds a week-by-week marketing campaign plan.
  1. Asks the LLM to rank all units by marketing priority.
  2. Asks the LLM to produce a structured weekly schedule.
Both steps fall back to simple rule-based logic if the LLM is unavailable.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class CampaignAgent:

    def run(self, strategies: list[dict], units: list[dict], weeks: int = 8) -> dict:
        # Step 1 – rank units by how marketable they are
        ranked_units = self._rank_units(units)

        # Step 2 – average the budget split across all persona strategies
        budget = self._average_budget(strategies)

        # Step 3 – ask the LLM to build the weekly schedule
        persona_names = list({s.get("persona_name", "") for s in strategies})
        try:
            plan = self._llm_plan(strategies, ranked_units, weeks, budget, persona_names)
        except Exception:
            plan = self._fallback_plan(strategies, ranked_units, weeks, budget, persona_names)

        # Always ensure these top-level keys exist
        plan.setdefault("duration_weeks",   weeks)
        plan.setdefault("total_weeks",      weeks)
        plan.setdefault("total_units",      len(units))
        plan.setdefault("budget_breakdown", budget)
        return plan

    # ── LLM: weekly schedule ─────────────────────────────────────────────────

    def _llm_plan(self, strategies, ranked_units, weeks, budget, persona_names) -> dict:
        strategy_lines = "\n".join(
            f"  - {s.get('persona_name','?')}: channels={', '.join(s.get('channels', []))}, "
            f"CTA=\"{s.get('cta','')}\"" for s in strategies
        )
        top10 = "\n".join(
            f"  - {u.get('unit_id','?')}: {u.get('project_name','?')} | "
            f"{u.get('location','?')} | EGP {u.get('price',0):,.0f} | "
            f"{u.get('quality','?')} | {u.get('view','?')} view"
            for u in ranked_units[:10]
        )
        half = weeks // 2

        prompt = f"""You are a real estate campaign strategist creating a {weeks}-week campaign.

PERSONAS TO TARGET: {", ".join(persona_names)}

STRATEGIES:
{strategy_lines}

TOP PRIORITY UNITS (most marketable first):
{top10}

Build a {weeks}-week plan. Return ONLY a JSON object:
{{
  "phase_structure": {{
    "phase_1": "Weeks 1-2: theme and goal",
    "phase_2": "Weeks 3-{half}: theme and goal",
    "phase_3": "Weeks {half+1}-{weeks}: theme and goal"
  }},
  "weekly_schedule": [
    {{
      "week"              : 1,
      "theme"             : "Week theme (3-5 words)",
      "persona_focus"     : "One persona name",
      "unit_ids"          : ["U001", "U002"],
      "channels"          : ["Instagram", "Facebook"],
      "action"            : "Specific campaign action (1 sentence)",
      "content_type"      : "Content format",
      "budget_percentage" : 13
    }}
  ],
  "priority_units": [
    {{
      "unit_id"        : "U001",
      "project"        : "Project Name",
      "priority_score" : 0.92,
      "reason"         : "Why this unit is prioritised"
    }}
  ],
  "budget_breakdown": {budget}
}}

Include exactly {weeks} entries in weekly_schedule.
Include top 8 units in priority_units.
budget_percentage values must sum to ~100.
No extra text — valid JSON only."""

        raw  = run_llm(prompt, max_tokens=2500)
        plan = parse_json_from_llm(raw)

        # If the LLM omitted priority_units, inject the scored list we already have
        if not plan.get("priority_units"):
            plan["priority_units"] = [
                {
                    "unit_id":        u.get("unit_id", ""),
                    "project":        u.get("project_name", ""),
                    "priority_score": u.get("priority_score", 0.5),
                    "reason":         u.get("priority_reason") or
                                      f"{u.get('quality','')} quality, {u.get('view','')} view",
                }
                for u in ranked_units[:8]
            ]
        return plan

    # ── LLM: unit ranking ────────────────────────────────────────────────────

    def _rank_units(self, units: list[dict]) -> list[dict]:
        """Ask the LLM to rank units by marketing priority; fall back to a simple formula."""
        try:
            return self._llm_rank_units(units)
        except Exception:
            return self._fallback_rank_units(units)

    def _llm_rank_units(self, units: list[dict]) -> list[dict]:
        if not units:
            return []

        lines = "\n".join(
            f"{u.get('unit_id','?')}: {u.get('quality','?')} quality, "
            f"{u.get('view','?')} view, EGP {u.get('price',0):,.0f}, "
            f"{u.get('location','?')}, delivery {u.get('delivery_year',2026)}, "
            f"discount {u.get('discount',0)}%"
            for u in units[:40]  # cap at 40 to stay within token limits
        )

        prompt = f"""You are a real estate marketing expert.
Score each unit's marketing priority from 0.00 to 1.00.
High score = most marketable / easiest to sell now.
Consider: quality, view, price attractiveness, delivery urgency, and discount.

UNITS:
{lines}

Return ONLY a JSON array — one entry per unit in the same order:
[
  {{"unit_id": "...", "priority_score": 0.XX, "reason": "brief reason (8 words max)"}},
  ...
]
No extra text."""

        raw    = run_llm(prompt, max_tokens=1200)
        scored = parse_json_from_llm(raw)

        # Merge LLM scores back into the original unit dicts
        score_map = {s["unit_id"]: s for s in scored if isinstance(s, dict)}
        result = []
        for u in units:
            uid  = u.get("unit_id", "")
            info = score_map.get(uid, {})
            result.append({
                **u,
                "priority_score":  round(float(info.get("priority_score", 0.5)), 3),
                "priority_reason": info.get("reason", ""),
            })
        return sorted(result, key=lambda x: x["priority_score"], reverse=True)

    @staticmethod
    def _fallback_rank_units(units: list[dict]) -> list[dict]:
        """Simple heuristic used when the LLM is unavailable."""
        quality_score = {"Basic": 1, "Standard": 2, "Premium": 3, "Luxury": 4, "Ultra-Luxury": 5}
        view_score    = {"City": 1, "Garden": 2, "Sea": 3}

        scored = []
        for u in units:
            score = (
                (u.get("discount", 0) / 20)                                     * 0.30 +
                (quality_score.get(u.get("quality", "Standard"), 2) / 5)         * 0.30 +
                (view_score.get(u.get("view", "City"), 1) / 3)                   * 0.25 +
                max(0, 1 - (u.get("delivery_year", 2026) - 2025) / 3)            * 0.15
            )
            scored.append({**u, "priority_score": round(score, 3)})
        return sorted(scored, key=lambda x: x["priority_score"], reverse=True)

    # ── helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _average_budget(strategies: list[dict]) -> dict:
        """Average the budget allocation across all persona strategies."""
        if not strategies:
            return {"Instagram": 35, "Facebook": 30, "Google Ads": 25, "WhatsApp/Email": 10}
        totals: dict[str, float] = {}
        for s in strategies:
            for channel, pct in s.get("budget_allocation", {}).items():
                totals[channel] = totals.get(channel, 0) + pct
        n = len(strategies)
        return {ch: round(v / n) for ch, v in totals.items()}

    # ── Fallback: rule-based schedule ─────────────────────────────────────────

    @staticmethod
    def _fallback_plan(strategies, ranked_units, weeks, budget, persona_names) -> dict:
        themes = [
            "Launch & Brand Awareness", "Lead Generation Blitz",
            "Deep-Dive Content",        "Conversion Acceleration",
            "Retargeting Wave",         "Offer & Incentive Push",
            "Community & Social Proof", "Closing & Final Call",
        ]
        top_unit_ids = [u.get("unit_id", "") for u in ranked_units[:3]]
        schedule = []
        for w in range(1, weeks + 1):
            theme   = themes[(w - 1) % len(themes)]
            persona = persona_names[(w - 1) % len(persona_names)] if persona_names else "All Buyers"
            schedule.append({
                "week"              : w,
                "theme"             : theme,
                "persona_focus"     : persona,
                "unit_ids"          : top_unit_ids,
                "channels"          : ["Instagram", "Facebook"],
                "action"            : f"Week {w}: {theme} targeting {persona}.",
                "content_type"      : "Video + Carousel",
                "budget_percentage" : round(100 / weeks),
            })

        half = weeks // 2
        return {
            "phase_structure": {
                "phase_1": f"Weeks 1-2: Launch awareness and generate first leads",
                "phase_2": f"Weeks 3-{half}: Lead nurture and channel optimisation",
                "phase_3": f"Weeks {half + 1}-{weeks}: Conversion push and closing",
            },
            "weekly_schedule": schedule,
            "priority_units": [
                {
                    "unit_id":        u.get("unit_id", ""),
                    "project":        u.get("project_name", ""),
                    "priority_score": u.get("priority_score", 0.5),
                    "reason":         f"{u.get('quality','')} quality | {u.get('view','')} view",
                }
                for u in ranked_units[:8]
            ],
            "budget_breakdown": budget,
        }
