"""
Analytics Agent
---------------
Calculates projected KPIs for the campaign.
  • Asks the LLM for portfolio-specific conversion rate and ROI estimates
  • Produces Baseline vs Optimised scenario comparison
  • Generates a weekly cumulative revenue forecast
  • Asks the LLM to write a plain-language narrative insight

All numbers are plain Python ints/floats so they are JSON-serialisable.
"""

import json
import re

from utils.llm_client import run_llm


class AnalyticsAgent:
    # Baseline (manual marketing) — these are fixed reference values
    BASELINE_CONVERSION = 0.04   # 4%
    BASELINE_ROI        = 0.35   # 35%
    BASELINE_BUDGET_PCT = 0.020  # 2% of total inventory value

    # Optimised defaults — used only if the LLM does not return estimates
    DEFAULT_OPT_CONVERSION = 0.125  # 12.5%
    DEFAULT_OPT_ROI        = 1.85   # 185%
    OPTIMISED_BUDGET_PCT   = 0.045  # 4.5% of total inventory value

    def run(self, campaign_plan: dict, units: list[dict]) -> dict:
        n_units     = len(units)
        total_value = sum(u.get("price", 0) for u in units)
        avg_price   = total_value / n_units if n_units else 0
        weeks       = campaign_plan.get("total_weeks", 8)

        # Ask the LLM for realistic optimised rates for this specific portfolio
        opt_conv, opt_roi = self._llm_estimate_rates(units, campaign_plan)

        # ── Baseline scenario (manual marketing) ─────────────────────────────
        b_leads   = n_units * 5
        b_sales   = max(1, int(b_leads * self.BASELINE_CONVERSION))
        b_revenue = b_sales * avg_price
        b_budget  = total_value * self.BASELINE_BUDGET_PCT
        b_cpa     = b_budget / b_sales

        # ── Optimised scenario (MARKESTATE AI) ───────────────────────────────
        o_leads   = n_units * 15
        o_sales   = max(1, int(o_leads * opt_conv))
        o_revenue = o_sales * avg_price
        o_budget  = total_value * self.OPTIMISED_BUDGET_PCT
        o_cpa     = o_budget / o_sales

        # ── Weekly cumulative revenue forecast ───────────────────────────────
        weekly_baseline, weekly_optimised = [], []
        for i in range(weeks):
            frac = (i + 1) / weeks
            weekly_baseline.append(round(b_revenue * frac))
            # Slight S-curve: optimised ramps up faster in the second half
            accel = frac * (1 + 0.15 * frac)
            weekly_optimised.append(round(min(o_revenue * accel, o_revenue)))

        # ── Lift badges ───────────────────────────────────────────────────────
        conv_lift = round((opt_conv / self.BASELINE_CONVERSION - 1) * 100)
        roi_lift  = round((opt_roi  / self.BASELINE_ROI         - 1) * 100)
        rev_lift  = round((o_revenue / max(b_revenue, 1)         - 1) * 100)

        # ── LLM narrative ────────────────────────────────────────────────────
        narrative = self._llm_narrative(units, n_units, o_revenue, opt_roi, opt_conv, weeks)

        return {
            # Top-level KPI display values
            "units_analyzed":        n_units,
            "roi":                   f"{int(opt_roi * 100)}%",
            "conversion_rate":       f"{int(opt_conv * 100)}%",
            "revenue_forecast":      f"EGP {o_revenue / 1_000_000:.0f}M",
            "cpa":                   f"EGP {o_cpa:,.0f}",
            "total_leads_projected": o_leads,
            "total_sales_projected": o_sales,
            "campaign_weeks":        weeks,
            "narrative":             narrative,

            # Scenario comparison (consumed by the frontend charts)
            "baseline": {
                "label":           "Baseline (Manual Marketing)",
                "units_sold":      b_sales,
                "revenue":         round(b_revenue),
                "roi":             round(self.BASELINE_ROI, 2),
                "cpa":             round(b_cpa),
                "conversion_rate": self.BASELINE_CONVERSION,
                "leads":           b_leads,
            },
            "optimised": {
                "label":           "Optimised (MARKESTATE AI)",
                "units_sold":      o_sales,
                "revenue":         round(o_revenue),
                "roi":             round(opt_roi, 2),
                "cpa":             round(o_cpa),
                "conversion_rate": round(opt_conv, 4),
                "leads":           o_leads,
            },

            # Chart data for the revenue forecast line chart
            "weekly_revenue_forecast": {
                "weeks":     list(range(1, weeks + 1)),
                "baseline":  weekly_baseline,
                "optimised": weekly_optimised,
            },

            # Summary badges shown in the UI
            "lift_summary": {
                "conversion_lift": f"+{conv_lift}%",
                "roi_lift":        f"+{roi_lift}%",
                "revenue_lift":    f"+{rev_lift}%",
                "lead_volume":     f"{o_leads:,} targeted leads",
            },
        }

    # ── LLM helpers ──────────────────────────────────────────────────────────

    def _llm_estimate_rates(self, units: list[dict], campaign_plan: dict) -> tuple[float, float]:
        """Ask the LLM for a realistic conversion rate and ROI for this specific portfolio."""
        try:
            prices    = [u.get("price", 0) for u in units if u.get("price", 0) > 0]
            avg_price = sum(prices) / len(prices) if prices else 0
            qualities = list({u.get("quality", "Standard") for u in units})
            locations = list({u.get("location", "Cairo")   for u in units})
            weeks     = campaign_plan.get("total_weeks", 8)

            prompt = f"""You are a real estate marketing analyst for the Egyptian market.

PORTFOLIO SUMMARY:
  Units          : {len(units)}
  Average price  : EGP {avg_price:,.0f}
  Quality mix    : {", ".join(qualities)}
  Locations      : {", ".join(locations)}
  Campaign weeks : {weeks}

What is a realistic AI-optimised conversion rate (leads → sales) and marketing ROI
for a targeted digital campaign? Consider Egyptian market norms.

Return ONLY a JSON object:
{{"conversion_rate": 0.XX, "roi": X.XX, "rationale": "one sentence"}}
No extra text."""

            raw   = run_llm(prompt, max_tokens=200)
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            data  = json.loads(match.group(0)) if match else {}

            conv = float(data.get("conversion_rate", self.DEFAULT_OPT_CONVERSION))
            roi  = float(data.get("roi",             self.DEFAULT_OPT_ROI))

            # Clamp to realistic bounds
            conv = max(0.05, min(conv, 0.30))
            roi  = max(0.50, min(roi,  3.00))
            return conv, roi

        except Exception:
            return self.DEFAULT_OPT_CONVERSION, self.DEFAULT_OPT_ROI

    def _llm_narrative(self, units, n_units, revenue, roi, conv, weeks) -> str:
        """Ask the LLM to explain the results in plain language (2 sentences)."""
        try:
            locations = list({u.get("location", "Cairo") for u in units})
            prompt = (
                f"In 2 concise sentences, explain what it means that a {weeks}-week AI-driven "
                f"real estate campaign across {n_units} units in {', '.join(locations)} "
                f"is projected to achieve a {int(conv * 100)}% conversion rate, "
                f"{int(roi * 100)}% ROI, and EGP {revenue / 1_000_000:.1f}M revenue. "
                "Write for a non-technical real estate developer. No bullet points."
            )
            return run_llm(prompt, max_tokens=150).strip()
        except Exception:
            return ""
