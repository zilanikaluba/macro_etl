import os
import yaml

from src.extract_worldbank import extract_all
from src.clean_profile import clean_worldbank_raw, profile
from src.transform import transform
from src.plotter import plot_indicator
from src.combine_sources import combine_sources

# IMF extractor (DataMapper)
from src.extract_imf_datamapper import extract_all_imf


def ensure_folders():
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/cleaned", exist_ok=True)
    os.makedirs("data/mart", exist_ok=True)
    os.makedirs("data/charts", exist_ok=True)


def main():
    ensure_folders()

    cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
    countries = cfg["countries"]
    start_year = cfg["start_year"]
    end_year = cfg["end_year"]

    wb_indicators = list(cfg["indicators"].keys())

    # IMF indicators (add in config.yaml under imf_indicators:)
    imf_inds = list(cfg.get("imf_indicators", {}).keys())
    if not imf_inds:
        imf_inds = ["PCPIPCH"]  # fallback to at least one IMF series
        print("No imf_indicators found in config.yaml; using default: PCPIPCH")

    print("=== STEP 1: World Bank ingestion ===")
    extract_all(
        countries=countries,
        indicators=wb_indicators,
        start_year=start_year,
        end_year=end_year,
        out_dir="data/raw"
    )
    print("World Bank done ✅ -> data/raw/wb_all_series.csv")

    print("=== STEP 2: IMF ingestion (second source) ===")
    extract_all_imf(
        indicators=imf_inds,
        countries=countries,
        start_year=start_year,
        end_year=end_year,
        out_dir="data/raw"
    )
    print("IMF done ✅ -> data/raw/imf_all_series.csv")

    print("=== STEP 3: Combine sources ===")
    df_all = combine_sources(
        wb_path="data/raw/wb_all_series.csv",
        imf_path="data/raw/imf_all_series.csv",
        out_path="data/raw/all_sources.csv"
    )
    print(f"Combined done ✅ -> data/raw/all_sources.csv (rows={len(df_all)})")

    print("=== STEP 4: Cleaning + profiling (combined) ===")
    df_clean = clean_worldbank_raw(
        raw_path="data/raw/all_sources.csv",
        out_path="data/cleaned/macro_clean.csv"
    )
    print("Profile:", profile(df_clean))
    print("Cleaning done ✅ -> data/cleaned/macro_clean.csv")

    print("=== STEP 5: Transformations (World Bank target indicators) ===")
    transform(
        clean_path="data/cleaned/macro_clean.csv",
        out_path="data/mart/macro_features.csv"
    )
    print("Transform done ✅ -> data/mart/macro_features.csv")

    print("=== STEP 6: Charts ===")
    plot_indicator(
        features_path="data/mart/macro_features.csv",
        out_dir="data/charts"
    )
    print("Charts done ✅ -> data/charts/*.png")

    print("\n🎉 ALL DONE. Outputs are in: data/raw, data/cleaned, data/mart, data/charts")


if __name__ == "__main__":
    main()