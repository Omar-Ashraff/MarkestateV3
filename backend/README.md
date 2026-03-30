# Real Estate AI Multi-Agent System

An 8-agent pipeline combining **traditional ML clustering** and **RAG-powered market research**
to produce a complete real estate marketing strategy from raw unit data.

## Two Core Technical Modules

### 1. Traditional ML Clustering  (`ml/clustering_model.py`)
Tries KMeans, DBSCAN, and Agglomerative — picks best by Silhouette Score.
Features: price/sqm, area, bedrooms, floor ratio, sea view flag, zone, payment terms.

```
Cluster 0  [Mid-range]  26 units (54%)  Avg 4.7M EGP  | New Cairo 2BRs
Cluster 1  [Luxury]      7 units (15%)  Avg 16.8M EGP | Villas/Townhouses
Cluster 2  [Premium]     8 units (17%)  Avg 6.8M EGP  | North Coast Sea View
```

### 2. RAG Knowledge Base  (`rag/`)
10 real Egyptian market intelligence documents in a local TF-IDF index.

| # | Document | Key Data |
|---|----------|----------|
| 1 | North Coast Demand 2024-25 | 340% YoY lead surge, 18-day avg time-on-market |
| 2 | New Cairo Investment Q1 2025 | 42k-52k EGP/sqm, 18% YoY appreciation |
| 3 | Buyer Persona Deep Dive n=2,400 | 4 personas, conversion timelines |
| 4 | Marketing Channel Performance | Meta CPL 350-800 EGP, Google 1,200-2,500 |
| 5 | Pricing & Payment Trends 2025 | Zone-by-zone EGP/sqm benchmarks |
| 6 | Developer Rankings 2024 | Emaar 85%, Palm Hills 78% absorption |
| 7 | Sheikh Zayed & 6th October | Western Cairo corridor dynamics |
| 8 | Conversion Funnel Benchmarks | 28% visit-to-reservation rate |
| 9 | ROI & Investment Returns | 7-18% gross rental yields by zone |
| 10 | EGP Devaluation Impact | 48% of buyers accelerated post-devaluation |

## File Structure

```
real_estate_ai/
├── main.py                              # Entry point
├── llm_client.py                        # Shared Groq + Instructor client
├── requirements.txt
├── .env.example
├── data/
│   └── sample_units.py                  # 48 real Egyptian units, 9 zones
├── ml/
│   └── clustering_model.py              # KMeans / DBSCAN / Agglomerative
├── rag/
│   ├── knowledge_base.py                # 10 market intelligence documents
│   └── retriever.py                     # TF-IDF semantic search
├── models/
│   └── schemas.py                       # Pydantic output schemas
└── agents/
    ├── orchestrator_agent.py            # Agent 1: Central Brain
    ├── ingestion_agent.py               # Data loading & validation
    ├── clustering_agent.py              # ML clustering + LLM persona labeling
    ├── market_research_agent_rag.py     # RAG-powered market intelligence
    ├── market_intelligence_agent.py     # Agent 2
    ├── customer_persona_agent.py        # Agent 3
    ├── product_intelligence_agent.py    # Agent 4
    ├── strategy_optimization_agent.py   # Agent 5
    ├── campaign_planning_agent.py       # Agent 6
    ├── conversion_prediction_agent.py   # Agent 7
    └── performance_analytics_agent.py   # Agent 8
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env      # add GROQ_API_KEY
python main.py
```

## Test Individual Modules

```bash
python data/sample_units.py          # verify dataset
python ml/clustering_model.py        # ML clustering test (no API key needed)
python rag/retriever.py              # RAG search test (no API key needed)
python agents/ingestion_agent.py     # ingestion test
python agents/clustering_agent.py   # clustering + LLM labeling (needs key)
python agents/market_research_agent_rag.py  # full RAG agent (needs key)
```

## Upgrade RAG to Dense Embeddings

```bash
pip install sentence-transformers faiss-cpu
# Then swap TfidfVectorizer for SentenceTransformer in rag/retriever.py
# See comments inside that file for the exact swap.
```

## Add Kaggle Data

```bash
pip install kaggle
kaggle datasets search "egypt real estate"
kaggle datasets download -d <dataset-slug>
# Pass csv_path to ProjectInputs in main.py
```
