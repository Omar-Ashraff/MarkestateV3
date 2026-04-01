"""
Persona Agent
-------------
Uses LLM to generate a rich buyer persona for each unit cluster.
Falls back to rule-based logic if the LLM call fails.
"""

from utils.llm_client import parse_json_from_llm, run_llm


class PersonaAgent:

    def run(self, clusters: list[dict]) -> list[dict]:
        personas = []
        for cluster in clusters:
            try:
                persona = self._llm_persona(cluster)
            except Exception:
                persona = self._rule_based_persona(cluster)
            personas.append(persona)
        return personas

    # ─────────────────────────────────────────────────────────────────────────
    # LLM path
    # ─────────────────────────────────────────────────────────────────────────

    def _llm_persona(self, cluster: dict) -> dict:
        summary = self._cluster_summary(cluster)
        prompt = f"""You are a senior real estate marketing strategist specialising in the Egyptian market.

Analyse this unit cluster and generate a detailed buyer persona.

CLUSTER DATA:
{summary}

Return ONLY a JSON object with EXACTLY these fields — no extra text:
{{
  "cluster_id": {cluster["cluster_id"]},
  "name": "Meaningful creative persona name reflecting the cluster's key traits",
  "age_range": "e.g. '28-38'",
  "income_level": "e.g. 'Upper Middle Class (EGP 30K-60K/month)'",
  "description": "2 sentences describing this persona's lifestyle and property goals",
  "motivations": ["motivation 1", "motivation 2", "motivation 3"],
  "preferred_channels": ["channel 1", "channel 2", "channel 3"],
  "budget_range": "e.g. 'EGP 1.5M - 3.5M'",
  "key_message": "The single most compelling ad headline for this persona based on their motivations",
  "unit_count": {cluster["size"]}
}}"""
        raw = run_llm(prompt, max_tokens=600)
        persona = parse_json_from_llm(raw)
        # Guarantee required keys
        persona["cluster_id"] = cluster["cluster_id"]
        persona["unit_count"] = cluster["size"]
        persona["dominant_location"] = cluster.get("dominant_location", "Cairo")
        return persona

    # ─────────────────────────────────────────────────────────────────────────
    # Rule-based fallback
    # ─────────────────────────────────────────────────────────────────────────

    def _rule_based_persona(self, cluster: dict) -> dict:
        avg   = cluster.get("avg_price", 0)
        view  = cluster.get("dominant_view", "City")
        qual  = cluster.get("dominant_quality", "Standard")
        loc   = cluster.get("dominant_location", "Cairo")
        brange = f"EGP {cluster['min_price']:,.0f} – EGP {cluster['max_price']:,.0f}"

        if avg < 2_000_000:
            return {
                "cluster_id":        cluster["cluster_id"],
                "name":              "First-Time Home Buyers",
                "age_range":         "25-35",
                "income_level":      "Middle Class (EGP 15K-30K/month)",
                "description":       "Young professionals and newlyweds entering homeownership. Value-conscious and focused on flexible installment plans.",
                "motivations":       ["Affordable entry point", "Investment security", "Flexible payment plans"],
                "preferred_channels": ["Instagram", "Facebook", "Google Ads"],
                "budget_range":      brange,
                "key_message":       "Your first home — your first smart investment.",
                "unit_count":        cluster["size"],
                "dominant_location": loc,
            }
        if avg < 4_500_000 and loc == "Cairo":
            return {
                "cluster_id":        cluster["cluster_id"],
                "name":              "Upgrading Families",
                "age_range":         "30-45",
                "income_level":      "Upper Middle Class (EGP 30K-60K/month)",
                "description":       "Established families seeking larger, premium homes near quality schools and green spaces.",
                "motivations":       ["More space for family", "School proximity", "Safe community"],
                "preferred_channels": ["Facebook", "Google Ads", "WhatsApp", "Instagram"],
                "budget_range":      brange,
                "key_message":       "Space to grow, community to thrive.",
                "unit_count":        cluster["size"],
                "dominant_location": loc,
            }
        if view == "Sea" or qual in ("Luxury", "Ultra-Luxury"):
            return {
                "cluster_id":        cluster["cluster_id"],
                "name":              "Luxury Coastal Seekers",
                "age_range":         "38-55",
                "income_level":      "High Net Worth (EGP 100K+/month)",
                "description":       "Successful executives and entrepreneurs seeking exclusive coastal retreats and luxury investments.",
                "motivations":       ["Capital appreciation", "Exclusive lifestyle", "Summer retreat"],
                "preferred_channels": ["Instagram", "LinkedIn", "Premium Display", "Influencer Partnerships"],
                "budget_range":      brange,
                "key_message":       "Exclusive. Luxurious. Yours.",
                "unit_count":        cluster["size"],
                "dominant_location": loc,
            }
        return {
            "cluster_id":        cluster["cluster_id"],
            "name":              "Savvy Investors",
            "age_range":         "35-50",
            "income_level":      "Upper Class (EGP 60K-100K/month)",
            "description":       "Sophisticated investors targeting high-ROI properties in premium locations with strong appreciation potential.",
            "motivations":       ["Strong ROI", "Prestige location", "Capital appreciation"],
            "preferred_channels": ["LinkedIn", "Google Ads", "Property Exhibitions", "WhatsApp"],
            "budget_range":      brange,
            "key_message":       "Invest smart. Live prestige.",
            "unit_count":        cluster["size"],
            "dominant_location": loc,
        }

    @staticmethod
    def _cluster_summary(c: dict) -> str:
        return (
            f"  Units in cluster : {c['size']}\n"
            f"  Average price    : EGP {c['avg_price']:,.0f}\n"
            f"  Price range      : EGP {c['min_price']:,.0f} – EGP {c['max_price']:,.0f}\n"
            f"  Average area     : {c['avg_area']} sqm\n"
            f"  Dominant location: {c['dominant_location']}\n"
            f"  Dominant view    : {c['dominant_view']}\n"
            f"  Dominant quality : {c['dominant_quality']}\n"
            f"  Avg discount     : {c['avg_discount']}%\n"
        )
