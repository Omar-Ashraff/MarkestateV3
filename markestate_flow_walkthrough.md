# Markestate — Complete Pipeline Flow Walkthrough

> From CSV upload → 8 AI Agents → Dashboard results — every step explained.

---

## Meet the Agents — Quick Summary

Markestate runs your real estate data through **8 specialized agents**, one after another. Here's what each one does in plain English:

| # | Agent | What It Does (One Line) |
|---|-------|------------------------|
| 01 | **Ingestion Agent** | Reads your CSV/Excel file, cleans the data, and adds numeric features so the other agents can work with it. |
| 02 | **Clustering Agent** | Groups similar units together using K-Means machine learning — e.g., "affordable Cairo apartments" vs "luxury North Coast villas." |
| 03 | **Persona Agent** | Uses an LLM to create a detailed buyer persona for each cluster — a fictional ideal buyer with name, age, income, motivations, and preferred channels. |
| 04 | **Channel Agent** | Retrieves real market intelligence from a built-in knowledge base (RAG), then uses an LLM to write a market report with per-persona channel recommendations. |
| 05 | **Strategy Agent** | Generates ad copy, messaging angles (emotional/rational/lifestyle), video scripts, and budget allocation per channel — all tailored to each persona. |
| 06 | **Campaign Agent** | Builds a complete week-by-week campaign schedule: which units to advertise, on which channels, targeting which persona, with what content. |
| 07 | **Analytics Agent** | Projects KPIs like ROI, conversion rate, revenue, and CPA — comparing a "manual marketing" baseline against the AI-optimised scenario. |
| 08 | **Visualization Agent** | Transforms all the results into chart-ready JSON (bar charts, donut charts, funnels, line charts) so the frontend dashboard can render them. |

---

## High-Level Architecture

```mermaid
graph TD
    A["CSV Upload - Frontend"] --> B["FastAPI /pipeline/run"]
    B --> C["Orchestrator"]
    C --> D1["01 Ingestion Agent"]
    D1 --> D2["02 Clustering Agent"]
    D2 --> D3["03 Persona Agent - LLM"]
    D3 --> D4["04 Channel Agent - RAG + LLM"]
    D4 --> D5["05 Strategy Agent - LLM"]
    D5 --> D6["06 Campaign Agent - LLM"]
    D6 --> D7["07 Analytics Agent - LLM"]
    D7 --> D8["08 Visualization Agent"]
    D8 --> E["JSON Result to Frontend Dashboard"]
```

---

## 0. The Input — What the User Provides

| What | Details |
|------|---------|
| **File** | A `.csv` or `.xlsx` file containing real estate unit listings |
| **Campaign Duration** | 4, 8, or 12 weeks (default: 8) |

### Expected CSV Columns

| Column | Example | Purpose |
|--------|---------|---------|
| `unit_id` | U001 | Unique identifier |
| `project_name` | Palm Hills | Development name |
| `location` | Cairo / North Coast | Geographic market |
| `price` | 2100000 | Unit price in EGP |
| `area` | 120 | Area in sqm |
| `view` | City / Garden / Sea | View type |
| `quality` | Basic → Ultra-Luxury | Quality tier |
| `delivery_year` | 2026 | Expected delivery |
| `discount` | 5 | Discount percentage |
| `payment_plan` | 10% down | Payment terms |

If any column is missing, the Ingestion Agent fills sensible defaults.

---

## 1. Frontend → Backend Communication

### How the Pipeline is Triggered

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Orchestrator

    User->>Frontend: Drops CSV and selects weeks
    Frontend->>API: POST /pipeline/run
    API-->>Frontend: job_id + status queued
    API->>Orchestrator: Background task starts

    loop Every 2 seconds
        Frontend->>API: GET /pipeline/status/job_id
        API-->>Frontend: current_step + step_message
    end

    Orchestrator-->>API: Pipeline completes
    Frontend->>API: GET /pipeline/result/job_id
    API-->>Frontend: Full result JSON
```

### Key API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/pipeline/run` | POST | Starts the pipeline (file upload + weeks param) |
| `/pipeline/status/{job_id}` | GET | Returns current step index + message |
| `/pipeline/result/{job_id}` | GET | Returns the complete result JSON |

### Frontend State Machine

```
idle → uploading → running → done
                          ↘ error
```

During `running`, the frontend polls every 2 seconds and updates:
- **Progress bar** — `(currentStepIdx + 1) / 8 * 100`%
- **Agent timeline** — Each step shows: waiting → active (pulsing) → done (✓)
- **Step messages** — Real-time messages from the backend (e.g., "Ingested 30 units successfully")

