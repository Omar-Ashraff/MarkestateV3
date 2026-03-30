"""
models/schemas.py
─────────────────
All Pydantic output schemas used across agents.
Keeping them here avoids circular imports and gives a single source of truth
for every data structure that flows through the pipeline.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── 1. Market Intelligence Agent ──────────────────────────────────────────
class LocationDemand(BaseModel):
    zone: str
    demand_level: str          # High / Medium / Low
    key_drivers: list[str]

class CompetitorInsight(BaseModel):
    competitor_name: str
    strengths: list[str]
    weaknesses: list[str]
    avg_price_per_sqm: float

class MarketIntelligenceOutput(BaseModel):
    location_demand: list[LocationDemand]
    competitor_insights: list[CompetitorInsight]
    opportunity_heatmap: dict[str, str]   # zone → opportunity score label
    summary: str


# ── 2. Customer Persona Agent ──────────────────────────────────────────────
class Persona(BaseModel):
    name: str                  # e.g. "Young Professionals"
    age_range: str
    budget_range_egp: str
    motivations: list[str]
    preferred_channels: list[str]
    awareness_stage: str       # Unaware / Aware / Considering / Hot Lead
    conversion_probability: float = Field(ge=0, le=1)

class CustomerPersonaOutput(BaseModel):
    personas: list[Persona]
    scoring_matrix: dict[str, float]   # persona name → score 0-10
    summary: str


# ── 3. Product Intelligence Agent ─────────────────────────────────────────
class UnitScore(BaseModel):
    unit_type: str             # Studio / 1BR / 2BR / 3BR / Villa …
    attractiveness_score: float = Field(ge=0, le=10)
    view_premium_pct: float    # % uplift for sea vs garden vs city
    recommended_price_egp: float
    discount_sensitivity: str  # High / Medium / Low

class ProductIntelligenceOutput(BaseModel):
    unit_scores: list[UnitScore]
    optimal_pricing_strategy: str
    top_selling_units: list[str]
    summary: str


# ── 4. Strategy Optimization Agent ────────────────────────────────────────
class ChannelAllocation(BaseModel):
    channel: str               # Online Ads / Email / Billboard / Discount …
    budget_pct: float = Field(ge=0, le=100)
    rationale: str

class StrategyOptimizationOutput(BaseModel):
    channel_allocations: list[ChannelAllocation]
    total_budget_egp: float
    recommended_strategy_level: str   # Conservative / Balanced / Aggressive
    key_messaging_angles: list[str]
    summary: str


# ── 5. Campaign Planning Agent ────────────────────────────────────────────
class WeekPlan(BaseModel):
    week: int
    focus_persona: str
    channel: str
    action: str
    expected_reach: int

class CampaignPlanningOutput(BaseModel):
    duration_weeks: int
    weekly_plan: list[WeekPlan]
    persona_channel_matrix: dict[str, list[str]]   # persona → channels
    priority_ranking: list[str]
    summary: str


# ── 6. Conversion Prediction Agent ────────────────────────────────────────
class FunnelStage(BaseModel):
    stage: str                 # Unaware → Aware → Interested → Considering → Converted
    count: int
    drop_off_pct: float

class ScenarioComparison(BaseModel):
    scenario: str              # Baseline / Optimized
    expected_conversions: int
    conversion_rate_pct: float
    revenue_egp: float

class ConversionPredictionOutput(BaseModel):
    funnel: list[FunnelStage]
    scenarios: list[ScenarioComparison]
    sensitivity_notes: list[str]
    summary: str


# ── 7. Performance Analytics Agent ────────────────────────────────────────
class MonthlyForecast(BaseModel):
    month: int
    units_sold: int
    revenue_egp: float
    cumulative_roi_pct: float

class PerformanceAnalyticsOutput(BaseModel):
    monthly_forecast: list[MonthlyForecast]
    total_revenue_egp: float
    total_units_sold: int
    overall_roi_pct: float
    strategy_efficiency_score: float = Field(ge=0, le=10)
    executive_kpis: dict[str, str]
    summary: str


# ── 8. Orchestrator final integrated output ────────────────────────────────
class FinalStrategyReport(BaseModel):
    project_name: str
    executive_summary: str
    market_intelligence: MarketIntelligenceOutput
    customer_personas: CustomerPersonaOutput
    product_intelligence: ProductIntelligenceOutput
    strategy_optimization: StrategyOptimizationOutput
    campaign_plan: CampaignPlanningOutput
    conversion_prediction: ConversionPredictionOutput
    performance_analytics: PerformanceAnalyticsOutput
    top_recommendations: list[str]
