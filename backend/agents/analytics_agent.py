"""
Analytics Agent
---------------
Calculates projected KPIs from the campaign plan and unit inventory.
Produces:
  • Top-level display metrics (roi, conversion_rate, revenue_forecast, cpa)
  • Two scenarios — Baseline (manual marketing) vs Optimised (MARKESTATE AI)
  • Weekly cumulative revenue forecast (for chart)
  • Lift summary badges (used by frontend)

All scenario numeric values are plain Python ints/floats so they
remain JSON-serialisable without extra conversion.
"""


class AnalyticsAgent:

    # ── Marketing assumptions ─────────────────────────────────────────────────
    _BASELINE_CONVERSION  = 0.04    # 4%  — manual/generic marketing
    _OPTIMISED_CONVERSION = 0.125   # 12.5% — AI-driven targeted marketing
    _BASELINE_ROI         = 0.35    # 35%
    _OPTIMISED_ROI        = 1.85    # 185%
    _BASELINE_BUDGET_PCT  = 0.020   # 2.0% of total inventory value
    _OPTIMISED_BUDGET_PCT = 0.045   # 4.5% of total inventory value

    def run(self, campaign_plan: dict, units: list[dict]) -> dict:
        n_units       = len(units)
        total_value   = sum(u.get("price", 0) for u in units)
        avg_price     = total_value / n_units if n_units else 0
        weeks         = campaign_plan.get("total_weeks", 8)

        # ── Baseline scenario ─────────────────────────────────────────────────
        b_leads   = n_units * 5
        b_sales   = max(1, int(b_leads * self._BASELINE_CONVERSION))
        b_revenue = b_sales * avg_price
        b_budget  = total_value * self._BASELINE_BUDGET_PCT
        b_cpa     = b_budget / b_sales

        # ── Optimised scenario ────────────────────────────────────────────────
        o_leads   = n_units * 15
        o_sales   = max(1, int(o_leads * self._OPTIMISED_CONVERSION))
        o_revenue = o_sales * avg_price
        o_budget  = total_value * self._OPTIMISED_BUDGET_PCT
        o_cpa     = o_budget / o_sales

        # ── Weekly cumulative forecast ────────────────────────────────────────
        wk_baseline  = []
        wk_optimised = []
        for i in range(weeks):
            frac = (i + 1) / weeks
            wk_baseline.append(round(b_revenue * frac))
            # Slight S-curve acceleration for optimised
            accel = frac * (1 + 0.15 * frac)
            wk_optimised.append(round(min(o_revenue * accel, o_revenue)))

        # ── Lift badges ───────────────────────────────────────────────────────
        conv_lift = round((self._OPTIMISED_CONVERSION / self._BASELINE_CONVERSION - 1) * 100)
        roi_lift  = round((self._OPTIMISED_ROI / self._BASELINE_ROI - 1) * 100)
        rev_lift  = round((o_revenue / max(b_revenue, 1) - 1) * 100)

        return {
            # Top-level display strings
            "units_analyzed":        n_units,
            "roi":                   f"{int(self._OPTIMISED_ROI * 100)}%",
            "conversion_rate":       f"{int(self._OPTIMISED_CONVERSION * 100)}%",
            "revenue_forecast":      f"EGP {o_revenue / 1_000_000:.0f}M",
            "cpa":                   f"EGP {o_cpa:,.0f}",
            "total_leads_projected": o_leads,
            "total_sales_projected": o_sales,
            "campaign_weeks":        weeks,

            # Scenario objects consumed directly by frontend
            "baseline": {
                "label":           "Baseline (Manual Marketing)",
                "units_sold":      b_sales,
                "revenue":         round(b_revenue),
                "roi":             round(self._BASELINE_ROI, 2),
                "cpa":             round(b_cpa),
                "conversion_rate": self._BASELINE_CONVERSION,
                "leads":           b_leads,
            },
            "optimised": {
                "label":           "Optimised (MARKESTATE AI)",
                "units_sold":      o_sales,
                "revenue":         round(o_revenue),
                "roi":             round(self._OPTIMISED_ROI, 2),
                "cpa":             round(o_cpa),
                "conversion_rate": self._OPTIMISED_CONVERSION,
                "leads":           o_leads,
            },

            # Chart data
            "weekly_revenue_forecast": {
                "weeks":     list(range(1, weeks + 1)),
                "baseline":  wk_baseline,
                "optimised": wk_optimised,
            },

            # Badge / lift summary
            "lift_summary": {
                "conversion_lift": f"+{conv_lift}%",
                "roi_lift":        f"+{roi_lift}%",
                "revenue_lift":    f"+{rev_lift}%",
                "lead_volume":     f"{o_leads:,} targeted leads",
            },
        }
