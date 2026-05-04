"""
Content Agent — Production-Grade Creative Generator
===================================================
The Content Agent is the last creative-production step before the
Campaign Agent schedules everything on the calendar.  It takes the
high-level strategy (messaging angles, channels, budget) produced by
the Strategy Agent and converts it into a *deployable* content kit
that a real marketing team could publish today.

For every persona it generates:

    1.  Hero ad copy variations — 3 headlines + 3 bodies for A/B
        testing on each recommended channel.  Short headlines for
        Google Search, longer bodies for Facebook lead-gen, captions
        with emojis & hashtags for Instagram, professional tone for
        LinkedIn, ultra-short for TikTok, conversational for WhatsApp.

    2.  Two video scripts — a 30-second hero cut and a 15-second
        short-form cut tuned for Reels / TikTok.  Each script comes
        with shot-by-shot direction (visual + voiceover + on-screen
        text) so the production team can hand it to an editor without
        re-briefing.

    3.  Targeting list — concrete Meta / Google audience parameters
        (age band, location radius, interests, behaviours, lookalike
        seeds) that a media buyer can paste into Ads Manager.

    4.  Hashtag portfolio — broad, niche, branded, and local
        (Arabic + English) — separated by tier so the social media
        manager isn't guessing.

    5.  Email & WhatsApp templates — subject lines + body for a 4-step
        nurture drip, plus 3 WhatsApp broadcast variants in Egyptian
        colloquial Arabic for warm leads.

    6.  Compliance flags — short list of claims that must be checked
        with the developer's legal team (delivery dates, ROI promises,
        comparative competitor claims) before publishing.

How the agent works
-------------------
- It accepts whatever the Strategy Agent already produced (channels,
  messaging angles, budget allocation, content pillars, CTA) so
  nothing is regenerated unnecessarily — the Content Agent
  *complements* the Strategy Agent, never overrides it.
- Each persona is generated independently with explicit
  differentiation prompts so the LLM cannot lazily reuse copy across
  segments.
- Output is strict JSON, validated by `parse_json_from_llm`, with
  defensive defaults so the pipeline cannot crash on a malformed
  LLM response.
- 100% free LLM by design — uses `utils.llm_client.run_llm` which
  prefers Anthropic Claude only if a key is set and otherwise falls
  back to Groq's free Llama-3.3-70B (already wired in this project).

Why this is useful
------------------
The Strategy Agent answers "what should we say and where?".  The
Content Agent answers "show me exactly what to publish on Monday."
That gap is where most real-estate marketing automation projects fail
— they output strategy decks instead of deployable assets.  By
splitting the two responsibilities, Markestate hands the developer a
fully-loaded content library indexed by persona, channel, and format,
ready to drop into Meta Business Suite or HubSpot.
"""

from __future__ import annotations

import json
from typing import Any

from utils.llm_client import parse_json_from_llm, run_llm


