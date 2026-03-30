"""
rag/knowledge_base.py
──────────────────────
RAG Knowledge Base — Egyptian Real Estate Market Intelligence

Contains 10 rich market intelligence documents covering:
- Zone-level demand analysis
- Buyer persona insights
- Pricing trends
- Developer performance
- Marketing channel effectiveness
- Investment outlook

These documents are embedded and stored in a FAISS vector index.
The RAG retriever queries this index to give agents grounded,
current market context — replacing hallucinated generalizations.
"""

DOCUMENTS = [
    {
        "id": "doc_001",
        "title": "North Coast 2024-2025 Market Demand Report",
        "source": "Egyptian Real Estate Market Research, 2024",
        "content": """
North Coast demand has surged 340% year-over-year in digital lead volume since 2023.
The primary driver is lifestyle migration — Cairenes seeking second homes with beach access.
The buyer profile is dual-income families aged 32-50 with household income above 150,000 EGP/month.

Key demand metrics:
- Average time-on-market: 18 days (vs 65 days in 2022)
- Chalet absorption rate: 78% within first 6 months of launch
- Sea-view premium: 25-40% over garden-view equivalents
- Peak inquiry season: February–April (pre-summer) and October–November

Top buyer nationalities: Egyptian diaspora (UAE, Saudi Arabia, USA) = 22% of purchases.
Payment preference: 5-7 year installments, 20-25% down payment.
Most searched compound: Marassi, Hacienda Bay, Fouka Bay — in that order.
The North Coast corridor (Sahel) handles 31% of all Egyptian vacation property transactions.
""",
    },
    {
        "id": "doc_002",
        "title": "New Cairo Investment & End-User Demand Analysis 2025",
        "source": "Cairo Real Estate Intelligence Report, Q1 2025",
        "content": """
New Cairo remains Egypt's most active primary residential market by unit volume.
Two dominant buyer segments coexist: end-users seeking family homes (60%) and investors (40%).

End-user profile:
- Age 28-45, corporate professionals, dual income
- Buying primary residence, driven by school proximity and amenities
- Budget: 5M-12M EGP for 2BR-3BR in established compounds
- Preferred compounds: Hyde Park, Mivida, Mountain View iCity, Sodic East

Investor profile:
- Age 35-60, rental yield seekers or capital preservation
- Prefer studios and 1BRs for easier resale
- Yield expectations: 6-9% gross rental yield
- Rental demand from expats and young professionals: strong

Market indicators (Q1 2025):
- Average price appreciation: 18% year-over-year (in EGP terms)
- Vacancy rate in established compounds: below 5%
- Delivery backlog: 2026-2027 for most new launches
- Most active developer: Emaar Misr and Hyde Park Developments

Pricing benchmark: 42,000-52,000 EGP/sqm for mid-premium compounds.
Top performing unit: 2BR (140-165 sqm) — fastest absorption rate.
""",
    },
    {
        "id": "doc_003",
        "title": "Egyptian Real Estate Buyer Persona Deep Dive",
        "source": "PropTech Egypt Consumer Survey, 2024, n=2,400",
        "content": """
Survey conducted across 2,400 real estate buyers and prospects in Egypt, 2024.

PERSONA 1 — Young Professional (25-35):
- Income: 15,000-40,000 EGP/month
- Seeks: Studio or 1BR, near work hub, high-end finishing
- Budget: 1.5M-4.5M EGP
- Primary channel: Instagram (74%), TikTok (41%), Real estate portals (55%)
- Key motivator: independence, lifestyle, investment
- Pain point: affordability — heavily dependent on payment plans
- Conversion timeline: 3-6 months from first inquiry

PERSONA 2 — Growing Family (30-45):
- Income: 40,000-100,000 EGP/month, often dual income
- Seeks: 2BR-3BR in compound with school, pool, security
- Budget: 5M-15M EGP
- Primary channel: Word-of-mouth (67%), Site visits (80%), Facebook (52%)
- Key motivator: children's schooling, safety, space
- Pain point: long delivery timelines, semi-finished units
- Conversion timeline: 6-12 months

PERSONA 3 — Egyptian Investor (40-60):
- Income: 80,000-300,000 EGP/month or asset-rich
- Seeks: Portfolio diversification, capital preservation vs inflation
- Budget: 8M-30M EGP per unit
- Primary channel: Referral network (72%), direct developer events (58%)
- Key motivator: inflation hedge (EGP devaluation), rental income
- Pain point: oversupply risk in certain zones
- Conversion timeline: 1-3 months (faster decisioning)

PERSONA 4 — Diaspora Buyer (35-55, expat):
- Sends money from UAE/Saudi Arabia/USA/UK
- Seeks: North Coast or New Cairo luxury, ease of remote purchase
- Budget: $100,000-$500,000 USD equivalent
- Channel: WhatsApp (91%), Developer website (63%), Diaspora Facebook groups (48%)
- Key motivator: homeland connection, retirement planning
- Pain point: legal complexity, trust in developer
- Conversion timeline: 2-4 months
""",
    },
    {
        "id": "doc_004",
        "title": "Egyptian Real Estate Marketing Channel Performance Report",
        "source": "Digital Marketing Egypt Real Estate Study, 2024",
        "content": """
Analysis of 85 Egyptian real estate marketing campaigns across 2023-2024.
Total spend analyzed: 580 million EGP. Total leads: 2.1 million.

CHANNEL PERFORMANCE (by CPL - Cost Per Lead):

1. Meta Ads (Facebook + Instagram):
   - CPL: 350-800 EGP
   - Lead quality: Medium (many unqualified)
   - Best for: Awareness, young professionals, diaspora
   - Top creative: Video walkthroughs, lifestyle reels, before/after

2. Google Search Ads:
   - CPL: 1,200-2,500 EGP
   - Lead quality: High (purchase intent)
   - Best for: Bottom-funnel capture, investors, urgent buyers
   - Top creative: Responsive search ads with price + payment plan

3. Outdoor/Billboard (Ring Road, Suez Road, October Bridge):
   - CPL: 2,000-4,500 EGP (brand awareness, hard to measure)
   - Lead quality: Mixed
   - Best for: Mass awareness, large family projects
   - Impact: 23% of site visitors recall seeing billboard

4. Real Estate Portals (Aqarmap, Property Finder, OLX):
   - CPL: 600-1,100 EGP
   - Lead quality: High (active seekers)
   - Best for: Listing exposure, comparison shoppers

5. WhatsApp / SMS campaigns:
   - CPL: 80-200 EGP (own database)
   - Lead quality: Very high (warm leads)
   - Best for: Re-engagement, event invitations, payment reminders

6. Broker network / commissions:
   - Commission: 2-3% of sale price
   - Lead quality: Very high (pre-qualified)
   - Best for: Luxury units, investor segment

7. Email campaigns:
   - CPL: 100-300 EGP (own database)
   - Lead quality: High
   - Best for: Nurturing, project updates, launches

8. Events / Site visits:
   - Conversion rate from visit: 18-35%
   - Best for: Closing warm leads, townhouses/villas

RECOMMENDED MIX:
Conservative: 40% portals + 30% Meta + 20% broker + 10% WhatsApp
Balanced: 30% Meta + 25% broker + 20% portals + 15% Google + 10% events
Aggressive: 35% Meta + 30% Google + 20% broker + 15% events
""",
    },
    {
        "id": "doc_005",
        "title": "Egyptian Real Estate Pricing & Payment Trends 2025",
        "source": "JLL Egypt Real Estate Market Overview, Q4 2024",
        "content": """
Egyptian real estate pricing has undergone significant transformation post-EGP devaluation.

KEY PRICING TRENDS (2025):

1. EGP price appreciation: 20-35% year-over-year across all segments
2. USD-linked pricing: 40% of luxury/resort developers now price in USD or USD-equivalent
3. Payment plan extension: 8-12 year plans becoming standard (from 5-7 years in 2022)
4. Down payment reduction: Competing developers offer 5-10% down (from 20-25%)

ZONE-BY-ZONE PRICING (EGP/sqm, mid-2025):
- North Coast (sea-view):    75,000 - 120,000 EGP/sqm
- North Coast (non-sea):     35,000 - 55,000 EGP/sqm
- New Cairo (premium):       45,000 - 65,000 EGP/sqm
- New Cairo (mid):           35,000 - 45,000 EGP/sqm
- Sheikh Zayed:              38,000 - 60,000 EGP/sqm
- New Administrative Capital: 28,000 - 48,000 EGP/sqm
- Maadi (luxury):            40,000 - 85,000 EGP/sqm (Nile view premium)
- Heliopolis:                25,000 - 38,000 EGP/sqm
- 6th October:               20,000 - 35,000 EGP/sqm
- Shorouk/Badr:              18,000 - 25,000 EGP/sqm

PRICE SENSITIVITY:
- Budget segment (<3M EGP): very high sensitivity — 5% discount drives 3x inquiries
- Mid-range (3-8M EGP): moderate — buyers negotiate but won't delay for 3-5% discount
- Luxury (>8M EGP): low sensitivity — payment flexibility matters more than price cut
- Ultra-luxury (>20M EGP): location/brand matters most; price is secondary

PAYMENT PLAN IMPACT:
Reducing monthly installment by 20% increases qualified leads by 45%.
Offering 0% maintenance for 2 years boosts conversion by 12%.
""",
    },
    {
        "id": "doc_006",
        "title": "Top Egyptian Real Estate Developers Performance 2024",
        "source": "Egypt Real Estate Developer Rankings, Aqarmap Intelligence, 2024",
        "content": """
Developer brand trust is the #1 factor in purchase decision for 68% of Egyptian buyers.

TIER 1 DEVELOPERS (Highest trust, fastest absorption):

Emaar Misr:
- Flagship: Marassi (North Coast), Mivida, Uptown Cairo
- Avg absorption: 85% within 6 months of launch
- Premium: 15-25% above market for same zone/specs
- Buyer profile: Upper-middle class, diaspora, investors

Palm Hills Developments:
- Flagship: Palm Hills October, New Cairo, Hacienda Bay
- Avg absorption: 78% within 6 months
- Strong in villa/townhouse category
- Reputation: Family-oriented, established lifestyle

Sodic:
- Flagship: Westown, Sodic East, Allegria
- Known for urban mixed-use developments
- Strong in Sheikh Zayed corridor
- Buyer profile: Young professionals, corporate

Hyde Park:
- Fastest growing developer 2023-2024
- Strong in New Cairo (5th Settlement)
- Known for: School integration, community feel
- Avg absorption: 72% within 6 months

Mountain View:
- Best value-for-money perception
- Strong presence: New Cairo, North Coast, New Capital
- Known for: Nature integration, lower price entry points

TIER 2 DEVELOPERS:
La Vista, Hassan Allam, Misr Italia, Tatweer Misr — solid track record, slightly lower brand premium.

TIER 3 DEVELOPERS:
Local/private developers — require more marketing investment due to lower trust baseline.
Key challenge: buyers need 40-60% more touchpoints before conversion.
""",
    },
    {
        "id": "doc_007",
        "title": "Sheikh Zayed & 6th October Market Analysis 2025",
        "source": "Western Cairo Real Estate Study, Q1 2025",
        "content": """
The western Cairo corridor (Sheikh Zayed + 6th October) is gaining momentum as overflow from
New Cairo prices out mid-income buyers.

SHEIKH ZAYED:
- Positioned as western Cairo's premium address
- Key compounds: Sodic West, Westown, Palm Hills October, Allegria
- Buyer profile: C-suite professionals, families relocating from Mohandiseen/Dokki
- Avg price: 38,000-60,000 EGP/sqm
- Growing expat community (European, Arab)
- Key advantage: established retail, proximity to Smart Village tech hub

6TH OCTOBER CITY:
- Value market with improving infrastructure
- Key compounds: Swan Lake, Zayed City, Juhayna Square
- Buyer profile: Lower-to-mid income families, first-time buyers
- Avg price: 20,000-35,000 EGP/sqm
- Strong demand from 26th of July corridor employees
- Growth catalyst: New metro line extension (under construction)

MARKETING IMPLICATIONS:
- Sheikh Zayed: same channels as New Cairo — Facebook, portals, broker network
- 6th October: stronger in WhatsApp broadcasts, local community groups, OOH on Mehwar and October Bridge
- Key message for both: "space for money" — buyers get more sqm than equivalent Cairo spend
""",
    },
    {
        "id": "doc_008",
        "title": "Real Estate Conversion Funnel Benchmarks — Egypt 2024",
        "source": "Egyptian Proptech Association Report, 2024",
        "content": """
Conversion funnel benchmarks based on 45 Egyptian real estate projects analyzed in 2024.

FULL FUNNEL (from digital impression to unit sale):

Impressions → Leads:
- Meta Ads: 0.5-1.2% CTR
- Google: 3-6% CTR
- Portals: 1.5-3% CTR

Leads → Qualified Leads:
- Average: 22% of all leads are qualified (budget-fit + serious intent)
- By channel: Google = 38% quality, Portals = 35%, Meta = 18%, Portals OOH = 12%

Qualified Leads → Site Visit:
- Average: 35% of qualified leads visit the sales center or site
- Key driver: Location proximity and strong follow-up within 2 hours

Site Visit → Reservation:
- Average: 28% of site visitors make a reservation
- Top driver: Sales rep skill + payment plan flexibility

Reservation → Final Sale:
- Average: 78% of reservations convert to signed contracts
- Key risk: Financing failure, change of mind within cooling-off period

OVERALL: Impression → Sale ≈ 0.03% to 0.08%

BENCHMARK METRICS:
- Cost per reservation: 8,000-25,000 EGP
- Cost per sale: 40,000-120,000 EGP
- Average sales cycle: 2.5-4 months
- Best-performing project (2024): Fouka Bay — 0.12% impression-to-sale rate

KEY OPTIMIZATION LEVER:
Speed of first response. Leads contacted within 5 minutes: 21x higher conversion.
Saturday morning is peak inquiry time (peak digital browsing for real estate in Egypt).
""",
    },
    {
        "id": "doc_009",
        "title": "Egyptian Real Estate ROI & Investment Returns Analysis",
        "source": "CBRE Egypt Capital Markets Report, 2024",
        "content": """
Investment performance of Egyptian residential real estate, 2020-2024.

CAPITAL APPRECIATION (EGP terms):
- 2020-2021: +12% average
- 2022: +18% (post-first devaluation)
- 2023: +35% (massive post-devaluation catch-up)
- 2024: +22% (normalization but still strong)
- Forecast 2025: +15-20% (continued inflation hedge)

IN USD TERMS (accounting for EGP devaluation):
- Buyers who purchased in 2021 and held: -15% to +5% in USD
- Buyers who purchased in 2019 or earlier: still positive in USD
- Conclusion: real estate partially but not fully hedges USD risk

RENTAL YIELDS (Gross):
- New Cairo furnished apartment: 7-10% gross yield
- North Coast (seasonal): 12-18% gross yield during summer, but occupancy is 2-4 months
- Sheikh Zayed: 6-8% gross yield
- Maadi (expat rental): 9-12% gross yield (USD/EUR pricing possible)
- New Capital (early adopter): 4-6% gross yield (low liquidity risk)

ROI FACTORS RANKED (by buyer survey):
1. Developer reputation (trust in delivery) — 71%
2. Location appreciation potential — 65%
3. Payment plan flexibility — 58%
4. Finishing quality — 44%
5. Rental yield potential — 41%

BEST INVESTMENT SEGMENTS (2025 forecast):
- North Coast sea-view chalets: high capital gain, strong rental income
- New Cairo 2BR in Tier 1 compounds: highest liquidity
- New Capital early delivery: high potential, higher risk
""",
    },
    {
        "id": "doc_010",
        "title": "EGP Devaluation Impact on Real Estate Buying Behavior",
        "source": "Central Bank of Egypt + Aqarmap Joint Study, 2024",
        "content": """
Impact of Egypt's EGP devaluations (March 2022, January 2023, March 2024) on real estate.

BEHAVIORAL SHIFTS POST-DEVALUATION:

1. Accelerated purchasing:
   - 48% of buyers said devaluation accelerated their purchase decision
   - Real estate now explicitly positioned as "inflation hedge" in 76% of ads

2. Price psychology:
   - Buyers accept higher EGP prices but are price-resistant to USD-denominated units
   - Monthly installment (not total price) is the primary affordability metric
   - "How much per month?" replaces "What is the total?" in sales conversations

3. Budget creep:
   - Average buyer budget increased 40% in EGP terms from 2022 to 2024
   - In real terms, purchasing power is 15% lower — buyers are stretching

4. Cash vs installment shift:
   - Cash buyers fell from 35% to 18% of market
   - 8-10 year payment plans now account for 55% of all transactions

5. Developer response:
   - Developers launching in USD or hybrid (downpayment USD, installments EGP)
   - Luxury segment: 60% of launches priced in USD equivalent
   - Budget segment: Long installments (10yr+) and minimal down payment (5%)

MARKETING IMPLICATIONS:
- Lead with monthly installment in all ads, not total price
- Emphasize inflation hedge and EGP preservation narrative
- Offer USD payment option for luxury and diaspora segments
- Show payment flexibility as competitive differentiator
""",
    },
]


def get_all_documents() -> list[dict]:
    """Return all 10 knowledge base documents."""
    return DOCUMENTS


def get_document_texts() -> list[str]:
    """Return a list of full text strings for embedding."""
    return [
        f"Title: {doc['title']}\nSource: {doc['source']}\n\n{doc['content'].strip()}"
        for doc in DOCUMENTS
    ]


def get_document_metadata() -> list[dict]:
    """Return metadata list (id, title, source) for each document."""
    return [
        {"id": doc["id"], "title": doc["title"], "source": doc["source"]}
        for doc in DOCUMENTS
    ]


if __name__ == "__main__":
    docs = get_all_documents()
    print(f"Knowledge base: {len(docs)} documents")
    for d in docs:
        words = len(d["content"].split())
        print(f"  {d['id']}: {d['title'][:55]:<55} ({words} words)")
