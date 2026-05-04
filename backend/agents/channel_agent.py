"""
Market Research Agent (RAG) — Production-Grade
==============================================
The Market Research Agent is the "intelligence brain" of the Markestate
pipeline.  It answers four questions for every persona produced upstream:

    1.  What is the current demand picture in the markets this persona
        cares about (Cairo / North Coast / New Capital / etc.)?
    2.  How are competing developers positioning, pricing, and
        advertising similar units?
    3.  Which marketing channels deliver the best ROI for THIS persona —
        not for buyers in general?
    4.  What is the biggest, time-sensitive market opportunity to
        exploit in the next 4–12 weeks?

To answer those questions reliably the agent uses a hybrid Retrieval-
Augmented-Generation pipeline with three retrieval sources:

    A) An internal TF-IDF knowledge base of curated Egyptian real-estate
       market intelligence documents (knowledge_base.py).
    B) A live competitor / cluster price benchmarking layer that runs
       directly on the units the user uploaded — no external call needed.
    C) An optional free web-research layer (DuckDuckGo HTML, no API key)
       that pulls current snippets about Cairo / North Coast real-estate
       trends and competitor projects.  Falls back silently if the
       network is unavailable, so the agent always returns an answer.

The retrieved evidence is then handed to a large language model (Groq's
free Llama-3.3-70B-versatile by default, Anthropic Claude if a paid key
is set) which is forced to emit a strictly-structured JSON market
report.  The schema matches what `frontend/src/components/Demo.jsx →
MarketTab` already renders, so no UI changes are required.

Why this is useful
------------------
Real estate developers in Egypt routinely waste 30-50% of their digital
ad spend running the same campaign across all personas and all channels
because no one inside the company has time to do this research per
segment, per week.  This agent automates the entire research-and-
recommend loop in under 20 seconds, with cited evidence behind every
recommendation, so the downstream Strategy & Content agents have a
factual foundation rather than guessing.
"""

from __future__ import annotations

import statistics
from typing import Any

from rag.knowledge_base import get_knowledge_base
from rag.web_research import WebResearcher
from utils.llm_client import parse_json_from_llm, run_llm


