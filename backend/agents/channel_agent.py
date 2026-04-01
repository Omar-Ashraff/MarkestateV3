"""
Channel Agent  (Market Research — RAG)
--------------------------------------
For each buyer persona, retrieves relevant market intelligence from the
in-memory knowledge base (TF-IDF RAG), then uses an LLM to synthesise a
comprehensive market report with channel recommendations per persona.
"""

from rag.knowledge_base import get_knowledge_base
from utils.llm_client import parse_json_from_llm, run_llm


class ChannelAgent:

    def run(self, personas: list[dict]) -> dict:
        kb = get_knowledge_base()

        # ── 1. Per-persona RAG context ────────────────────────────────────────
        persona_contexts: dict[str, str] = {}
        for p in personas:
            name = p.get("name", "Unknown")
            persona_contexts[name] = kb.context_for_persona(
                name, p.get("dominant_location", "")
            )

            print(f"RAG context for {name} (location: {p.get('dominant_location', 'Unknown')}):")

        # ── 2. Global context for overall market trends ───────────────────────
        global_docs   = kb.retrieve("Egypt real estate market trends competitors channels", top_k=5)
        global_ctx    = "\n\n".join(f"[{d['title']}]\n{d['content']}" for d in global_docs)

        # ── 3. Build prompt ───────────────────────────────────────────────────
        personas_summary = "\n".join(
            f"- {p.get('name','?')}: age {p.get('age_range','?')}, "
            f"{p.get('income_level','?')}, "
            f"motivations: {', '.join(p.get('motivations', []))}"
            for p in personas
        )
        persona_names = [p.get("name", "") for p in personas]

        # Build a JSON template string for channel_recommendations
        ch_template = ", ".join(
            f'"{n}": {{"primary": "...", "secondary": "...", "tertiary": "...", '
            f'"rationale": "...", "content_type": "...", "estimated_cpl": "EGP ..."}} '
            for n in persona_names
        )

        prompt = f"""You are a senior real estate marketing strategist for the Egyptian market.

Based on the buyer personas and market intelligence below, generate a comprehensive market research report.

BUYER PERSONAS:
{personas_summary}

MARKET INTELLIGENCE:
{global_ctx}

Return ONLY a JSON object with EXACTLY this structure:
{{
  "demand_trends": {{
    "Cairo": "Brief Cairo demand insight (1-2 sentences)",
    "North Coast": "Brief North Coast demand insight (1-2 sentences)",
    "overall": "Overall market direction (1 sentence)"
  }},
  "competitor_insights": [
    "Insight 1 about competitors",
    "Insight 2 about differentiation",
    "Insight 3 about market gaps"
  ],
  "channel_recommendations": {{
    {ch_template}
  }},
  "market_opportunity": "2 sentences on the biggest market opportunity right now",
  "seasonal_insights": "Key seasonal campaign timing advice (1-2 sentences)"
}}

No extra text — valid JSON only."""

        try:
            raw    = run_llm(prompt, max_tokens=1800)
            report = parse_json_from_llm(raw)
        except Exception:
            report = self._fallback_report(personas)

        # ── 4. Attach truncated RAG snippets for transparency ─────────────────
        report["rag_context"] = {
            name: ctx[:400] for name, ctx in persona_contexts.items()
        }
        return report

    # ─────────────────────────────────────────────────────────────────────────
    # Fallback
    # ─────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _fallback_report(personas: list[dict]) -> dict:
        ch_recs = {}
        defaults = {
            "primary": "Instagram", "secondary": "Facebook",
            "tertiary": "Google Ads", "content_type": "Video tours + Carousel",
            "estimated_cpl": "EGP 250-450",
        }
        for p in personas:
            name   = p.get("name", "Unknown")
            chans  = p.get("preferred_channels", ["Instagram", "Facebook", "Google Ads"])
            ch_recs[name] = {
                "primary":       chans[0] if chans else defaults["primary"],
                "secondary":     chans[1] if len(chans) > 1 else defaults["secondary"],
                "tertiary":      chans[2] if len(chans) > 2 else defaults["tertiary"],
                "rationale":     f"Aligned with {name} browsing behaviour and income profile.",
                "content_type":  defaults["content_type"],
                "estimated_cpl": defaults["estimated_cpl"],
            }
        return {
            "demand_trends": {
                "Cairo":       "Strong mid-market demand driven by young professionals and upgrading families.",
                "North Coast": "Premium seasonal demand peaking Q2-Q3; investors seek sea-view assets.",
                "overall":     "Growing market with strong digital-first buyer behaviour.",
            },
            "competitor_insights": [
                "Palm Hills and SODIC are investing heavily in Instagram and influencer campaigns.",
                "Flexible payment plans (under 10% down) are the key differentiator driving inquiries.",
                "Developers with fast WhatsApp response times are capturing the highest lead conversion.",
            ],
            "channel_recommendations": ch_recs,
            "market_opportunity":  "High demand for digitally discoverable properties with flexible payment plans. First-time buyers and investors are underserved by current generic campaigns.",
            "seasonal_insights":   "Launch North Coast campaigns March-April. Cairo campaigns run year-round with peaks in September and January.",
        }
