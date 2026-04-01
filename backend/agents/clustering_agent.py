from sklearn.cluster import KMeans

class ClusteringAgent:

    def run(self, df):

        features = df[[
    "Budget_EGP",
    "Clicks",
    "Leads_Generated",
    "Cost_Per_Lead",
    "ROI_Score"
]]

        model = KMeans(n_clusters=3)

        df["cluster"] = model.fit_predict(features)

        return df