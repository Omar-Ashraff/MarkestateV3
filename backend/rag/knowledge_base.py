"""
RAG Knowledge Base
------------------
In-memory TF-IDF vector store with Egypt real estate market intelligence.
Used by ChannelAgent to retrieve relevant context per buyer persona.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MARKET_DOCS = [
    {
        "id": "cairo_market_overview",
        "title": "Cairo Real Estate Market Overview 2025",
        "content": (
            "Cairo's real estate market shows strong demand in New Cairo, Sheikh Zayed, and 6th of October. "
            "Young professionals aged 25-35 drive demand for affordable units priced EGP 800K-2.5M. "
            "The market favors 1-3 bedroom units with modern amenities and low down payments. "
            "Instagram and Facebook deliver 3x higher conversion than traditional channels. "
            "Google Ads perform well for bottom-funnel intent-driven conversion. "
            "Demand is year-round, peaking in September and January for Cairo properties."
        ),
        "tags": ["cairo", "market", "demand", "young professionals", "affordable"],
    },
    {
        "id": "north_coast_market",
        "title": "North Coast Real Estate Trends 2025",
        "content": (
            "North Coast properties see 65% of annual sales in Q2-Q3 (April-September summer season). "
            "Luxury sea view units above EGP 5M target high-net-worth investors and families. "
            "Buyers are typically aged 35-55 in the upper-income segment. "
            "Instagram Reels and YouTube ads drive highest engagement. "
            "WhatsApp campaigns achieve 40% open rates for this segment. "
            "Cityscape Egypt exhibition in October is a top sales event. "
            "LinkedIn reaches corporate buyers and senior executives effectively."
        ),
        "tags": ["north coast", "luxury", "seasonal", "investors", "sea view"],
    },
    {
        "id": "young_professionals_segment",
        "title": "Young Professional Buyer Segment Analysis",
        "content": (
            "Young professionals (26-35) are the fastest-growing real estate segment. "
            "They prefer Cairo urban locations, EGP 800K-2.5M price range, 5-10% down payment installment plans. "
            "Key motivators: investment value, proximity to work, lifestyle amenities, smart home features. "
            "Best channels: Instagram Stories and Reels, LinkedIn for premium brands, TikTok for awareness. "
            "Google Search for purchase intent. Content: urban lifestyle, ROI projections, flexible payment plans. "
            "Average research-to-purchase timeline is 3-6 months. "
            "They respond well to digital-first experiences, virtual tours, and instant WhatsApp replies."
        ),
        "tags": ["young professionals", "cairo", "affordable", "instagram", "linkedin", "installment"],
    },
    {
        "id": "growing_families_segment",
        "title": "Growing Families Real Estate Preferences",
        "content": (
            "Growing families (30-45) prioritize space, safety, proximity to schools, and green areas. "
            "Prefer garden view or city view units with 3+ bedrooms, priced EGP 1.5M-4M. "
            "Also interested in mid-range North Coast summer homes for families. "
            "Key channels: Facebook (primary platform for this demographic), Google Display, YouTube pre-roll. "
            "Content emphasizes: family safety, school proximity, community features, garden spaces. "
            "WhatsApp follow-up converts very well after initial inquiry. "
            "Average decision timeline is 6-12 months. Cashback offers and delayed payment plans resonate strongly."
        ),
        "tags": ["families", "facebook", "garden", "cairo", "community", "safety", "schools"],
    },
    {
        "id": "investors_segment",
        "title": "Real Estate Investor Profile and Behavior",
        "content": (
            "Real estate investors (35-55) focus on ROI, rental yield, and capital appreciation. "
            "Interested in prime locations: New Cairo, North Coast, New Capital. Price range: EGP 2M-8M. "
            "Seek 15-25% annual appreciation and strong rental demand. "
            "Best channels: LinkedIn for corporate investors, property investment forums, Aqarmap and Bayut. "
            "WhatsApp investment groups and direct sales are highly effective. "
            "Content: ROI calculators, appreciation forecasts, comparable market analysis, developer track record. "
            "Respond well to limited-time early-bird pricing and exclusive pre-launch access."
        ),
        "tags": ["investors", "roi", "linkedin", "appreciation", "new capital", "rental yield"],
    },
    {
        "id": "luxury_buyers_segment",
        "title": "Luxury Real Estate Buyer Analysis",
        "content": (
            "Ultra-high-net-worth buyers (40+) for luxury units above EGP 6M. "
            "Primarily North Coast sea view, New Cairo ultra-premium compounds. "
            "Purchase decisions based on brand prestige, exclusivity, and lifestyle. "
            "Channels: Programmatic premium display, exclusive property exhibitions, "
            "personalized WhatsApp with dedicated sales reps, influencer partnerships. "
            "Content: drone footage, virtual tours, lifestyle imagery, celebrity testimonials. "
            "Word of mouth and referral marketing drives 40% of sales. "
            "Personal relationship with sales representative is critical to closing."
        ),
        "tags": ["luxury", "north coast", "sea view", "influencer", "premium", "exclusive", "ultra luxury"],
    },
    {
        "id": "instagram_effectiveness",
        "title": "Instagram Marketing for Real Estate Egypt",
        "content": (
            "Instagram delivers highest engagement for real estate in Egypt among 18-40 age group. "
            "Reels generate 3x more organic reach than static posts. Story ads have 1.5% average CTR. "
            "Best content: property tour videos, neighborhood highlights, resident testimonials. "
            "Optimal posting frequency: 3-5 feed posts per week, Stories daily. "
            "Target age group: 25-40. Cost per lead: EGP 200-400 for standard units. "
            "Influencer collaborations with lifestyle accounts (50K-500K followers) show 4x better results "
            "than paid ads for luxury units. Hashtags: #RealEstateEgypt #NewCairo #NorthCoast perform best."
        ),
        "tags": ["instagram", "social media", "engagement", "reels", "content", "influencer"],
    },
    {
        "id": "facebook_effectiveness",
        "title": "Facebook Advertising Real Estate Egypt",
        "content": (
            "Facebook remains dominant for family and mid-age buyers (30-50) in Egypt. "
            "Lead generation forms achieve 2.8% conversion rate. Video ads outperform images by 2x. "
            "Lookalike audiences based on past buyers yield lowest cost per acquisition. "
            "Retargeting website visitors converts at 5x the base rate. "
            "Best ad formats: Carousel for multiple units, Video for property tours, Lead Form for direct capture. "
            "Cost per lead: EGP 150-300 for standard properties. "
            "WhatsApp Click-to-Chat integration through Facebook significantly reduces friction."
        ),
        "tags": ["facebook", "families", "lead generation", "retargeting", "video", "carousel"],
    },
    {
        "id": "linkedin_effectiveness",
        "title": "LinkedIn Marketing for Real Estate",
        "content": (
            "LinkedIn is effective for corporate professionals, C-suite executives, and real estate investors. "
            "Thought leadership content (market reports, investment analysis) drives organic reach and credibility. "
            "Sponsored InMail open rate: 35-50% for real estate targeting. "
            "Job title targeting: C-suite, Directors, Senior Managers in Egypt. "
            "Cost per lead is higher (EGP 500-800) but conversion rate to sale is 2x other channels. "
            "Content: investment returns, location market analysis, lifestyle for senior professionals. "
            "Effective for luxury and investor segments, less so for first-time buyers."
        ),
        "tags": ["linkedin", "professionals", "investors", "b2b", "executives", "high value leads"],
    },
    {
        "id": "google_ads_real_estate",
        "title": "Google Ads Strategy for Real Estate Egypt",
        "content": (
            "Google Search captures high purchase-intent buyers actively researching. "
            "Top keywords: 'شقق للبيع في مصر', 'compound Cairo price', 'North Coast properties buy'. "
            "CPC range: EGP 3-15 depending on keyword competitiveness. "
            "Google Display for retargeting shows 5x ROI vs cold audience targeting. "
            "YouTube pre-roll (15 seconds non-skippable) efficiently builds brand awareness. "
            "Local SEO and Google Maps optimization is critical for compound discovery. "
            "Average cost per qualified lead via Google: EGP 800-1500. "
            "Conversion tracking should cover: WhatsApp clicks, form fills, and phone calls."
        ),
        "tags": ["google ads", "search", "high intent", "youtube", "retargeting", "seo"],
    },
    {
        "id": "competitor_landscape",
        "title": "Egyptian Real Estate Developer Competitive Analysis",
        "content": (
            "Top competitors: Palm Hills (strong brand, diverse portfolio), SODIC (premium positioning), "
            "Emaar Misr (international brand premium), Hyde Park (family-focused community), "
            "Ora Developers (luxury), Mountain View (mid-premium accessible). "
            "Key competitive advantages to highlight: flexible payment plans (low down payment under 10%), "
            "earlier delivery dates than competitors, unique amenities (smart home, coworking), "
            "better price-to-value ratio. Social proof via testimonials is increasingly important. "
            "Developer reputation and track record of delivery is a top concern for buyers post-2022."
        ),
        "tags": ["competitors", "palm hills", "sodic", "emaar", "positioning", "differentiation"],
    },
    {
        "id": "email_whatsapp_marketing",
        "title": "Email and WhatsApp Marketing Effectiveness",
        "content": (
            "WhatsApp marketing achieves 85% open rates for real estate in Egypt — highest of any channel. "
            "Broadcast lists are effective for warm leads; automated responses save 60% of sales team time. "
            "Email marketing: 22% average open rate, 3.5% click rate for real estate. "
            "Personalized email sequences (based on browsed unit type) convert 4x vs generic newsletters. "
            "Optimal drip campaign: Week 1 awareness, Week 2 amenities, Week 3 ROI angle, Week 4 urgency. "
            "SMS for event reminders and payment schedule notifications shows high engagement. "
            "WhatsApp voice notes from sales reps create high personal connection."
        ),
        "tags": ["email", "whatsapp", "nurture", "automation", "drip campaign", "open rate"],
    },
    {
        "id": "content_strategy",
        "title": "Content Marketing Strategy for Real Estate",
        "content": (
            "Video content drives 80% more engagement than static images for real estate in Egypt. "
            "Content formats by effectiveness: property tour videos, neighborhood lifestyle, "
            "ROI/investment educational content, resident testimonials, construction progress updates. "
            "Short-form video (under 60 seconds) performs best on Instagram and TikTok. "
            "Long-form content (3-5 minutes) converts well on YouTube for investors. "
            "Virtual tours (360-degree) reduce unnecessary site visits by 60% and qualify leads better. "
            "User-generated content from existing residents builds authentic social proof. "
            "Blog posts targeting SEO keywords drive low-cost organic traffic."
        ),
        "tags": ["content", "video", "virtual tour", "seo", "social proof", "tiktok", "youtube"],
    },
    {
        "id": "payment_plans_trends",
        "title": "Payment Plan Trends in Egyptian Real Estate",
        "content": (
            "Zero or 5% down payment plans show 40% higher inquiry rates than 20%+ down options. "
            "7-10 year installment plans outperform 5-year plans due to lower monthly payments. "
            "Bank mortgage integration at 15-18% interest preferred for units above EGP 3M. "
            "Developer-financed installments with no interest during construction are highly competitive. "
            "Early bird pricing (10-15% discount for first 20% of units) creates urgency and momentum. "
            "Annual payment milestones aligned with delivery reduce risk perception for cautious buyers. "
            "Investors prefer annual payment options to align with rental income cycles."
        ),
        "tags": ["payment", "installment", "affordability", "mortgage", "down payment", "developer finance"],
    },
    {
        "id": "seasonal_calendar",
        "title": "Egyptian Real Estate Seasonal Marketing Calendar",
        "content": (
            "Q1 (Jan-Mar): New year investment decisions, North Coast pre-season launch campaigns. "
            "Q2 (Apr-Jun): North Coast summer launch — highest transaction volume of the year. "
            "Q3 (Jul-Sep): Summer sales peak, North Coast Eid offers, back-to-school family units. "
            "Q4 (Oct-Dec): Year-end investment push, Cityscape Egypt exhibition in October is key. "
            "Ramadan: Reduced physical activity but high online browsing — video content performs well. "
            "Eid al-Adha: Launch special offers and payment plan promotions. "
            "January: Strong new-year motivation for first-time buyers making resolutions."
        ),
        "tags": ["seasonal", "ramadan", "eid", "north coast", "cityscape", "calendar", "q2", "summer"],
    },
]


class KnowledgeBase:
    """Simple TF-IDF knowledge base for RAG retrieval."""

    def __init__(self):
        self.docs = MARKET_DOCS
        self._vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000,
        )
        corpus = [f"{d['title']} {d['content']}" for d in self.docs]
        self._matrix = self._vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 3) -> list[dict]:
        """Return top_k most relevant documents for the query."""
        q_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self._matrix)[0]
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [
            {**self.docs[i], "relevance_score": round(float(scores[i]), 4)}
            for i in top_idx
            if scores[i] > 0.01
        ]

    def context_for_persona(self, persona_name: str, location: str = "") -> str:
        """Retrieve and format market context for a persona."""
        query = f"{persona_name} real estate Egypt {location} channels marketing strategy"
        docs = self.retrieve(query, top_k=4)
        if not docs:
            return "No specific market data found."
        return "\n\n".join(f"[{d['title']}]\n{d['content']}" for d in docs)


_kb_instance: KnowledgeBase | None = None


def get_knowledge_base() -> KnowledgeBase:
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
    return _kb_instance
