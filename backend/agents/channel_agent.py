class ChannelAgent:

    def run(self, df):

        channel_roi = df.groupby("Channel")["ROI_Score"].mean()

        best_channel = channel_roi.idxmax()

        return {
            "channel_roi": channel_roi.to_dict(),
            "best_channel": best_channel
        }