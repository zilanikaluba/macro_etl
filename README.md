====Project Structure===
macro_etl/
  data/ #different Data sets
    raw/            # raw CSV dumps
    cleaned/        # cleaned standardized data
    mart/           # transformed outputs
    charts/         # visualizations outputs
  src/            # source python code


===Date Range Assumption===
I have used one consistent start year for all series (1964, Zambia’s independence year) and end at 2024. 

===Indicators Uses===
-GDP (current US$)
-Inflation (CPI, annual %)
-Lending interest rate (%)
-Unemployment (% of labour force)
-Exchange rate (LCU per US$, period avg)
-Net trade in goods and services (BoP, current US$)
-S&P Global Equity Indices annual % change



=========The Program runs in 6 Steps As Follows========
=== STEP 1: World Bank ingestion ===
World Bank source stored in -> data/raw/wb_all_series.csv
=== STEP 2: IMF ingestion (second source) ===
IMF Data Source stored in -> data/raw/imf_all_series.csv
=== STEP 3: Combine sources ===
Combined Data Sources stored in -> data/raw/all_sources.csv
=== STEP 4: Cleaning and  profiling===
Cleaned Data stored in -> data/cleaned/macro_clean.csv
=== STEP 5: Transformations ===
Transformed Data  -> data/mart/macro_features.csv
=== STEP 6: Visualizations ===
Charts stored in  -> data/charts/*.png


===To run it===
--cd to the current folder and Run
--python run_all.py

==Then check for the files in the folders==