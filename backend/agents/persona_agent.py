"""
Persona Agent
-------------
Asks the LLM to create a buyer persona for each cluster.
If the LLM call fails, falls back to a simple generic persona.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class PersonaAgent:

    def run(self, clusters: list[dict]) -> list[dict]:
        personas = []
        for cluster in clusters:
            try:
                persona = self._llm_persona(cluster)
            except Exception:
                persona = self._fallback_persona(cluster)
            personas.append(persona)
        return personas

    # ── LLM path ─────────────────────────────────────────────────────────────

    def _llm_persona(self, cluster: dict) -> dict:
        prompt = f"""You are a senior real estate marketing strategist for the Egyptian market.

Analyse this unit cluster and create a detailed buyer persona.

CLUSTER DATA:
  Units         : {cluster["size"]}
  Avg price     : EGP {cluster["avg_price"]:,.0f}
  Price range   : EGP {cluster["min_price"]:,.0f} – EGP {cluster["max_price"]:,.0f}
  Avg area      : {cluster["avg_area"]} sqm
  Location      : {cluster["dominant_location"]}
  View type     : {cluster["dominant_view"]}
  Quality tier  : {cluster["dominant_quality"]}
  Avg discount  : {cluster["avg_discount"]}%

Return ONLY a JSON object with these exact fields:
{{
  "cluster_id"         : {cluster["cluster_id"]},
  "name"               : "Creative persona name that reflects their lifestyle",
  "age_range"          : "e.g. 28-38",
  "income_level"       : "e.g. Upper Middle Class (EGP 30K-60K/month)",
  "description"        : "2 sentences: who they are and what property they want",
  "motivations"        : ["motivation 1", "motivation 2", "motivation 3"],
  "preferred_channels" : ["channel 1", "channel 2", "channel 3"],
  "budget_range"       : "e.g. EGP 1.5M - 3.5M",
  "key_message"        : "The single best ad headline for this persona",
  "unit_count"         : {cluster["size"]}
}}
No extra text."""

        raw     = run_llm(prompt, max_tokens=600)
        persona = parse_json_from_llm(raw)

        # Make sure essential keys are always present
        persona["cluster_id"]        = cluster["cluster_id"]
        persona["unit_count"]        = cluster["size"]
        persona["dominant_location"] = cluster.get("dominant_location", "Cairo")
        return persona

    # ── Fallback ─────────────────────────────────────────────────────────────

    def _fallback_persona(self, cluster: dict) -> dict:
        """Used only when the LLM call fails. Returns a minimal generic persona."""
        return {
            "cluster_id":        cluster["cluster_id"],
            "name":              f"Segment {cluster['cluster_id'] + 1} Buyers",
            "age_range":         "28-45",
            "income_level":      "Middle to Upper Class",
            "description":       (
                f"Buyers interested in {cluster['dominant_quality']} quality properties "
                f"in {cluster['dominant_location']}. "
                "Looking for value, flexible payment, and good location."
            ),
            "motivations":       ["Good location", "Investment value", "Flexible payment"],
            "preferred_channels": ["Instagram", "Facebook", "Google Ads"],
            "budget_range":      f"EGP {cluster['min_price']:,.0f} – EGP {cluster['max_price']:,.0f}",
            "key_message":       "Find your perfect property today.",
            "unit_count":        cluster["size"],
            "dominant_location": cluster.get("dominant_location", "Cairo"),
        }
