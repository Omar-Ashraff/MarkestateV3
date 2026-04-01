"""
Campaign Agent
--------------
Builds a week-by-week marketing campaign plan.
  1. Scores and ranks all units by marketing priority.
  2. Aggregates budget allocation from all strategies.
  3. Calls LLM to produce a structured weekly schedule.
Falls back to a rule-based schedule if LLM is unavailable.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class CampaignAgent:

    _QUALITY_SCORE = {"Basic": 1, "Standard": 2, "Premium": 3, "Luxury": 4, "Ultra-Luxury": 5}
    _VIEW_SCORE    = {"City": 1, "Garden": 2, "Sea": 3}

    def run(self, strategies: list[dict], units: list[dict], weeks: int = 8) -> dict:
        priority_units   = self._rank_units(units)
        budget_breakdown = self._agg_budget(strategies)
        persona_names    = list({s.get("persona_name", "") for s in strategies})

        try:
            plan = self._llm_plan(strategies, priority_units, weeks, budget_breakdown, persona_names)
        except Exception:
            plan = self._fallback_plan(strategies, priority_units, weeks, budget_breakdown, persona_names)

        # Always guarantee these top-level keys
        plan.setdefault("duration_weeks",  weeks)
        plan.setdefault("total_weeks",     weeks)
        plan.setdefault("total_units",     len(units))
        plan.setdefault("budget_breakdown", budget_breakdown)
        return plan

    # ─────────────────────────────────────────────────────────────────────────
    # LLM path
    # ─────────────────────────────────────────────────────────────────────────

    def _llm_plan(
        self,
        strategies:      list[dict],
        priority_units:  list[dict],
        weeks:           int,
        budget:          dict,
        persona_names:   list[str],
    ) -> dict:

        strat_lines = "\n".join(
            f"  - {s.get('persona_name','?')}: channels={', '.join(s.get('channels', []))}, "
            f"CTA=\"{s.get('cta','')}\"" for s in strategies
        )
        top10 = "\n".join(
            f"  - {u.get('unit_id','?')}: {u.get('project_name','?')} | "
            f"{u.get('location','?')} | EGP {u.get('price',0):,.0f} | "
            f"{u.get('quality','?')} | {u.get('view','?')} view"
            for u in priority_units[:10]
        )

        half = weeks // 2
        prompt = f"""You are a real estate campaign strategist creating a {weeks}-week campaign plan.

PERSONAS TO TARGET: {", ".join(persona_names)}

STRATEGY SUMMARY:
{strat_lines}

TOP PRIORITY UNITS (by marketing score):
{top10}

Create a {weeks}-week plan. Return ONLY a JSON object:
{{
  "phase_structure": {{
    "phase_1": "Weeks 1-2: theme and goal",
    "phase_2": "Weeks 3-{half}: theme and goal",
    "phase_3": "Weeks {half+1}-{weeks}: theme and goal"
  }},
  "weekly_schedule": [
    {{
      "week": 1,
      "theme": "Week theme (3-5 words)",
      "persona_focus": "One persona name",
      "unit_ids": ["U001", "U002"],
      "channels": ["Instagram", "Facebook"],
      "action": "Specific campaign action (1 sentence)",
      "content_type": "Content format",
      "budget_percentage": 13
    }}
  ],
  "priority_units": [
    {{
      "unit_id": "U001",
      "project": "Project Name",
      "priority_score": 0.92,
      "reason": "Why this unit is prioritised"
    }}
  ],
  "budget_breakdown": {budget}
}}

Include exactly {weeks} entries in weekly_schedule.
Include top 8 priority units.
budget_percentage values must sum to ~100.
No extra text — valid JSON only."""

        raw  = run_llm(prompt, max_tokens=2500)
        plan = parse_json_from_llm(raw)

        # Inject the scored priority list if LLM omitted it
        if not plan.get("priority_units"):
            plan["priority_units"] = [
                {
                    "unit_id":        u.get("unit_id", ""),
                    "project":        u.get("project_name", ""),
                    "priority_score": u.get("priority_score", 0.5),
                    "reason":         f"{u.get('quality','')} quality, {u.get('view','')} view",
                }
                for u in priority_units[:8]
            ]
        return plan

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _rank_units(self, units: list[dict]) -> list[dict]:
        """Score each unit and sort highest-priority first."""
        scored = []
        for u in units:
            disc      = u.get("discount", 0) / 20.0              # 0-1
            qual_s    = self._QUALITY_SCORE.get(u.get("quality", "Standard"), 2) / 5.0
            view_s    = self._VIEW_SCORE.get(u.get("view", "City"), 1) / 3.0
            urgency   = max(0.0, 1.0 - (u.get("delivery_year", 2026) - 2025) / 3.0)
            score     = disc * 0.30 + qual_s * 0.30 + view_s * 0.25 + urgency * 0.15
            scored.append({**u, "priority_score": round(score, 3)})
        return sorted(scored, key=lambda x: x["priority_score"], reverse=True)

    @staticmethod
    def _agg_budget(strategies: list[dict]) -> dict:
        if not strategies:
            return {"Instagram": 35, "Facebook": 30, "Google Ads": 25, "WhatsApp/Email": 10}
        totals: dict[str, float] = {}
        for s in strategies:
            for ch, pct in s.get("budget_allocation", {}).items():
                totals[ch] = totals.get(ch, 0) + pct
        n = len(strategies)
        return {ch: round(v / n) for ch, v in totals.items()}

    # ─────────────────────────────────────────────────────────────────────────
    # Rule-based fallback
    # ─────────────────────────────────────────────────────────────────────────

    def _fallback_plan(
        self,
        strategies:     list[dict],
        priority_units: list[dict],
        weeks:          int,
        budget:         dict,
        persona_names:  list[str],
    ) -> dict:
        _THEMES = [
            "Launch & Brand Awareness", "Lead Generation Blitz",
            "Deep-Dive Content", "Conversion Acceleration",
            "Retargeting Wave", "Offer & Incentive Push",
            "Community & Social Proof", "Closing & Final Call",
        ]
        schedule = []
        pct_per_week = round(100 / weeks)

        for w in range(1, weeks + 1):
            persona = persona_names[(w - 1) % len(persona_names)] if persona_names else "All Buyers"
            top_ids = [u.get("unit_id", "") for u in priority_units[:3]]
            schedule.append({
                "week":            w,
                "theme":           _THEMES[(w - 1) % len(_THEMES)],
                "persona_focus":   persona,
                "unit_ids":        top_ids,
                "channels":        ["Instagram", "Facebook"],
                "action":          f"Week {w}: {_THEMES[(w-1)%len(_THEMES)]} targeting {persona}.",
                "content_type":    "Video + Carousel",
                "budget_percentage": pct_per_week,
            })

        half  = weeks // 2
        return {
            "phase_structure": {
                "phase_1": f"Weeks 1-2: Launch awareness and generate first leads",
                "phase_2": f"Weeks 3-{half}: Lead nurture and channel optimisation",
                "phase_3": f"Weeks {half+1}-{weeks}: Conversion push and closing",
            },
            "weekly_schedule": schedule,
            "priority_units": [
                {
                    "unit_id":        u.get("unit_id", ""),
                    "project":        u.get("project_name", ""),
                    "priority_score": u.get("priority_score", 0.5),
                    "reason":         f"{u.get('quality','')} quality | {u.get('view','')} view | "
                                      f"EGP {u.get('price',0):,.0f}",
                }
                for u in priority_units[:8]
            ],
            "budget_breakdown": budget,
        }