class ChannelAgent:
    """Market Research Agent (RAG).

    Public API stays identical to the previous version so the
    Orchestrator and frontend continue to work without changes:

        report = ChannelAgent().run(personas)
        # report["demand_trends"], report["channel_recommendations"], …
    """

    # Maximum number of competitor units we ask the LLM to consider
    _MAX_COMPETITOR_SAMPLES = 25
    # Top-K for each retrieval source
    _KB_TOP_K_PER_PERSONA = 4
    _KB_TOP_K_GLOBAL = 5
    _WEB_TOP_K = 3

    def __init__(self, enable_web: bool = True):
        # Web research is opt-in but enabled by default; a network outage
        # never breaks the pipeline because WebResearcher returns []
        # on any error.
        self._kb = get_knowledge_base()
        self._web = WebResearcher() if enable_web else None

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------
    def run(self, personas: list[dict], units: list[dict] | None = None) -> dict:
        """Build a full market-research report.

        Parameters
        ----------
        personas : list of buyer personas produced by PersonaAgent
        units    : OPTIONAL list of unit dicts produced by IngestionAgent.
                   When supplied, the agent computes *real* competitor
                   benchmarks from the user's actual portfolio
                   (price per sqm, discount levels, quality mix).
                   Optional so the existing Orchestrator signature
                   `ChannelAgent().run(personas)` keeps working.
        """

        # ── Step 1: retrieve evidence ─────────────────────────────────
        per_persona_kb = {
            p.get("name", f"Persona {i}"): self._kb.context_for_persona(
                p.get("name", ""),
                p.get("dominant_location", ""),
            )
            for i, p in enumerate(personas)
        }

        global_kb_docs = self._kb.retrieve(
            "Egypt real estate market trends competitors channels demand",
            top_k=self._KB_TOP_K_GLOBAL,
        )
        global_kb_ctx = "\n\n".join(
            f"[{d['title']}]\n{d['content']}" for d in global_kb_docs
        )

        # Live web snippets — best-effort, never blocks
        web_snippets = self._collect_web_snippets(personas)

        # Competitor benchmarks computed from the user's portfolio
        portfolio_intel = self._portfolio_intelligence(units or [])

        # ── Step 2: build the LLM prompt ──────────────────────────────
        prompt = self._build_prompt(
            personas=personas,
            global_kb_ctx=global_kb_ctx,
            per_persona_kb=per_persona_kb,
            web_snippets=web_snippets,
            portfolio_intel=portfolio_intel,
        )

        # ── Step 3: run the LLM and parse ─────────────────────────────
        raw = run_llm(prompt, max_tokens=2200)
        report = parse_json_from_llm(raw)

        # ── Step 4: enrich the report with provenance ────────────────
        report["rag_context"] = per_persona_kb
        report["sources"] = {
            "knowledge_base": [d["title"] for d in global_kb_docs],
            "web_snippets":   [s["title"]  for s in web_snippets],
            "portfolio_signals_used": list(portfolio_intel.keys()),
        }
        # Defensive defaults so the frontend never crashes on a bad LLM
        report.setdefault("demand_trends", {})
        report.setdefault("competitor_insights", [])
        report.setdefault("channel_recommendations", {})
        report.setdefault("market_opportunity", "")
        report.setdefault("seasonal_insights", "")
        return report

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _collect_web_snippets(self, personas: list[dict]) -> list[dict]:
        """Fetch a small bundle of current web evidence."""
        if self._web is None:
            return []

        # Build queries that target *current* market signals
        locations = {p.get("dominant_location", "Cairo") for p in personas}
        queries = [
            "Egypt real estate market trends 2026",
            "New Cairo compound prices 2026",
        ]
        if "North Coast" in locations:
            queries.append("North Coast Egypt real estate prices summer 2026")
        if "New Capital" in locations or "New Administrative Capital" in locations:
            queries.append("New Administrative Capital apartment prices 2026")

        snippets: list[dict] = []
        for q in queries:
            try:
                results = self._web.search(q, top_k=self._WEB_TOP_K)
                snippets.extend(results)
            except Exception:
                continue
        # de-duplicate by URL
        seen = set()
        unique = []
        for s in snippets:
            url = s.get("url", "")
            if url and url not in seen:
                seen.add(url)
                unique.append(s)
        return unique[:8]  # cap

    @staticmethod
    def _portfolio_intelligence(units: list[dict]) -> dict[str, Any]:
        """Extract real competitor benchmarks from the user's CSV.

        These numbers tell the LLM what the *actual* current market
        conditions are inside the dataset — much more useful than
        generic priors from the knowledge base.
        """
        if not units:
            return {}

        prices_per_sqm = [
            u["price_per_sqm"] for u in units
            if u.get("price_per_sqm") and u["price_per_sqm"] > 0
        ]
        discounts = [u.get("discount", 0) for u in units]
        delivery_years = [u.get("delivery_year", 2026) for u in units]
        quality_counts: dict[str, int] = {}
        location_counts: dict[str, int] = {}
        view_counts: dict[str, int] = {}
        project_counts: dict[str, int] = {}

        for u in units:
            quality_counts[u.get("quality", "Unknown")]   = quality_counts.get(u.get("quality", "Unknown"), 0) + 1
            location_counts[u.get("location", "Unknown")] = location_counts.get(u.get("location", "Unknown"), 0) + 1
            view_counts[u.get("view", "Unknown")]         = view_counts.get(u.get("view", "Unknown"), 0) + 1
            pname = u.get("project_name", "Unknown")
            project_counts[pname] = project_counts.get(pname, 0) + 1

        def _safe_stat(fn, seq, default=0):
            try:
                return round(fn(seq), 1) if seq else default
            except Exception:
                return default

        return {
            "n_units": len(units),
            "median_price_per_sqm": _safe_stat(statistics.median, prices_per_sqm),
            "min_price_per_sqm":    _safe_stat(min,                prices_per_sqm),
            "max_price_per_sqm":    _safe_stat(max,                prices_per_sqm),
            "median_discount_pct":  _safe_stat(statistics.median, discounts),
            "max_discount_pct":     _safe_stat(max,               discounts),
            "earliest_delivery":    _safe_stat(min,               delivery_years, 2026),
            "latest_delivery":      _safe_stat(max,               delivery_years, 2028),
            "quality_mix":          quality_counts,
            "location_mix":         location_counts,
            "view_mix":             view_counts,
            # top 6 projects competing for buyer attention
            "top_competing_projects": sorted(
                project_counts.items(), key=lambda kv: kv[1], reverse=True
            )[:6],
        }

    def _build_prompt(
        self,
        *,
        personas: list[dict],
        global_kb_ctx: str,
        per_persona_kb: dict[str, str],
        web_snippets: list[dict],
        portfolio_intel: dict[str, Any],
    ) -> str:
        """Assemble the full LLM prompt with all retrieved evidence."""

        # Persona summary block (richer than the previous version)
        personas_block = "\n".join(
            f"- {p.get('name','?')}: age {p.get('age_range','?')}, "
            f"{p.get('income_level','?')}, "
            f"location {p.get('dominant_location','?')}, "
            f"budget {p.get('budget_range','?')}, "
            f"key motivations: {', '.join(p.get('motivations', [])[:3])}"
            for p in personas
        )

        # Per-persona retrieved KB block
        per_persona_block = "\n\n".join(
            f"=== Knowledge for: {name} ===\n{ctx}"
            for name, ctx in per_persona_kb.items()
        )

        # Web evidence block
        if web_snippets:
            web_block = "\n".join(
                f"- [{s.get('title','?')}] {s.get('snippet','')[:240]}"
                for s in web_snippets
            )
        else:
            web_block = "(no live web evidence available — rely on knowledge base and portfolio data)"

        # Portfolio intel block
        if portfolio_intel:
            top_proj = ", ".join(
                f"{name} ({n})" for name, n in portfolio_intel.get("top_competing_projects", [])
            )
            portfolio_block = (
                f"  units in portfolio    : {portfolio_intel.get('n_units')}\n"
                f"  median EGP/sqm        : {portfolio_intel.get('median_price_per_sqm'):,}\n"
                f"  EGP/sqm range         : {portfolio_intel.get('min_price_per_sqm'):,} – {portfolio_intel.get('max_price_per_sqm'):,}\n"
                f"  median discount %     : {portfolio_intel.get('median_discount_pct')}\n"
                f"  max discount %        : {portfolio_intel.get('max_discount_pct')}\n"
                f"  delivery window       : {portfolio_intel.get('earliest_delivery')} – {portfolio_intel.get('latest_delivery')}\n"
                f"  quality mix           : {portfolio_intel.get('quality_mix')}\n"
                f"  location mix          : {portfolio_intel.get('location_mix')}\n"
                f"  view mix              : {portfolio_intel.get('view_mix')}\n"
                f"  top competing projects: {top_proj}"
            )
        else:
            portfolio_block = "(no portfolio data supplied)"

        persona_names = [p.get("name", "") for p in personas]
        ch_template = ", ".join(
            f'"{n}": {{'
            f'"primary": "...", "secondary": "...", "tertiary": "...", '
            f'"rationale": "Why these channels for THIS persona, citing evidence", '
            f'"content_type": "Best content format", '
            f'"estimated_cpl": "EGP ...", '
            f'"posting_cadence": "e.g. 4 posts/week + 1 reel/day"'
            f'}}'
            for n in persona_names
        )

        return f"""You are a senior real-estate market research analyst writing for an Egyptian developer's marketing director. Be specific, cite evidence, and avoid generic advice.

BUYER PERSONAS:
{personas_block}

EVIDENCE LAYER 1 — KNOWLEDGE BASE (general market intelligence):
{global_kb_ctx}

EVIDENCE LAYER 2 — KNOWLEDGE BASE (per-persona context):
{per_persona_block}

EVIDENCE LAYER 3 — LIVE WEB SNIPPETS (current market signals):
{web_block}

EVIDENCE LAYER 4 — REAL PORTFOLIO BENCHMARKS (from the actual uploaded units):
{portfolio_block}

INSTRUCTIONS:
- Each persona has DIFFERENT demographics, budgets, and locations. Their channel
  recommendations MUST differ. Do NOT assign the same primary channel to every persona.
- Quote concrete numbers from the portfolio benchmarks where possible
  (e.g. "with a median EGP/sqm of X, you are 12% below Cairo market average").
- The "rationale" field for each persona must reference at least one piece of evidence.
- Tone: confident, data-driven, Egyptian market vocabulary, no fluff.

Return ONLY a JSON object with this exact shape — nothing before or after:
{{
  "demand_trends": {{
    "Cairo":       "1-2 sentence Cairo demand picture grounded in the evidence above",
    "North Coast": "1-2 sentence North Coast demand picture",
    "overall":     "1 sentence on overall market direction next 4-12 weeks"
  }},
  "competitor_insights": [
    "Specific insight about how a named competitor is positioning/pricing",
    "Specific insight about a competitor channel/content choice and why",
    "Specific insight about a gap or vulnerability we can exploit"
  ],
  "channel_recommendations": {{
    {ch_template}
  }},
  "pricing_position": "1-2 sentences on where this portfolio sits vs the market (premium / par / aggressive) using the EGP/sqm benchmarks",
  "market_opportunity": "2 sentences on the single biggest opportunity to act on in the next 4 weeks",
  "seasonal_insights": "1-2 sentences on timing — Ramadan, Eid, summer North Coast season, Cityscape, year-end push, etc.",
  "risk_flags": [
    "Short risk #1 to watch (e.g. supply oversupply, FX volatility, competitor launch)",
    "Short risk #2"
  ]
}}
No markdown, no extra prose — valid JSON only."""