---

## 2. Agent-by-Agent Breakdown

---

### Step 1 — Ingestion Agent

> **File:** [ingestion_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/ingestion_agent.py)  
> **Input:** Raw file bytes + filename  
> **Output:** `list[dict]` — cleaned unit records  
> **Saved as:** `data/outputs/01_units.json`

#### What It Does

1. **Reads the file** — Detects CSV vs Excel by extension
2. **Cleans column names** — Lowercase, underscores, stripped whitespace
3. **Removes empty rows** — `dropna(how="all")`
4. **Fills missing columns** — Adds defaults for any missing expected columns
5. **Auto-generates unit IDs** — If `unit_id` column is all blank → `U001`, `U002`, ...
6. **Type conversion** — Ensures `price`, `area`, `discount` are numeric
7. **Adds numeric features** for clustering:

| Derived Feature | Formula | Purpose |
|----------------|---------|---------|
| `quality_score` | Basic=1, Standard=2, Premium=3, Luxury=4, Ultra-Luxury=5 | Ordinal encoding |
| `view_score` | City=1, Garden=2, Sea=3 | Ordinal encoding |
| `location_score` | Cairo=0, North Coast=1 | Binary encoding |
| `price_per_sqm` | `price / area` | Price density |
| `years_to_delivery` | `delivery_year - 2025` (min 0) | Timeline feature |
| `price_normalized` | Min-max normalized to [0, 1] | Scale normalization |
| `area_normalized` | Min-max normalized to [0, 1] | Scale normalization |

8. **Converts to plain Python dicts** — Replaces numpy types for JSON safety

#### Example Output (one unit)
```json
{
  "unit_id": "U001",
  "project_name": "Palm Hills",
  "location": "Cairo",
  "price": 2100000.0,
  "area": 120.0,
  "view": "City",
  "quality": "Standard",
  "delivery_year": 2026,
  "discount": 0.0,
  "payment_plan": "10% down",
  "quality_score": 2,
  "view_score": 1,
  "location_score": 0,
  "price_per_sqm": 17500.0,
  "years_to_delivery": 1,
  "price_normalized": 0.1596,
  "area_normalized": 0.2340
}
```

#### Frontend: Not directly displayed — this data feeds into later steps.

---

### Step 2 — Clustering Agent

> **File:** [clustering_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/clustering_agent.py)  
> **Input:** `list[dict]` — unit records from Ingestion  
> **Output:** `list[dict]` — cluster summaries (each containing its units)  
> **Saved as:** `data/outputs/02_clusters.json`

#### What It Does

1. **Selects 6 features** for clustering:
   - `price_normalized`, `area_normalized`, `quality_score`, `view_score`, `location_score`, `years_to_delivery`
2. **StandardScaler** — Normalizes all features to zero mean, unit variance
3. **Auto-selects best k** — Tests K-Means with k = 2, 3, 4, 5; picks the k with the **highest silhouette score**
4. **Runs K-Means** — Assigns each unit a `cluster_id`
5. **Computes quality metrics**:
   - **Silhouette Score** (0–1, higher = better separation)
   - **Davies-Bouldin Score** (lower = better)
6. **Builds cluster summaries** — One dict per cluster with aggregated stats

