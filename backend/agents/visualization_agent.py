import matplotlib.pyplot as plt

class VisualizationAgent:

    def persona_chart(self, df):

        persona_roi = df.groupby("Target_Persona")["ROI_Score"].mean()

        persona_roi.plot(kind="bar")

        plt.title("ROI by Persona")

        plt.show()