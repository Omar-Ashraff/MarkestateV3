"""
Persona Agent
-------------
Asks the LLM to create a buyer persona for each cluster.
Each persona is differentiated from previously generated ones.
Prompt-only — no fallback logic.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class PersonaAgent:

    def run(self, clusters: list[dict]) -> list[dict]:
        personas = []
        previous_personas = []
        for cluster in clusters:
            persona = self._generate_persona(cluster, previous_personas)
            previous_personas.append(persona)
            personas.append(persona)
        return personas

    def _generate_persona(self, cluster: dict, previous: list[dict]) -> dict:
        differentiation = ""
        if previous:
            prev_summary = "\n".join(
                f"  - \"{p.get('name', '?')}\": {p.get('description', '')}"
                for p in previous
            )
            differentiation = f"""
ALREADY CREATED PERSONAS (you MUST be completely different from these):
{prev_summary}

Use a different name style, different age demographic, different tone,
and different motivations. No overlapping descriptions or headlines."""

        prompt = f"""You are a senior real estate marketing strategist for the Egyptian market.

Analyse this unit cluster and create a detailed buyer persona in Egyptian style.

CLUSTER DATA:
  Units         : {cluster["size"]}
  Avg price     : EGP {cluster["avg_price"]:,.0f}
  Price range   : EGP {cluster["min_price"]:,.0f} – EGP {cluster["max_price"]:,.0f}
  Avg area      : {cluster["avg_area"]} sqm
  Location      : {cluster["dominant_location"]}
  View type     : {cluster["dominant_view"]}
  Quality tier  : {cluster["dominant_quality"]}
  Avg discount  : {cluster["avg_discount"]}%
{differentiation}

Return ONLY a JSON object:
{{
  "name"               : "Creative persona name in Egyptian style reflecting their lifestyle for Egyptian market in Egyptian style",
  "age_range"          : "Age range matching the price/quality segment",
  "income_level"       : "Income bracket with monthly range in EGP",
  "description"        : "2 sentences in Egyptian style about who they are and what property they want",
  "motivations"        : ["motivation 1 in Egyptian style", "motivation 2 in Egyptian style", "motivation 3 in Egyptian style"],
  "preferred_channels" : ["channel 1 popular in Egypt", "channel 2 popular in Egypt", "channel 3 popular in Egypt"],
  "budget_range"       : "Price range in EGP matching the cluster",
  "key_message"        : "A unique ad headline for this persona only in Egyptian style",
}}
No extra text."""

        raw     = run_llm(prompt, max_tokens=600)
        persona = parse_json_from_llm(raw)

        # Ensure essential keys
        persona["cluster_id"]        = cluster["cluster_id"]
        persona["unit_count"]        = cluster["size"]
        persona["dominant_location"] = cluster.get("dominant_location", "Cairo")
        return persona
