"""
Strategy Agent
--------------
For each buyer persona, asks the LLM to write:
  • Three messaging angles  (emotional / rational / lifestyle)
  • Per-channel ad creatives (one per recommended channel)
  • Data-driven budget split based on channel benchmarks
  • Content pillars and a primary CTA

Uses channel_benchmarks.json for audience-fit scoring and budget guidance.
Prompt-only — no fallback logic.
"""

import json
import os

from utils.llm_client import parse_json_from_llm, run_llm

_BENCHMARKS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "channel_benchmarks.json")


def _load_benchmarks() -> list[dict]:
    with open(_BENCHMARKS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class StrategyAgent:

    def run(self, personas: list[dict], market_report: dict) -> list[dict]:
        ch_recs    = market_report.get("channel_recommendations", {})
        benchmarks = _load_benchmarks()
        strategies = []
        persona_names_so_far = []

        for persona in personas:
            strat = self._generate_strategy(persona, ch_recs, benchmarks, persona_names_so_far)
            persona_names_so_far.append(persona.get("name", "Buyers"))
            strategies.append(strat)
        return strategies

    def _generate_strategy(self, persona: dict, ch_recs: dict, benchmarks: list[dict], previous_names: list[str]) -> dict:
        name = persona.get("name", "Buyers")
        rec  = ch_recs.get(name, {})
        channels = [rec.get("primary", ""), rec.get("secondary", ""), rec.get("tertiary", "")]
        channels = [c for c in channels if c]
        if not channels:
            channels = ["Instagram", "Facebook", "Google Ads"]

        # Build benchmark context for recommended channels
        bench_lines = []
        for ch_name in channels:
            match = next((b for b in benchmarks if b["channel"].lower() == ch_name.lower()), None)
            if match:
                bench_lines.append(
                    f"  - {ch_name}: CPL EGP {match['avg_cpl_egp']}, CTR {match['avg_ctr_pct']}%, "
                    f"typical share {match['typical_budget_share_pct']}%, "
                    f"strengths: {match['strengths']}, "
                    f"caption style: {match['caption_style']}"
                )
            else:
                bench_lines.append(f"  - {ch_name}: no benchmark data")

        # Build the channel creatives template dynamically
        creatives_template = ",\n    ".join(
            f'"{ch}": "Ad copy/caption tailored to {ch} format and audience (see caption style above)"'
            for ch in channels
        )

        # Build budget template dynamically
        budget_template = ", ".join(f'"{ch}": XX' for ch in channels)

        differentiation_note = ""
        if previous_names:
            differentiation_note = (
                f"\nIMPORTANT: This persona is DIFFERENT from: {', '.join(previous_names)}. "
                "Use completely different tone, vocabulary, ad angles, and CTA. "
                "Do NOT reuse any headline, description, or quote from other personas."
            )

        prompt = f"""You are a real estate marketing copywriter for the Egyptian market.

BUYER PERSONA:
  Name         : {name}
  Age range    : {persona.get("age_range", "30-45")}
  Income level : {persona.get("income_level", "Upper Middle Class")}
  Description  : {persona.get("description", "")}
  Motivations  : {", ".join(persona.get("motivations", []))}
  Budget range : {persona.get("budget_range", "")}
  Key message  : {persona.get("key_message", "")}

RECOMMENDED CHANNELS WITH BENCHMARKS:
{chr(10).join(bench_lines)}
{differentiation_note}

Based on the channel benchmarks above, determine the budget allocation percentages based on Egypt in EGP.
Allocate MORE budget to channels with lower CPL and higher audience fit for this persona.
The percentages must sum to 100.

For EACH recommended channel, write a creative (ad copy or caption) in Egyptian style that matches
that channel's caption style and format. Each creative must be unique and tailored.

Return ONLY a JSON object:
{{
  "messaging_angles"  : {{
    "emotional" : "Emotional appeal in Egyptian style — max 12 words",
    "rational"  : "ROI / value message in Egyptian style — max 12 words",
    "lifestyle" : "Aspiration / lifestyle line in Egyptian style — max 12 words"
  }},
  "channel_creatives" : {{
    {creatives_template}
  }},
  "video_script"       : "30-second script in Egyptian style: [0-5s hook] [5-20s benefit] [20-30s CTA]",
  "channels"           : {json.dumps(channels)},
  "budget_allocation"  : {{{budget_template}}},
  "content_pillars"    : ["pillar 1 in Egyptian style", "pillar 2 in Egyptian style", "pillar 3 in Egyptian style"],
  "cta"                : "Primary call-to-action text in Egyptian style"
}}
No extra text — valid JSON only."""

        raw   = run_llm(prompt, max_tokens=1200)
        strat = parse_json_from_llm(raw)

        # Ensure essential keys
        strat["persona_name"] = name
        strat["cluster_id"]   = persona.get("cluster_id", 0)
        return strat
