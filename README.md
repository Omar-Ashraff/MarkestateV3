# MARKESTATE
### Multi-Agent Marketing Framework for Real Estate Business
**NGU Graduation Project 2025** — Mohamed El-Sayed · Salma Tawfik · Youssef Aboelezz · Omar Ashraf

---

## Project Structure

```
markestate_full/
├── backend/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── ingestion_agent.py       # Layer 1: CSV/Excel parsing & feature engineering
│   │   ├── clustering_agent.py      # Layer 2: K-Means, silhouette scoring
│   │   ├── persona_agent.py         # Layer 2: LLM buyer persona generation
│   │   ├── channel_agent.py         # Layer 3: Market research & channel budgets
│   │   ├── strategy_agent.py        # Layer 3: Ad copy & messaging strategy
│   │   ├── campaign_agent.py        # Layer 4: Week-by-week campaign planning
│   │   ├── analytics_agent.py       # Layer 4: ROI, revenue & conversion forecasting
│   │   └── visualization_agent.py   # Chart-ready data for the frontend
│   ├── orchestrator.py              # Coordinates all 8 agents in sequence
│   ├── main.py                      # FastAPI app (CORS, /pipeline/*, /agents/*)
│   ├── requirements.txt
│   └── .env.example                 # Copy to .env and add your API key
└── frontend/
    ├── src/
    │   ├── api.js                   # All backend calls in one place
    │   ├── data.js                  # Static content (agents info, pipeline docs)
    │   ├── App.jsx                  # Page router
    │   └── components/
    │       ├── Navbar.jsx
    │       ├── Overview.jsx         # Hero, stats, problem/solution
    │       ├── Pipeline.jsx         # 4-layer architecture diagram
    │       ├── Agents.jsx           # 8-agent interactive grid
    │       ├── Demo.jsx             # Live pipeline — upload CSV, watch agents run
    │       └── Metrics.jsx          # Evaluation framework & risk table
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── .env.example                 # Copy to .env, set VITE_API_URL
```

---

## Quick Start

### Step 1 — Backend

```bash
cd backend

python3 -m venv venv

source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key (optional — agents fall back to rule-based if missing)
cp .env.example .env
# Edit .env:  ANTHROPIC_API_KEY=sk-ant-...

# Start the API
uvicorn main:app --reload
# → running at http://localhost:8000
# → docs at  http://localhost:8000/docs
```

### Step 2 — Frontend

```bash
cd frontend

# Set the backend URL
cp .env.example .env
# .env already contains:  VITE_API_URL=http://localhost:8000

# Install and run
npm install
npm run dev
# → running at http://localhost:5173
```

### Step 3 — Run the pipeline

1. Open **http://localhost:5173**
2. Go to the **Demo** tab
3. Click **Check Backend** — should show green "Backend connected"
4. Upload a `.csv` or `.xlsx` file with your real estate units
5. Choose campaign duration (4 / 8 / 12 weeks)
6. Click **Run Pipeline →**
7. Watch all 8 agents process live
8. Results appear: clusters, personas, campaign plan, ROI forecast, scenario comparison

---

## CSV Format

Your dataset should have columns matching (flexible — common aliases are mapped automatically):

| Column | Description | Example |
|--------|-------------|---------|
| `unit_id` | Unique identifier | U001 |
| `location` | City / region | Cairo, North Coast |
| `price` | Total price in EGP | 2500000 |
| `area` | Size in sqm | 120 |
| `view` | View type | Sea, Garden, City |
| `quality` | Finishing level | Luxury, Standard |
| `delivery_year` | Handover year | 2026 |
| `discount` | Discount % | 5 |
| `project_name` | Compound name | Palm Hills |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Backend health check |
| POST | `/pipeline/run?weeks=8` | Start full pipeline (multipart CSV) |
| GET | `/pipeline/status/{job_id}` | Poll pipeline progress |
| GET | `/pipeline/result/{job_id}` | Fetch final results |
| POST | `/agents/ingest` | Run ingestion agent only |
| POST | `/agents/cluster` | Run clustering agent only |
| POST | `/agents/persona` | Run persona agent only |
| POST | `/agents/channel` | Run channel/research agent only |
| POST | `/agents/strategy` | Run strategy agent only |
| POST | `/agents/campaign` | Run campaign agent only |
| POST | `/agents/analytics` | Run analytics agent only |

Interactive API docs: **http://localhost:8000/docs**

---

## Without an API Key

All agents work without an Anthropic API key using rule-based fallbacks:
- **PersonaAgent** → uses predefined persona templates per cluster label
- **StrategyAgent** → uses predefined messaging templates + ad copy templates

To enable LLM-powered outputs, add your key to `backend/.env`.
