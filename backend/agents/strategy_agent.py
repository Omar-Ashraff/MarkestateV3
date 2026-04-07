"""
Strategy Agent
--------------
For each buyer persona, asks the LLM to write:
  • Three messaging angles  (emotional / rational / lifestyle)
  • Platform-specific ad copy (Facebook, Instagram, 30-sec video script)
  • Budget split across channels
  • Content pillars and a primary CTA
Falls back to a minimal generic strategy if the LLM call fails.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class StrategyAgent:

    def run(self, personas: list[dict], market_report: dict) -> list[dict]:
        ch_recs    = market_report.get("channel_recommendations", {})
        strategies = []
        for persona in personas:
            try:
                strat = self._llm_strategy(persona, ch_recs)
            except Exception:
                strat = self._fallback_strategy(persona, ch_recs)
            strategies.append(strat)
        return strategies

    # ── LLM path ─────────────────────────────────────────────────────────────

    def _llm_strategy(self, persona: dict, ch_recs: dict) -> dict:
        name = persona.get("name", "Buyers")
        rec  = ch_recs.get(name, {})
        ch1  = rec.get("primary",   "Instagram")
        ch2  = rec.get("secondary", "Facebook")
        ch3  = rec.get("tertiary",  "Google Ads")

        prompt = f"""You are a real estate marketing copywriter for the Egyptian market.

BUYER PERSONA:
  Name         : {name}
  Age range    : {persona.get("age_range", "30-45")}
  Income level : {persona.get("income_level", "Upper Middle Class")}
  Description  : {persona.get("description", "")}
  Motivations  : {", ".join(persona.get("motivations", []))}
  Budget range : {persona.get("budget_range", "")}
  Key message  : {persona.get("key_message", "")}

RECOMMENDED CHANNELS: {ch1}, {ch2}, {ch3}

Return ONLY a JSON object with these exact fields:
{{
  "persona_name"      : "{name}",
  "cluster_id"        : {persona.get("cluster_id", 0)},
  "messaging_angles"  : {{
    "emotional" : "Emotional appeal — max 12 words",
    "rational"  : "ROI / value message — max 12 words",
    "lifestyle" : "Aspiration / lifestyle line — max 12 words"
  }},
  "facebook_ad"        : "Facebook body copy, 80-100 words, ends with CTA",
  "instagram_caption"  : "Instagram caption, 40-50 words, emojis + 5 hashtags",
  "video_script"       : "30-second script: [0-5s hook] [5-20s benefit] [20-30s CTA]",
  "channels"           : ["{ch1}", "{ch2}", "{ch3}"],
  "budget_allocation"  : {{"{ch1}": 40, "{ch2}": 30, "{ch3}": 20, "WhatsApp/Email": 10}},
  "content_pillars"    : ["pillar 1", "pillar 2", "pillar 3"],
  "cta"                : "Primary call-to-action text (5-7 words)"
}}
No extra text — valid JSON only."""

        raw   = run_llm(prompt, max_tokens=900)
        strat = parse_json_from_llm(raw)

        # Guarantee essential keys are present
        strat["persona_name"] = name
        strat["cluster_id"]   = persona.get("cluster_id", 0)
        return strat

    # ── Fallback ─────────────────────────────────────────────────────────────

    @staticmethod
    def _fallback_strategy(persona: dict, ch_recs: dict) -> dict:
        """Used only when the LLM call fails. Returns a minimal generic strategy."""
        name = persona.get("name", "Buyers")
        rec  = ch_recs.get(name, {})
        ch1  = rec.get("primary",   "Instagram")
        ch2  = rec.get("secondary", "Facebook")
        ch3  = rec.get("tertiary",  "Google Ads")

        return {
            "persona_name": name,
            "cluster_id":   persona.get("cluster_id", 0),
            "messaging_angles": {
                "emotional": f"Your dream home, designed for {name}.",
                "rational":  "Prime location. Flexible payment. Strong ROI.",
                "lifestyle": "Live where ambition meets comfort.",
            },
            "facebook_ad": (
                f"Discover properties crafted for {name}. Premium quality, unbeatable value, "
                "flexible payment plans. Book your free consultation today."
            ),
            "instagram_caption": (
                f"Your dream home is closer than you think ✨ "
                f"Exclusive properties for {name}. Flexible payments. Link in bio! "
                "#RealEstateEgypt #NewCairo #DreamHome #PropertyInvestment #NorthCoast"
            ),
            "video_script": (
                f"[0-5s] Looking for your perfect home? "
                f"[5-20s] Premium units in prime locations with flexible plans for {name}. "
                "[20-30s] Limited units available — visit us today!"
            ),
            "channels":          [ch1, ch2, ch3],
            "budget_allocation": {ch1: 40, ch2: 30, ch3: 20, "WhatsApp/Email": 10},
            "content_pillars":   ["Property showcase", "Investment value", "Lifestyle aspiration"],
            "cta":               "Book Your Free Consultation Now",
        }
