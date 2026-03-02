import os
import json
import requests
import pandas as pd

BASE = "https://www.imf.org/external/datamapper/api/v1/"

def fetch_imf_datamapper(indicator: str, countries: list[str]) -> dict:
    # Example: BASE + "PCPIPCH/ZMB/ZAF/GHA/USA/GBR/CHN"
    url = BASE + indicator + "/" + "/".join(countries)
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    return r.json()

def normalize_imf(payload: dict, indicator: str) -> pd.DataFrame:
    # payload["values"][indicator][country][year] = value
    values = payload.get("values", {}).get(indicator, {})
    rows = []
    for country, year_map in values.items():
        for year_str, val in year_map.items():
            rows.append({
                "country": country,
                "indicator": indicator,
                "date": int(year_str),
                "value": None if val is None else float(val),
                "source": "imf_datamapper"
            })
    return pd.DataFrame(rows)

def extract_all_imf(indicators: list[str], countries: list[str],
                    out_dir="data/raw", start_year=1964, end_year=2024):
    os.makedirs(out_dir, exist_ok=True)
    frames = []

    for ind in indicators:
        payload = fetch_imf_datamapper(ind, countries)

        # 1) Save RAW JSON (good practice for data engineering)
        json_path = os.path.join(out_dir, f"imf_{ind}.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

        # 2) Normalize to CSV
        df = normalize_imf(payload, ind)
        df = df[(df["date"] >= start_year) & (df["date"] <= end_year)]
        csv_path = os.path.join(out_dir, f"imf_{ind}.csv")
        df.to_csv(csv_path, index=False)

        frames.append(df)

    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(
        columns=["country","indicator","date","value","source"]
    )
    combined.to_csv(os.path.join(out_dir, "imf_all_series.csv"), index=False)
    return combined