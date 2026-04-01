class PersonaAgent:

    def run(self, df):

        persona_performance = df.groupby("Target_Persona")["ROI_Score"].mean()

        best_persona = persona_performance.idxmax()

        return {
            "persona_roi": persona_performance.to_dict(),
            "best_persona": best_persona
        }