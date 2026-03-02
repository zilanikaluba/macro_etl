import os
import pandas as pd

TARGETS = {
    "NY.GDP.MKTP.CD",
    "FP.CPI.TOTL.ZG",
    "BN.GSR.GNFS.CD",
    "PA.NUS.FCRF",
    "CM.MKT.INDX.ZG",
}

def transform(clean_path="data/cleaned/macro_clean.csv",
              out_path="data/mart/macro_features.csv"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    df = pd.read_csv(clean_path)

    # Keep only required indicators
    df = df[df["indicator"].isin(TARGETS)].copy()

    # Ensure date is sortable and consistent
    df["date"] = pd.to_numeric(df["date"], errors="coerce").astype("Int64")
    df = df[df["date"].notna()].copy()

    # Convert year to a date (year-end)
    df["date"] = pd.to_datetime(df["date"].astype(int).astype(str) + "-12-31")

    # Sort before time-series calculations
    df = df.sort_values(["country", "indicator", "date"])

    grp = df.groupby(["country", "indicator"])["value"]

    # Changes and growth
    df["abs_change"] = grp.diff(1)
    df["pct_growth"] = grp.pct_change(1) * 100.0

    # Moving averages (min_periods avoids all-NaN at the beginning)
    df["ma_3"] = grp.transform(lambda s: s.rolling(3, min_periods=1).mean())
    df["ma_5"] = grp.transform(lambda s: s.rolling(5, min_periods=1).mean())

    df.to_csv(out_path, index=False)
    return df