"""
Channel Agent  (Market Research — RAG)
--------------------------------------
Retrieves relevant market knowledge for each persona (TF-IDF RAG),
then asks the LLM to write a full market report with channel
recommendations for each buyer segment.
"""

from rag.knowledge_base import get_knowledge_base
from utils.llm_client import parse_json_from_llm, run_llm


class ChannelAgent:

    def run(self, personas: list[dict]) -> dict:
        kb = get_knowledge_base()

        # Step 1 – pull RAG context for every persona
        persona_contexts = {}
        for p in personas:
            name = p.get("name", "Unknown")
            persona_contexts[name] = kb.context_for_persona(
                name, p.get("dominant_location", "")
            )

        # Step 2 – pull global market context
        global_docs = kb.retrieve("Egypt real estate market trends competitors channels", top_k=5)
        global_ctx  = "\n\n".join(f"[{d['title']}]\n{d['content']}" for d in global_docs)

        # Step 3 – build the LLM prompt
        personas_summary = "\n".join(
            f"- {p.get('name','?')}: age {p.get('age_range','?')}, "
            f"{p.get('income_level','?')}, "
            f"motivations: {', '.join(p.get('motivations', []))}"
            for p in personas
        )

        # Build the channel_recommendations template so LLM knows what keys to use
        persona_names = [p.get("name", "") for p in personas]
        ch_template = ", ".join(
            f'"{n}": {{"primary": "...", "secondary": "...", "tertiary": "...", '
            f'"rationale": "...", "content_type": "...", "estimated_cpl": "EGP ..."}} '
            for n in persona_names
        )

        prompt = f"""You are a senior real estate marketing strategist for the Egyptian market.

Using the buyer personas and market intelligence below, write a market research report.

BUYER PERSONAS:
{personas_summary}

MARKET INTELLIGENCE:
{global_ctx}

Return ONLY a JSON object with this exact structure:
{{
  "demand_trends": {{
    "Cairo":       "Brief Cairo demand insight (1-2 sentences)",
    "North Coast": "Brief North Coast demand insight (1-2 sentences)",
    "overall":     "Overall market direction (1 sentence)"
  }},
  "competitor_insights": [
    "Insight 1", "Insight 2", "Insight 3"
  ],
  "channel_recommendations": {{
    {ch_template}
  }},
  "market_opportunity": "2 sentences on the biggest opportunity right now",
  "seasonal_insights": "Key seasonal timing advice (1-2 sentences)"
}}
No extra text — valid JSON only."""

        try:
            raw    = run_llm(prompt, max_tokens=1800)
            report = parse_json_from_llm(raw)
        except Exception:
            report = self._fallback_report(personas)

        # Always attach RAG snippets so the frontend can show sources
        report["rag_context"] = {
            name: ctx[:400] for name, ctx in persona_contexts.items()
        }
        return report

    # ── Fallback ─────────────────────────────────────────────────────────────

    @staticmethod
    def _fallback_report(personas: list[dict]) -> dict:
        """Used only when the LLM call fails."""
        ch_recs = {}
        for p in personas:
            name  = p.get("name", "Unknown")
            chans = p.get("preferred_channels", ["Instagram", "Facebook", "Google Ads"])
            ch_recs[name] = {
                "primary":       chans[0] if len(chans) > 0 else "Instagram",
                "secondary":     chans[1] if len(chans) > 1 else "Facebook",
                "tertiary":      chans[2] if len(chans) > 2 else "Google Ads",
                "rationale":     f"Channels aligned with {name} browsing behaviour.",
                "content_type":  "Video + Carousel",
                "estimated_cpl": "EGP 250-450",
            }
        return {
            "demand_trends": {
                "Cairo":       "Steady demand from young professionals and upgrading families.",
                "North Coast": "Seasonal premium demand peaking in Q2–Q3.",
                "overall":     "Growing market with strong digital-first buyer behaviour.",
            },
            "competitor_insights": [
                "Top developers invest heavily in Instagram and influencer campaigns.",
                "Flexible payment plans (under 10% down) are the main conversion driver.",
                "Fast WhatsApp response times significantly improve lead conversion.",
            ],
            "channel_recommendations": ch_recs,
            "market_opportunity":  "High demand for digitally discoverable properties with flexible payment plans.",
            "seasonal_insights":   "Launch North Coast campaigns March–April; Cairo runs year-round.",
        }
