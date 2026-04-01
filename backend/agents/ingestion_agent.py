import pandas as pd

class IngestionAgent:

    def run(self, file_path):

        df = pd.read_csv(file_path)

        df = df.dropna()

        return df