class ContentAgent:
    """Generates a production-ready content kit per persona."""

    # Cap inputs so the LLM context never explodes
    _MAX_UNIT_CONTEXT = 8

    def run(
        self,
        strategies: list[dict],
        personas: list[dict],
        market_report: dict | None = None,
        units: list[dict] | None = None,
    ) -> list[dict]:
        """Build one content kit per (persona, strategy) pair.

        Returns a list of dicts shaped like:

            {
                "persona_name": "...",
                "cluster_id":   0,
                "ad_variations": {...},
                "video_scripts": {...},
                "targeting":     {...},
                "hashtags":      {...},
                "email_drip":    [...],
                "whatsapp_templates": [...],
                "compliance_flags":   [...],
                "publishing_calendar_hint": "..."
            }
        """
        market_report = market_report or {}
        units = units or []

        # Build a tiny exemplar list of units so the LLM can drop concrete
        # project names / prices into the copy.  Pass a curated slice — the
        # full unit list would blow context length.
        unit_exemplars = self._unit_exemplars(units)

        kits: list[dict] = []
        already_used_headlines: list[str] = []

        for i, strategy in enumerate(strategies):
            persona = self._match_persona(strategy, personas, i)
            kit = self._generate_kit(
                strategy=strategy,
                persona=persona,
                market_report=market_report,
                unit_exemplars=unit_exemplars,
                avoid_headlines=already_used_headlines,
            )
            # Track headlines so the next persona can be told "do not reuse"
            for ch_block in kit.get("ad_variations", {}).values():
                already_used_headlines.extend(ch_block.get("headlines", [])[:3])
            kits.append(kit)
        return kits

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _match_persona(strategy: dict, personas: list[dict], idx: int) -> dict:
        """Find the persona that goes with this strategy."""
        target_name = strategy.get("persona_name")
        if target_name:
            for p in personas:
                if p.get("name") == target_name:
                    return p
        if idx < len(personas):
            return personas[idx]
        return {}

    @staticmethod
    def _unit_exemplars(units: list[dict]) -> list[dict]:
        """Pick a small spread of representative units for the prompt."""
        if not units:
            return []
        # Sort by price and take evenly spaced samples so we get
        # entry / mid / luxury exemplars, not just the first 8.
        sorted_units = sorted(units, key=lambda u: u.get("price", 0))
        n = len(sorted_units)
        if n <= ContentAgent._MAX_UNIT_CONTEXT:
            sample = sorted_units
        else:
            step = max(1, n // ContentAgent._MAX_UNIT_CONTEXT)
            sample = sorted_units[::step][:ContentAgent._MAX_UNIT_CONTEXT]
        return [
            {
                "unit_id":       u.get("unit_id"),
                "project_name":  u.get("project_name"),
                "location":      u.get("location"),
                "price":         u.get("price"),
                "area":          u.get("area"),
                "view":          u.get("view"),
                "quality":       u.get("quality"),
                "delivery_year": u.get("delivery_year"),
                "discount":      u.get("discount"),
            }
            for u in sample
        ]

    def _generate_kit(
        self,
        *,
        strategy: dict,
        persona: dict,
        market_report: dict,
        unit_exemplars: list[dict],
        avoid_headlines: list[str],
    ) -> dict[str, Any]:
        """Run the LLM for a single persona and return a parsed kit."""

        name = persona.get("name", strategy.get("persona_name", "Buyers"))
        channels = strategy.get("channels", []) or ["Instagram", "Facebook", "Google Ads"]
        budget = strategy.get("budget_allocation", {})
        angles = strategy.get("messaging_angles", {})
        pillars = strategy.get("content_pillars", [])
        primary_cta = strategy.get("cta", "Book your tour today")

        # Pull market opportunity for context (so the copy is timely)
        opportunity = market_report.get("market_opportunity", "")
        seasonal = market_report.get("seasonal_insights", "")

        ch_recs = market_report.get("channel_recommendations", {})
        primary_channel = ch_recs.get(name, {}).get("primary", channels[0] if channels else "Instagram")

        # Build the dynamic ad-variations template — one block per channel
        ad_var_template = ",\n    ".join(
            f'"{c}": {{'
            f'"headlines":   ["headline 1 (≤8 words)", "headline 2", "headline 3"], '
            f'"bodies":      ["body 1 tuned to {c}", "body 2", "body 3"], '
            f'"cta_button":  "Short CTA button text (2-4 words)"'
            f'}}'
            for c in channels
        )

        avoid_block = ""
        if avoid_headlines:
            avoid_block = (
                "\nAVOID reusing or paraphrasing these headlines (they belong to other personas):\n  - "
                + "\n  - ".join(h for h in avoid_headlines if h)[:1500]
            )

        units_block = json.dumps(unit_exemplars, ensure_ascii=False, indent=2) if unit_exemplars else "(no units provided — use generic project descriptors)"

        prompt = f"""You are a senior real-estate marketing creative director for the Egyptian market. Write deployable copy in Egyptian style — tone is warm, confident, locally idiomatic. You may mix Arabic phrases (in Latin script, e.g. "el delivery", "tamen") where natural.

PERSONA:
  name         : {name}
  age range    : {persona.get("age_range", "30-45")}
  income       : {persona.get("income_level", "Upper Middle Class")}
  description  : {persona.get("description", "")}
  motivations  : {", ".join(persona.get("motivations", []))}
  budget       : {persona.get("budget_range", "")}
  key message  : {persona.get("key_message", "")}
  location     : {persona.get("dominant_location", "Cairo")}

STRATEGY (already decided — do not contradict):
  channels             : {channels}
  budget allocation    : {budget}
  messaging angles     : {angles}
  content pillars      : {pillars}
  primary CTA          : "{primary_cta}"
  primary channel      : {primary_channel}

MARKET CONTEXT (use to make copy timely):
  market opportunity   : {opportunity}
  seasonal angle       : {seasonal}

REPRESENTATIVE UNITS (drop real project names / prices into copy where possible):
{units_block}
{avoid_block}

PRODUCE A FULL CONTENT KIT.  Strict JSON only — no markdown, no commentary.

Required JSON shape (fill every field, never leave nulls):

{{
  "ad_variations": {{
    {ad_var_template}
  }},
  "video_scripts": {{
    "hero_30s": {{
      "hook":            "0-5s line that stops the scroll",
      "value":           "5-20s benefit statement",
      "cta":             "20-30s call to action",
      "shot_list": [
        {{ "time": "0-5s",   "visual": "what we see", "voiceover": "what's said", "on_screen": "text overlay" }},
        {{ "time": "5-15s",  "visual": "...",          "voiceover": "...",          "on_screen": "..." }},
        {{ "time": "15-25s", "visual": "...",          "voiceover": "...",          "on_screen": "..." }},
        {{ "time": "25-30s", "visual": "...",          "voiceover": "...",          "on_screen": "..." }}
      ]
    }},
    "short_15s": {{
      "hook":      "0-3s ultra-fast hook for Reels/TikTok",
      "punchline": "3-12s payoff",
      "cta":       "12-15s CTA",
      "trending_audio_suggestion": "1 short suggestion for trending audio direction"
    }}
  }},
  "targeting": {{
    "meta_ads": {{
      "age_min":         <int>,
      "age_max":         <int>,
      "locations":       ["specific Egyptian city / district names"],
      "interests":       ["6-10 Meta ad interests this persona has"],
      "behaviours":      ["3-5 Meta behaviours: e.g. 'frequent travellers', 'engaged shoppers'"],
      "lookalike_seeds": ["3 lookalike-source ideas: e.g. 'past 90-day inquirers', 'compound newsletter subscribers'"]
    }},
    "google_ads": {{
      "search_keywords":   ["10-15 high-intent EN+AR search keywords for this persona"],
      "negative_keywords": ["6-10 negatives to block waste"],
      "audience_signals":  ["3 Google in-market / affinity audiences"]
    }},
    "linkedin_ads_optional": {{
      "job_titles":   ["if persona is investor/luxury — list 6 titles, else empty array"],
      "industries":   ["if applicable, else empty array"],
      "seniorities":  ["if applicable, else empty array"]
    }}
  }},
  "hashtags": {{
    "broad":   ["8 broad reach hashtags, mix EN/AR"],
    "niche":   ["8 niche, persona-specific hashtags"],
    "branded": ["3 branded hashtags the developer can own"],
    "local":   ["6 location-specific hashtags for Egypt / Cairo / North Coast etc."]
  }},
  "email_drip": [
    {{ "step": 1, "send_after_days": 0, "subject": "subject (≤9 words, curiosity-driven)", "preheader": "preheader text (≤14 words)", "body": "100-140 words, warm Egyptian tone, ends with the primary CTA" }},
    {{ "step": 2, "send_after_days": 3, "subject": "...",                                   "preheader": "...",                          "body": "..." }},
    {{ "step": 3, "send_after_days": 7, "subject": "...",                                   "preheader": "...",                          "body": "..." }},
    {{ "step": 4, "send_after_days": 14, "subject": "...",                                  "preheader": "...",                          "body": "..." }}
  ],
  "whatsapp_templates": [
    {{ "label": "first-touch",   "message": "Egyptian-Arabic-in-Latin / English mix, 2-3 sentences, ends with a question to drive reply" }},
    {{ "label": "follow-up-48h", "message": "..." }},
    {{ "label": "closing-push",  "message": "..." }}
  ],
  "compliance_flags": [
    "Specific claim in this kit that needs developer/legal sign-off (e.g. delivery date promise, ROI %, competitor comparison)",
    "Another claim worth flagging"
  ],
  "publishing_calendar_hint": "1 sentence telling the social manager which day-parts and weekdays this persona is most reachable (e.g. 'Reels Sun/Tue/Thu 7-9pm; LinkedIn weekday mornings')",
  "primary_kpi": "1 line — what KPI this content is optimised for (CPL, reach, time-on-site, message replies, etc.)"
}}

Hard constraints:
- Headlines ≤ 8 words.  Do not exceed.
- Bodies must be channel-appropriate length (Instagram caption ≈ 80-150 chars,
  Facebook body ≈ 60-100 words, Google body ≈ 90 chars max, LinkedIn ≈ 60-90 words,
  TikTok ≈ 1-2 short lines, WhatsApp ≈ 2-3 sentences).
- Every channel listed in `channels` MUST appear in `ad_variations`.
- All numeric fields must be plain integers, never strings.
- No emojis in Google Ads copy.  Emojis allowed elsewhere, used sparingly.
- Output VALID JSON only — no leading or trailing prose, no code fences.
"""

        raw = run_llm(prompt, max_tokens=3500)
        kit = parse_json_from_llm(raw)

        # ── Defensive defaults so the frontend never crashes ──
        kit.setdefault("ad_variations", {})
        kit.setdefault("video_scripts", {})
        kit.setdefault("targeting", {})
        kit.setdefault("hashtags", {})
        kit.setdefault("email_drip", [])
        kit.setdefault("whatsapp_templates", [])
        kit.setdefault("compliance_flags", [])
        kit.setdefault("publishing_calendar_hint", "")
        kit.setdefault("primary_kpi", "")

        # Identifiers so the frontend can join with personas / strategies
        kit["persona_name"] = name
        kit["cluster_id"]   = persona.get("cluster_id", strategy.get("cluster_id", 0))
        kit["channels"]     = channels
        kit["primary_cta"]  = primary_cta
        return kit