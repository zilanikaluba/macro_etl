import os
import pandas as pd

def profile(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "missing_value_count": int(df["value"].isna().sum()),
        "duplicate_keys": int(df.duplicated(["country", "indicator", "date"]).sum()),
        "min_year": int(df["date"].min()) if df["date"].notna().any() else None,
        "max_year": int(df["date"].max()) if df["date"].notna().any() else None,
    }

def clean_worldbank_raw(raw_path="data/raw/wb_all_series.csv",
                        out_path="data/cleaned/macro_clean.csv"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df = pd.read_csv(raw_path)

    # normalize types
    df["date"] = pd.to_numeric(df["date"], errors="coerce").astype("Int64")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    # drop rows without date
    df = df[df["date"].notna()]

    # remove duplicates (keep last)
    df = df.sort_values(["country", "indicator", "date"])
    df = df.drop_duplicates(["country", "indicator", "date"], keep="last")

    # example quality rule: unemployment must be 0..100
    unem = df["indicator"].eq("SL.UEM.TOTL.ZS")
    df.loc[unem & ((df["value"] < 0) | (df["value"] > 100)), "value"] = pd.NA

    df.to_csv(out_path, index=False)
    return df
