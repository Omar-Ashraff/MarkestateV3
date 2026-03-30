"""
main.py
────────
Entry point for the Real Estate AI Multi-Agent System.

Usage:
    python main.py

Outputs:
    - Prints the full strategy report to console (JSON)
    - Saves outputs/final_report.json for downstream use
      (e.g. dashboard, PDF generation)
"""

import json
import os
from datetime import datetime

from agents.orchestrator_agent import ProjectInputs, run


def main():
    # ── Configure your project here ───────────────────────────────────────
    inputs = ProjectInputs(
        project_name="Seashore Residences Phase 2",
        total_budget_egp=5_000_000,
        target_locations=["North Coast", "New Cairo", "Sheikh Zayed"],
        unit_types=["Studio", "1BR", "2BR", "3BR", "Villa"],
        available_views=["Sea View", "Garden View", "City View"],
        base_price_per_sqm_egp=35_000,
        avg_unit_price_egp=3_500_000,
        total_units=200,
        strategy_level="Balanced",          # Conservative | Balanced | Aggressive
        campaign_duration_weeks=8,
        forecast_months=3,
    )

    # ── Run the full pipeline ─────────────────────────────────────────────
    report = run(inputs)

    # ── Save output ───────────────────────────────────────────────────────
    os.makedirs("outputs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"outputs/final_report_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report.model_dump(), f, indent=2, ensure_ascii=False)

    print(f"\n💾  Report saved to: {output_path}")

    # ── Print executive summary + top recommendations ─────────────────────
    print("\n" + "=" * 70)
    print("📋  EXECUTIVE SUMMARY")
    print("=" * 70)
    print(report.executive_summary)

    print("\n" + "=" * 70)
    print("🥇  TOP RECOMMENDATIONS")
    print("=" * 70)
    for i, rec in enumerate(report.top_recommendations, 1):
        print(f"  {i}. {rec}")

    print("\n" + "=" * 70)
    print("📊  KEY PERFORMANCE PROJECTIONS")
    print("=" * 70)
    a = report.performance_analytics
    print(f"  Total Revenue Forecast : {a.total_revenue_egp:>20,.0f} EGP")
    print(f"  Total Units Sold       : {a.total_units_sold:>20}")
    print(f"  Overall ROI            : {a.overall_roi_pct:>19.1f} %")
    print(f"  Strategy Efficiency    : {a.strategy_efficiency_score:>19.1f} / 10")

    for kpi, value in a.executive_kpis.items():
        print(f"  {kpi:<25}: {value}")


if __name__ == "__main__":
    main()
