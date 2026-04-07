"""
Channel Agent  (Market Research — RAG)
--------------------------------------
Retrieves relevant market knowledge for each persona (TF-IDF RAG),
then asks the LLM to write a market report with channel recommendations.
"""

from rag.knowledge_base import get_knowledge_base
from utils.llm_client import parse_json_from_llm, run_llm


class ChannelAgent:

    def run(self, personas: list[dict]) -> dict:
        kb = get_knowledge_base()

        # Retrieve RAG context for every persona
        persona_contexts = {}
        for p in personas:
            name = p.get("name", "Unknown")
            persona_contexts[name] = kb.context_for_persona(
                name, p.get("dominant_location", "")
            )

        # Retrieve global market context
        global_docs = kb.retrieve("Egypt real estate market trends competitors channels", top_k=5)
        global_ctx  = "\n\n".join(f"[{d['title']}]\n{d['content']}" for d in global_docs)

        # Build personas summary — include enough detail for differentiation
        personas_summary = "\n".join(
            f"- {p.get('name','?')}: age {p.get('age_range','?')}, "
            f"{p.get('income_level','?')}, "
            f"location {p.get('dominant_location','?')}, "
            f"budget {p.get('budget_range','?')}, "
            f"motivations: {', '.join(p.get('motivations', []))}"
            for p in personas
        )

        # Build the channel_recommendations template
        persona_names = [p.get("name", "") for p in personas]
        ch_template = ", ".join(
            f'"{n}": {{"primary": "...", "secondary": "...", "tertiary": "...", '
            f'"rationale": "...", "content_type": "...", "estimated_cpl": "EGP ..."}} '
            for n in persona_names
        )

        prompt = f"""You are a senior real estate marketing strategist for the Egyptian market.

Using the buyer personas and market intelligence below, write a market research report in Egyptian style.

BUYER PERSONAS:
{personas_summary}

MARKET INTELLIGENCE:
{global_ctx}

Each persona has DIFFERENT demographics, budgets, and locations.
The channel recommendations MUST differ per persona — do NOT assign the same
primary/secondary/tertiary channels to every persona. Match channels to each
persona's age, income, and behaviour.

Return ONLY a JSON object:
{{
  "demand_trends": {{
    "Cairo":       "Cairo-specific demand insight in Egyptian style (1-2 sentences)",
    "North Coast": "North Coast demand insight in Egyptian style (1-2 sentences)",
    "overall":     "Overall market direction in Egyptian style (1 sentence)"
  }},
  "competitor_insights": [
    "Insight about competitor strategy 1 in Egyptian style",
    "Insight about competitor strategy 2 in Egyptian style",
    "Insight about competitor strategy 3 in Egyptian style"
  ],
  "channel_recommendations": {{
    {ch_template}
  }},
  "market_opportunity": "2 sentences in Egyptian style on the biggest opportunity right now",
  "seasonal_insights": "Key seasonal timing advice in Egyptian style (1-2 sentences)"
}}
No extra text — valid JSON only."""

        raw    = run_llm(prompt, max_tokens=1800)
        report = parse_json_from_llm(raw)

        # Attach RAG snippets so the frontend can show sources
        report["rag_context"] = {
            name: ctx for name, ctx in persona_contexts.items()
        }
        return report
