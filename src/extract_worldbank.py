import os
import time
import requests
import pandas as pd

WB_URL = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

def fetch_worldbank_series(country: str, indicator: str) -> pd.DataFrame:
    url = WB_URL.format(country=country, indicator=indicator)
    params = {"format": "json", "per_page": 20000}
    r = requests.get(url, params=params, timeout=60)
    r.raise_for_status()
    payload = r.json()

    # payload format: [metadata, data_list]
    if not payload or len(payload) < 2 or payload[1] is None:
        return pd.DataFrame(columns=["country", "indicator", "date", "value", "source"])

    rows = []
    for rec in payload[1]:
        rows.append({
            "country": country,
            "indicator": indicator,
            "date": rec.get("date"),   # usually "YYYY"
            "value": rec.get("value"),
            "source": "world_bank"
        })

    df = pd.DataFrame(rows)
    df["date"] = pd.to_numeric(df["date"], errors="coerce")
    return df

def extract_all(countries, indicators, out_dir="data/raw", start_year=1964, end_year=2024):
    os.makedirs(out_dir, exist_ok=True)
    all_frames = []

    for c in countries:
        for ind in indicators:
            df = fetch_worldbank_series(c, ind)
            df = df[(df["date"] >= start_year) & (df["date"] <= end_year)]

            out_path = os.path.join(out_dir, f"wb_{c}_{ind}.csv")
            df.to_csv(out_path, index=False)
            all_frames.append(df)

            time.sleep(0.2)  # be polite to the API

    combined = pd.concat(all_frames, ignore_index=True)
    combined.to_csv(os.path.join(out_dir, "wb_all_series.csv"), index=False)
    return combined
