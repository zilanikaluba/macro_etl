import os
import pandas as pd

REQUIRED_COLS = ["country", "indicator", "date", "value", "source"]

def combine_sources(
    wb_path="data/raw/wb_all_series.csv",
    imf_path="data/raw/imf_all_series.csv",
    out_path="data/raw/all_sources.csv"
):
    if not os.path.exists(wb_path):
        raise FileNotFoundError(f"Missing World Bank file: {wb_path}")
    if not os.path.exists(imf_path):
        raise FileNotFoundError(f"Missing IMF file: {imf_path}")

    df_wb = pd.read_csv(wb_path)
    df_imf = pd.read_csv(imf_path)

    # Ensure required columns exist
    for c in REQUIRED_COLS:
        if c not in df_wb.columns:
            raise ValueError(f"World Bank file missing column '{c}'")
        if c not in df_imf.columns:
            raise ValueError(f"IMF file missing column '{c}'")

    df_wb = df_wb[REQUIRED_COLS].copy()
    df_imf = df_imf[REQUIRED_COLS].copy()

    # Normalize types
    df_wb["date"] = pd.to_numeric(df_wb["date"], errors="coerce")
    df_imf["date"] = pd.to_numeric(df_imf["date"], errors="coerce")
    df_wb["value"] = pd.to_numeric(df_wb["value"], errors="coerce")
    df_imf["value"] = pd.to_numeric(df_imf["value"], errors="coerce")

    df_all = pd.concat([df_wb, df_imf], ignore_index=True)

    # Drop exact duplicates (same country+indicator+date+source)
    df_all = df_all.drop_duplicates(["country", "indicator", "date", "source"], keep="last")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df_all.to_csv(out_path, index=False)
    return df_all