#### Example Output (one cluster)
```json
{
  "cluster_id": 0,
  "size": 8,
  "avg_price": 1850000,
  "min_price": 750000,
  "max_price": 3200000,
  "avg_area": 112.5,
  "avg_discount": 0.6,
  "dominant_location": "Cairo",
  "dominant_view": "Garden",
  "dominant_quality": "Standard",
  "silhouette_score": 0.512,
  "davies_bouldin_score": 0.89,
  "units": [ /* ... all unit dicts in this cluster ... */ ]
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **Buyer Segments section** (Overview tab) | Donut chart + segment cards | Each cluster becomes a segment with its persona name, location, quality, avg price, unit count, and percentage |
| **Silhouette badge** | Next to "Buyer Segments" title | Quality score label: ≥0.5 "Strong", ≥0.3 "Good", else "Fair" |

---

### Step 3 — Persona Agent (LLM)

> **File:** [persona_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/persona_agent.py)  
> **Input:** `list[dict]` — clusters from Clustering  
> **Output:** `list[dict]` — one buyer persona per cluster  
> **Saved as:** `data/outputs/03_personas.json`

#### What It Does

1. **Iterates each cluster** and calls the LLM with cluster statistics
2. **Forces differentiation** — Previously generated personas are included in the prompt to prevent duplicates
3. **LLM generates** a JSON persona with:

| Field | Description |
|-------|-------------|
| `name` | Creative Egyptian-style persona name |
| `age_range` | e.g., "28-35" |
| `income_level` | e.g., "Upper Middle Class, EGP 40K-70K/month" |
| `description` | 2-sentence profile |
| `motivations` | Array of 3 motivations |
| `preferred_channels` | Array of 3 marketing channels |
| `budget_range` | Price range matching the cluster |
| `key_message` | Unique ad headline |

4. **Enriches** with `cluster_id`, `unit_count`, `dominant_location` from the cluster

#### Example Output
```json
{
  "name": "Ahmed the Ambitious",
  "age_range": "28-35",
  "income_level": "Upper Middle Class, EGP 40K-70K/month",
  "description": "A driven young professional working in tech...",
  "motivations": ["Investment for the future", "Modern lifestyle", "Close to work"],
  "preferred_channels": ["Instagram", "LinkedIn", "Google Ads"],
  "budget_range": "EGP 800K - 2.5M",
  "key_message": "Your first smart investment starts here",
  "cluster_id": 0,
  "unit_count": 8,
  "dominant_location": "Cairo"
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **Persona Cards** | Personas tab | Full card per persona: gradient header with name + budget, age/income chips, description, motivations (bullet list), key message (quoted), preferred channel pills |
| **Segment names** | Overview tab segments | Persona `name` used as segment label in donut chart |
| **KPI: Segments** | Overview KPI strip | `clusters.length` shown as "Segments" count |

---

### Step 4 — Channel Agent (RAG + LLM)

> **File:** [channel_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/channel_agent.py)  
> **Input:** `list[dict]` — personas  
> **Output:** `dict` — market research report  
> **Saved as:** `data/outputs/04_market_report.json`

#### What It Does

1. **RAG Retrieval** — Uses TF-IDF Knowledge Base ([knowledge_base.py](file:///Users/farida/Desktop/markestate/backend/rag/knowledge_base.py)):
   - **Per-persona context**: Queries `"{persona_name} real estate Egypt {location} channels marketing strategy"` → retrieves top 4 relevant docs
   - **Global context**: Queries `"Egypt real estate market trends competitors channels"` → retrieves top 5 docs
   - Knowledge base contains 15 pre-curated market intelligence documents covering: Cairo/North Coast markets, buyer segments, channel effectiveness (Instagram, Facebook, Google, LinkedIn, WhatsApp, YouTube, TikTok, Email), competitor landscape, content strategy, payment plans, seasonal calendar

2. **LLM generates** a structured market report with:

| Field | Description |
|-------|-------------|
| `demand_trends` | Object with `Cairo`, `North Coast`, `overall` sub-keys — demand insights per market |
| `competitor_insights` | Array of 3 competitor strategy observations |
| `channel_recommendations` | **Per-persona** channel strategy: primary/secondary/tertiary channel + rationale + content type + estimated CPL |
| `market_opportunity` | 2-sentence biggest opportunity |
| `seasonal_insights` | Timing advice |

3. **Attaches RAG context** — `rag_context` key maps each persona name to the retrieved market intelligence snippets (so the frontend can show sources)

#### Example Output
```json
{
  "demand_trends": {
    "Cairo": "New Cairo and Sheikh Zayed continue to lead ...",
    "North Coast": "Summer demand increasing 18% YoY ...",
    "overall": "Market shifting toward affordable luxury ..."
  },
  "competitor_insights": [
    "Palm Hills leveraging early-bird pricing ...",
    "SODIC focusing on premium lifestyle positioning ...",
    "Emaar using international brand for premium pricing ..."
  ],
  "channel_recommendations": {
    "Ahmed the Ambitious": {
      "primary": "Instagram",
      "secondary": "LinkedIn",
      "tertiary": "Google Ads",
      "rationale": "Young professionals respond to visual content ...",
      "content_type": "Reels + Stories",
      "estimated_cpl": "EGP 300"
    }
  },
  "market_opportunity": "...",
  "seasonal_insights": "...",
  "rag_context": {
    "Ahmed the Ambitious": "[Young Professional Buyer Segment Analysis]\n..."
  }
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **Demand Trend Cards** | Market Intel tab | Individual cards for Cairo, North Coast, Overall — each with icon and text |
| **Market Opportunity card** | Market Intel tab | 🎯 icon + opportunity text |
| **Seasonal Timing card** | Market Intel tab | 📅 icon + timing advice |
| **Competitor Landscape** | Market Intel tab | 🔍 icon + bullet list of competitor insights |
| **Channel Strategy by Persona** | Market Intel tab | Per-persona card showing Primary/Secondary/Tertiary channels with color-coded ranks, estimated CPL, and rationale |
| **RAG Sources (expandable)** | Market Intel tab | Collapsible `<details>` section showing the raw market intelligence retrieved per persona |

---

### Step 5 — Strategy Agent (LLM)

> **File:** [strategy_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/strategy_agent.py)  
> **Input:** `list[dict]` personas + `dict` market_report  
> **Output:** `list[dict]` — one strategy per persona  
> **Saved as:** `data/outputs/05_strategies.json`

#### What It Does

1. **Loads channel benchmarks** from [channel_benchmarks.json](file:///Users/farida/Desktop/markestate/backend/data/channel_benchmarks.json) — contains CPL, CTR, audience fit scores, strengths, and caption styles for 8 channels
2. **For each persona**, extracts the recommended channels from the market report
3. **Feeds the LLM** persona details + channel benchmarks + differentiation instructions
4. **LLM generates**:

| Field | Description |
|-------|-------------|
| `messaging_angles` | Object with `emotional`, `rational`, `lifestyle` — each a max-12-word message |
| `channel_creatives` | Object: key = channel name, value = tailored ad copy/caption |
| `video_script` | 30-second script with `[0-5s hook] [5-20s benefit] [20-30s CTA]` |
| `channels` | Array of recommended channel names |
| `budget_allocation` | Object: key = channel, value = percentage (sums to 100) |
| `content_pillars` | Array of 3 content themes |
| `cta` | Primary call-to-action text |

5. **Enriches** with `persona_name` and `cluster_id`

#### Example Output
```json
{
  "persona_name": "Ahmed the Ambitious",
  "cluster_id": 0,
  "messaging_angles": {
    "emotional": "Your dream home in the heart of Cairo awaits",
    "rational": "15% annual appreciation — invest smart today",
    "lifestyle": "Live, work, thrive — the new Cairo lifestyle"
  },
  "channel_creatives": {
    "Instagram": "🏡 Your first step to smart living ...",
    "LinkedIn": "Cairo real estate delivers 15% annual returns ...",
    "Google Ads": "New Cairo Apartments | From EGP 800K | 5% Down"
  },
  "video_script": "[0-5s] Imagine waking up to a Cairo skyline ...",
  "channels": ["Instagram", "LinkedIn", "Google Ads"],
  "budget_allocation": { "Instagram": 45, "LinkedIn": 30, "Google Ads": 25 },
  "content_pillars": ["Smart Investment", "Urban Lifestyle", "Future-Ready Living"],
  "cta": "Book your exclusive tour today"
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **Strategy Cards** | Strategies tab | Full card per persona with: |
| — Header | Top of card | Persona badge (P1, P2...), persona name, CTA quote, channel pills |
| — Messaging Angles | 3-column grid | ❤ Emotional, 📊 Rational, ✨ Lifestyle — each angle in its box |
| — Ad Copy | Grid of cards | Per-channel ad copy with platform icon (📸 Instagram, 📘 Facebook, etc.) |
| — Video Script | Collapsible section | 🎬 toggle button; expands to show script with timecode highlighting |
| — Content Pillars | Footer | Chip/tag for each pillar |
| — Budget Split | Footer | Mini vertical bar chart showing % allocation per channel |
| **Channel Budget Donut** | Overview tab | Averaged budget across all strategies → donut chart + legend with progress bars |

---

### Step 6 — Campaign Agent (LLM)

> **File:** [campaign_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/campaign_agent.py)  
> **Input:** `list[dict]` strategies + `list[dict]` units + `int` weeks  
> **Output:** `dict` — full campaign plan  
> **Saved as:** `data/outputs/06_campaign_plan.json`

#### What It Does

1. **Builds context strings** for the LLM from strategies and units (caps at 40 units for token limits)
2. **LLM generates**:

| Field | Description |
|-------|-------------|
| `phase_structure` | Object with 3 phases: phase_1 (launch), phase_2 (growth), phase_3 (conversion) |
| `weekly_schedule` | Array of exactly `weeks` entries, each with: `week`, `theme`, `persona_focus`, `unit_ids`, `channels`, `action`, `content_type`, `budget_percentage` |
| `priority_units` | Top 8 units ranked by marketing score (0.00–1.00), each with `unit_id`, `project`, `priority_score`, `reason` |
| `budget_breakdown` | Averaged channel budget as `{channel: percentage}` |

3. **Enriches** with `duration_weeks`, `total_weeks`, `total_units`

#### Example Output (partial)
```json
{
  "phase_structure": {
    "phase_1": "Weeks 1-2: Launch & Awareness — Build brand presence",
    "phase_2": "Weeks 3-5: Engagement & Nurture — Drive inquiries",
    "phase_3": "Weeks 6-8: Conversion & Closing — Push for sales"
  },
  "weekly_schedule": [
    {
      "week": 1,
      "theme": "Grand Launch Week",
      "persona_focus": "Ahmed the Ambitious",
      "unit_ids": ["U001", "U007", "U013"],
      "channels": ["Instagram", "Google Ads"],
      "action": "Launch teaser campaign with property tour reels",
      "content_type": "Instagram Reels + Google Search Ads",
      "budget_percentage": 15
    }
  ],
  "priority_units": [
    {
      "unit_id": "U004",
      "project": "Marassi",
      "priority_score": 0.95,
      "reason": "Ultra-Luxury sea view, ready delivery, high margin"
    }
  ],
  "budget_breakdown": { "Instagram": 35, "Facebook": 25, "Google Ads": 20, "LinkedIn": 15, "WhatsApp": 5 },
  "total_weeks": 8,
  "total_units": 30
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **Campaign Phases** | Campaign tab | 3 phase cards in a flow (🚀→📈→🎯) with colored top borders and descriptions |
| **Aggregated Budget** | Campaign tab | Horizontal bar chart: each channel with its percentage |
| **Priority Properties** | Campaign tab | Grid of rich cards (top 6): medal icon (🥇🥈🥉), project name, location, price, area, quality/view, marketing score gauge (0–100), and reason text |
| **Weekly Schedule** | Campaign tab | Horizontally scrollable week cards: week number, theme, persona focus pill, budget %, content type, action text, and channel tags |
| **KPI: Campaign Weeks** | Overview KPI strip | `campaign.total_weeks` value |

---

### Step 7 — Analytics Agent (LLM)

> **File:** [analytics_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/analytics_agent.py)  
> **Input:** `dict` campaign_plan + `list[dict]` units  
> **Output:** `dict` — KPI projections and forecasts  
> **Saved as:** `data/outputs/07_analytics.json`

#### What It Does

1. **Computes portfolio facts** from units: total value, avg price, location mix, quality mix
2. **Feeds the LLM** portfolio summary + campaign details
3. **LLM projects** two scenarios:
   - **Baseline (Manual Marketing)**: ~4% conversion, ~35% ROI
   - **Optimised (MARKESTATE AI)**: Higher, realistic AI-optimised rates

4. **Output structure**:

| Field | Description |
|-------|-------------|
| `units_analyzed` | Total unit count |
| `roi` | Projected ROI (string, e.g., "68%") |
| `conversion_rate` | Projected conversion (string, e.g., "9.2%") |
| `revenue_forecast` | Revenue string (e.g., "EGP 42.5M") |
| `cpa` | Cost per acquisition (e.g., "EGP 15,000") |
| `total_leads_projected` | Integer |
| `total_sales_projected` | Integer |
| `narrative` | 2-sentence insight for non-technical audience |
| `baseline` | Object: `{ label, units_sold, revenue, roi, cpa, conversion_rate, leads }` — all numbers |
| `optimised` | Object: Same structure as baseline — AI-optimised numbers |
| `weekly_revenue_forecast` | `{ weeks: [1..N], baseline: [cumulative], optimised: [cumulative, S-curve] }` |
| `lift_summary` | `{ conversion_lift, roi_lift, revenue_lift, lead_volume }` — string values like "+120%" |

#### Example Output (partial)
```json
{
  "units_analyzed": 30,
  "roi": "68%",
  "conversion_rate": "9.2%",
  "revenue_forecast": "EGP 42.5M",
  "cpa": "EGP 15,000",
  "total_leads_projected": 1200,
  "total_sales_projected": 8,
  "narrative": "With AI-driven targeting, we project selling 8 units for EGP 42.5M revenue...",
  "baseline": {
    "label": "Baseline (Manual Marketing)",
    "units_sold": 3,
    "revenue": 18000000,
    "roi": 0.35,
    "cpa": 45000,
    "conversion_rate": 0.04,
    "leads": 500
  },
  "optimised": {
    "label": "Optimised (MARKESTATE AI)",
    "units_sold": 8,
    "revenue": 42500000,
    "roi": 0.68,
    "cpa": 15000,
    "conversion_rate": 0.092,
    "leads": 1200
  },
  "weekly_revenue_forecast": {
    "weeks": [1, 2, 3, 4, 5, 6, 7, 8],
    "baseline":  [2000000, 5000000, 8000000, 10000000, 12000000, 14000000, 16000000, 18000000],
    "optimised": [3000000, 8000000, 15000000, 22000000, 28000000, 34000000, 39000000, 42500000]
  },
  "lift_summary": {
    "conversion_lift": "+130%",
    "roi_lift": "+94%",
    "revenue_lift": "+136%",
    "lead_volume": "1,200 targeted leads"
  }
}
```

#### Frontend Representation

| UI Element | Where | What's Shown |
|-----------|-------|-------------|
| **KPI Cards** (6 cards) | Overview tab top | Segments, Units Analyzed, Projected ROI, Conversion Rate, Revenue Forecast, Cost Per Acquisition — each with icon, value, label, and contextual note |
| **AI Narrative** | Overview tab | 💡 highlighted box with the LLM's narrative text |
| **Lift Badges** | Overview tab | Strip of chips: conversion_lift, roi_lift, revenue_lift, lead_volume — each showing the lift value and label |
| **Scenario Comparison** | Overview tab (left column) | Grouped horizontal bars for 4 metrics: Units Sold, Leads, Revenue, ROI — each showing "Manual" bar vs "AI" bar with values |
| **Conversion Funnel** | Overview tab (right column) | Trapezoid/funnel chart with 5 stages: Market Reach → Aware → Interested → Considering → Converted — widths proportional to values, drop-off percentages shown |
| **Revenue Forecast Chart** | Overview tab (bottom) | SVG line chart: dashed line for Baseline, solid crimson line for Optimised (with gradient fill), data point dots, end-of-line value labels, week labels along bottom |

---

### Step 8 — Visualization Agent

> **File:** [visualization_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/visualization_agent.py)  
> **Input:** Full `result` dict (all previous agent outputs)  
> **Output:** `dict` — 7 chart-ready data objects  
> **Saved as:** `data/outputs/08_visualizations.json`

#### What It Does

This agent does **no AI/LLM work**. It's a pure data transformer that reshapes the pipeline results into chart-ready JSON that the React frontend can render directly.

| Chart | Type | Data Source | What It Shows |
|-------|------|-------------|---------------|
| `cluster_chart` | `bar` | clusters | Unit count per cluster + silhouette score |
| `persona_chart` | `pie` | personas | Unit count per persona |
| `funnel_chart` | `funnel` | analytics | 5-stage conversion funnel (Market Reach → Converted) |
| `revenue_chart` | `line` | analytics.weekly_revenue_forecast | Baseline vs Optimised cumulative revenue |
| `channel_chart` | `donut` | strategies (averaged budget) | Budget allocation by channel |
| `scenario_chart` | `grouped_bar` | analytics (baseline vs optimised) | Units Sold, Leads, ROI% comparison |
| `priority_chart` | `horizontal_bar` | campaign.priority_units | Top 8 units ranked by marketing score |

#### How Frontend Consumes It

The `OverviewTab` component destructures `result.visualizations` and uses each chart object:

```
visualizations.funnel_chart   → Conversion Funnel section
visualizations.channel_chart  → Budget Allocation donut + legend
visualizations.cluster_chart  → Buyer Segments donut (data + colors + silhouette)
```

The revenue chart SVG and scenario comparison bars are built directly from `analytics.weekly_revenue_forecast` and `analytics.baseline`/`analytics.optimised` respectively.

---

## 3. Complete Data Flow Summary

```mermaid
graph LR
    CSV["CSV File"] -->|bytes| ING["Ingestion"]
    ING -->|units| CLU["Clustering"]
    CLU -->|clusters| PER["Persona - LLM"]
    PER -->|personas| CHA["Channel - RAG+LLM"]
    CHA -->|market_report| STR["Strategy - LLM"]
    PER -->|personas| STR
    STR -->|strategies| CAM["Campaign - LLM"]
    ING -->|units| CAM
    CAM -->|campaign_plan| ANA["Analytics - LLM"]
    ING -->|units| ANA
    ANA -->|analytics| VIZ["Visualization"]
    CLU -->|clusters| VIZ
    PER -->|personas| VIZ
    STR -->|strategies| VIZ
    CAM -->|campaign_plan| VIZ
```

### Final Result JSON Shape (returned to frontend)

```json
{
  "clusters":       [ /* from Step 2 */ ],
  "personas":       [ /* from Step 3 */ ],
  "market_report":  { /* from Step 4 */ },
  "strategies":     [ /* from Step 5 */ ],
  "campaign_plan":  { /* from Step 6 */ },
  "analytics":      { /* from Step 7 */ },
  "visualizations": { /* from Step 8 */ }
}
```

---

## 4. Frontend Results Dashboard — Tab Mapping

The `Results` component in [Demo.jsx](file:///Users/farida/Desktop/markestate/frontend/src/components/Demo.jsx) renders 5 tabs:

### Tab → Data Source → UI Components

```
┌─────────────────────────────────────────────────────────────────┐
│ OVERVIEW TAB                                                     │
│ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌───────┐ ┌──┐ │
│ │Segments │ │Units    │ │ROI      │ │Conv.Rate│ │Revenue│ │CPA│ │ ← analytics.*
│ └─────────┘ └─────────┘ └─────────┘ └─────────┘ └───────┘ └──┘ │
│                                                                  │
│ 💡 AI Narrative                                   ← analytics.narrative
│                                                                  │
│ [+130%] [+94%] [+136%] [1,200 leads]             ← analytics.lift_summary
│                                                                  │
│ ┌──── Scenario Comparison ─────┐ ┌── Conversion Funnel ──────┐  │
│ │ Units Sold: Manual ▓▓░ / AI ▓│ │ ▓▓▓▓▓▓▓▓ Market Reach     │  │
│ │ Leads:      Manual ▓░░ / AI ▓│ │ ▓▓▓▓▓▓ Aware              │  │
│ │ Revenue:    Manual ▓░░ / AI ▓│ │ ▓▓▓▓ Interested            │  │
│ │ ROI:        Manual ▓░░ / AI ▓│ │ ▓▓ Considering             │  │
│ │  ← analytics.baseline/opt   │ │ ▓ Converted                │  │
│ └──────────────────────────────┘ │ ← visualizations.funnel    │  │
│                                  └────────────────────────────┘  │
│ ┌── Buyer Segments ────────────────────────────────────────────┐ │
│ │ 🍩 Donut + [Segment 1] [Segment 2] [Segment 3]              │ │
│ │ ← clusters + personas + visualizations.cluster_chart         │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Channel Budget ────────────────────────────────────────────┐ │
│ │ 🍩 Donut + Legend bars (Instagram 35%, Facebook 25%, ...)    │ │
│ │ ← visualizations.channel_chart                               │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Revenue Forecast ──────────────────────────────────────────┐ │
│ │ 📈 SVG line chart: Baseline (dashed) vs Optimised (solid)    │ │
│ │ ← analytics.weekly_revenue_forecast                          │ │
│ └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ PERSONAS TAB                                                     │
│ ┌──────────────────┐ ┌──────────────────┐                       │
│ │ Gradient Header  │ │ Gradient Header  │                       │
│ │ Name + Budget    │ │ Name + Budget    │                       │
│ │ [age] [income]   │ │ [age] [income]   │                       │
│ │ Description      │ │ Description      │                       │
│ │ ▸ motivation 1   │ │ ▸ motivation 1   │                       │
│ │ ▸ motivation 2   │ │ ▸ motivation 2   │                       │
│ │ "key message"    │ │ "key message"    │                       │
│ │ [ch1] [ch2] [ch3]│ │ [ch1] [ch2] [ch3]│                       │
│ └──────────────────┘ └──────────────────┘                       │
│ ← personas[]                                                    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ MARKET INTEL TAB                                                 │
│ ┌────────┐ ┌──────────┐ ┌────────┐ ┌──────┐ ┌────────┐         │
│ │🏙 Cairo│ │🏖 N.Coast│ │📊 Ovrl │ │🎯 Opp│ │📅 Seas.│         │
│ │ demand │ │ demand   │ │ trend  │ │      │ │        │         │
│ └────────┘ └──────────┘ └────────┘ └──────┘ └────────┘         │
│ ← market_report.demand_trends, .market_opportunity, .seasonal   │
│                                                                  │
│ ┌── 🔍 Competitor Landscape ───────────────────────────────────┐ │
│ │ • insight 1  • insight 2  • insight 3                        │ │
│ │ ← market_report.competitor_insights                          │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Channel Strategy by Persona ───────────────────────────────┐ │
│ │ [Persona A]         [Persona B]                              │ │
│ │  Primary: Instagram  Primary: Facebook                       │ │
│ │  Secondary: LinkedIn Secondary: Google                       │ │
│ │  Tertiary: Google    Tertiary: WhatsApp                      │ │
│ │ ← market_report.channel_recommendations                      │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ▶ Market Intelligence Sources (RAG) [expandable]                │
│ ← market_report.rag_context                                     │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ CAMPAIGN TAB                                                     │
│ ┌── Campaign Phases ───────────────────────────────────────────┐ │
│ │ 🚀 Phase 1 → 📈 Phase 2 → 🎯 Phase 3                       │ │
│ │ ← campaign_plan.phase_structure                              │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Budget Breakdown ──────────────────────────────────────────┐ │
│ │ Instagram ▓▓▓▓▓▓▓ 35%                                       │ │
│ │ Facebook  ▓▓▓▓▓ 25%                                         │ │
│ │ ← campaign_plan.budget_breakdown                             │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Priority Properties ───────────────────────────────────────┐ │
│ │ 🥇 Marassi      🥈 Caesar Bay    🥉 La Vista Ray            │ │
│ │  Score: 95/100   Score: 92/100    Score: 88/100              │ │
│ │ ← campaign_plan.priority_units + cluster units for details   │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌── Weekly Schedule ── (scrollable) ───────────────────────────┐ │
│ │ [W1] [W2] [W3] [W4] [W5] [W6] [W7] [W8] →                  │ │
│ │ ← campaign_plan.weekly_schedule                              │ │
│ └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ STRATEGIES TAB                                                   │
│ ┌── Persona Strategy Card ─────────────────────────────────────┐ │
│ │ [P1] Persona Name  CTA: "..." [Instagram] [LinkedIn]         │ │
│ │ ❤ Emotional | 📊 Rational | ✨ Lifestyle                     │ │
│ │ 📸 Instagram: ad copy...    📘 Facebook: ad copy...          │ │
│ │ 🎬 30-Second Video Script [▼]                                │ │
│ │ Pillars: [Smart Investment] [Urban Lifestyle] [Future Living] │ │
│ │ Budget: IG 45% | LI 30% | Google 25%                        │ │
│ │ ← strategies[] + personas[]                                  │ │
│ └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React + Vite | SPA with modular CSS |
| **API** | FastAPI (Python) | REST API with background tasks |
| **ML** | scikit-learn (K-Means, TF-IDF, StandardScaler) | Clustering + RAG retrieval |
| **LLM** | Anthropic Claude (claude-haiku-4-5) or Groq (Llama 3.3 70B) | Persona/Strategy/Campaign/Analytics generation |
| **RAG** | TF-IDF + Cosine Similarity | Market intelligence retrieval |
| **Data** | Pandas + NumPy | Data cleaning + feature engineering |

---

## 6. File Reference

| File | Role |
|------|------|
| [main.py](file:///Users/farida/Desktop/markestate/backend/main.py) | FastAPI app with endpoints |
| [orchestrator.py](file:///Users/farida/Desktop/markestate/backend/orchestrator.py) | Coordinates all 8 agents |
| [ingestion_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/ingestion_agent.py) | Data cleaning + feature engineering |
| [clustering_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/clustering_agent.py) | K-Means clustering |
| [persona_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/persona_agent.py) | LLM buyer persona generation |
| [channel_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/channel_agent.py) | RAG retrieval + LLM market report |
| [strategy_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/strategy_agent.py) | LLM ad copy + budget allocation |
| [campaign_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/campaign_agent.py) | LLM campaign scheduling |
| [analytics_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/analytics_agent.py) | LLM KPI projections |
| [visualization_agent.py](file:///Users/farida/Desktop/markestate/backend/agents/visualization_agent.py) | Chart data transformer |
| [knowledge_base.py](file:///Users/farida/Desktop/markestate/backend/rag/knowledge_base.py) | 15-doc TF-IDF knowledge base |
| [llm_client.py](file:///Users/farida/Desktop/markestate/backend/utils/llm_client.py) | Unified LLM client (Claude/Groq) |
| [channel_benchmarks.json](file:///Users/farida/Desktop/markestate/backend/data/channel_benchmarks.json) | Marketing channel performance data |
| [api.js](file:///Users/farida/Desktop/markestate/frontend/src/api.js) | Frontend API layer |
| [Demo.jsx](file:///Users/farida/Desktop/markestate/frontend/src/components/Demo.jsx) | Pipeline UI + Results dashboard |
