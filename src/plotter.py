import os
import pandas as pd
import matplotlib.pyplot as plt

def plot_indicator(features_path="data/mart/macro_features.csv",
                   out_dir="data/charts"):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(features_path)
    df["date"] = pd.to_datetime(df["date"])

    for (country, indicator), sub in df.groupby(["country", "indicator"]):
        sub = sub.sort_values("date")

        plt.figure()
        plt.plot(sub["date"], sub["value"], label="value")
        plt.plot(sub["date"], sub["ma_3"], label="MA(3)")
        plt.title(f"{country} - {indicator}")
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, f"{country}_{indicator}.png"))
        plt.close()
