"""
Visualization Agent
-------------------
Converts the aggregated pipeline result into chart-ready JSON dicts
that the React frontend can render directly.

No matplotlib — all output is plain JSON-serialisable Python structures.
"""


class VisualizationAgent:

    def run(self, result: dict) -> dict:
        clusters   = result.get("clusters",      [])
        personas   = result.get("personas",       [])
        analytics  = result.get("analytics",      {})
        strategies = result.get("strategies",     [])
        campaign   = result.get("campaign_plan",  {})

        return {
            "cluster_chart":   self._cluster_distribution(clusters),
            "persona_chart":   self._persona_distribution(personas),
            "funnel_chart":    self._conversion_funnel(analytics),
            "revenue_chart":   self._revenue_forecast(analytics),
            "channel_chart":   self._channel_allocation(strategies),
            "scenario_chart":  self._scenario_comparison(analytics),
            "priority_chart":  self._unit_priority(campaign),
        }

    # ─────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _cluster_distribution(clusters: list) -> dict:
        return {
            "type":             "bar",
            "title":            "Unit Distribution by Cluster",
            "labels":           [f"Cluster {c['cluster_id']}" for c in clusters],
            "data":             [c["size"] for c in clusters],
            "colors":           ["#7B1535", "#C4A35A", "#2B5797", "#2B7A3A"],
            "silhouette_score": clusters[0]["silhouette_score"] if clusters else 0,
            "db_score":         clusters[0].get("davies_bouldin_score", 0) if clusters else 0,
        }

    @staticmethod
    def _persona_distribution(personas: list) -> dict:
        return {
            "type":   "pie",
            "title":  "Buyer Persona Segmentation",
            "labels": [p.get("name", f"Persona {i}") for i, p in enumerate(personas)],
            "data":   [p.get("unit_count", 0) for p in personas],
            "colors": ["#7B1535", "#C4A35A", "#2B5797", "#2B7A3A"],
        }

    @staticmethod
    def _conversion_funnel(analytics: dict) -> dict:
        total = analytics.get("total_leads_projected", 1000)
        sales = analytics.get("total_sales_projected",   56)
        return {
            "type":   "funnel",
            "title":  "Customer Conversion Funnel (Optimised)",
            "stages": ["Market Reach", "Aware", "Interested", "Considering", "Converted"],
            "values": [
                total * 10,
                total,
                int(total * 0.45),
                int(total * 0.18),
                sales,
            ],
        }

    @staticmethod
    def _revenue_forecast(analytics: dict) -> dict:
        forecast = analytics.get("weekly_revenue_forecast", {})
        return {
            "type":      "line",
            "title":     "Cumulative Revenue Forecast",
            "weeks":     forecast.get("weeks",     []),
            "baseline":  forecast.get("baseline",  []),
            "optimised": forecast.get("optimised", []),
            "x_label":   "Campaign Week",
            "y_label":   "Revenue (EGP)",
        }

    @staticmethod
    def _channel_allocation(strategies: list) -> dict:
        if not strategies:
            return {
                "type":   "donut",
                "title":  "Budget Allocation by Channel",
                "labels": ["Instagram", "Facebook", "Google Ads", "WhatsApp/Email"],
                "data":   [35, 30, 25, 10],
                "colors": ["#7B1535", "#C4A35A", "#2B5797", "#2B7A3A"],
            }
        totals: dict = {}
        for s in strategies:
            for ch, pct in s.get("budget_allocation", {}).items():
                totals[ch] = totals.get(ch, 0) + pct
        n = len(strategies)
        averaged = {ch: round(v / n) for ch, v in totals.items()}
        return {
            "type":   "donut",
            "title":  "Budget Allocation by Channel",
            "labels": list(averaged.keys()),
            "data":   list(averaged.values()),
            "colors": ["#7B1535", "#C4A35A", "#2B5797", "#2B7A3A", "#8B4513"],
        }

    @staticmethod
    def _scenario_comparison(analytics: dict) -> dict:
        base = analytics.get("baseline",  {})
        opt  = analytics.get("optimised", {})
        return {
            "type":       "grouped_bar",
            "title":      "Scenario Comparison: Baseline vs Optimised",
            "categories": ["Units Sold", "Leads", "ROI %"],
            "baseline":   [
                base.get("units_sold", 0),
                base.get("leads",      0),
                int(base.get("roi", 0) * 100),
            ],
            "optimised":  [
                opt.get("units_sold", 0),
                opt.get("leads",      0),
                int(opt.get("roi", 0) * 100),
            ],
        }

    @staticmethod
    def _unit_priority(campaign: dict) -> dict:
        priority = campaign.get("priority_units", [])[:8]
        return {
            "type":   "horizontal_bar",
            "title":  "Top Priority Units for Campaign",
            "labels": [
                f"{u.get('unit_id','?')} – {u.get('project','?')}"
                for u in priority
            ],
            "data":   [round(u.get("priority_score", 0) * 100) for u in priority],
        }
