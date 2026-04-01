class StrategyAgent:

    def run(self, persona_data, channel_data):

        strategy = {
            "focus_persona": persona_data["best_persona"],
            "focus_channel": channel_data["best_channel"],
            "recommendation":
            f"Increase campaigns targeting {persona_data['best_persona']} using {channel_data['best_channel']}."
        }

        return strategy