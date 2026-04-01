class CampaignAgent:

    def run(self, strategy):

        plan = [
            {
                "week": 1,
                "action": f"Launch ads targeting {strategy['focus_persona']}"
            },
            {
                "week": 2,
                "action": f"Increase budget on {strategy['focus_channel']}"
            },
            {
                "week": 3,
                "action": "Launch retargeting campaigns"
            }
        ]

        return plan