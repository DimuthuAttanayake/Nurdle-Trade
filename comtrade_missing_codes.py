"""Supplement to comtrade_bulk_download.py: HS codes missing from the original 34-code list.

390140      = split out of 390190 in HS2017 (ethylene-alpha-olefin copolymers, LLDPE-type)
390761/69   = replaced 390760 (PET) in HS2017
390721/29   = replaced 390720 (polyethers) in HS2022
390770      = poly(lactic acid), PLA; pellets, never in the original list
390799      = other saturated polyesters (for example PBT); mostly pellets, never in the original list
Not downloaded (liquids/powders, not nurdles): 390512, 390521 dispersions; 390530 PVA; 390791 unsat. polyesters;
390529/390591/390599 mixed vinyl polymers.
Uses the regular data API (one call per year, totals only: motCode 0, partner2Code 0, customs C00).
Saves filtered/<year>_extra.csv, then rebuilds polymer_trade_combined.csv.
"""
import os, re, requests, pandas as pd

KEY = re.search(r'"(\w+)"', open(".env").read())[1]   # subscription key kept in .env
H = {"Ocp-Apim-Subscription-Key": KEY}
CODES = "390140,390721,390729,390761,390769,390770,390799"
COLS = pd.read_csv("filtered/2023_842.csv", nrows=0).columns   # match the bulk files' columns

for y in range(2020, 2026):
    # One call per year: all reporters, all partners, imports + exports
    j = requests.get("https://comtradeapi.un.org/data/v1/get/C/A/HS", headers=H, params={
        "period": y, "cmdCode": CODES, "flowCode": "M,X", "customsCode": "C00",
        "motCode": "0", "partner2Code": "0", "maxRecords": 250000}).json()
    df = pd.DataFrame(j["data"])
    for c in df.select_dtypes(bool): df[c] = df[c].astype(int)  # bulk files use 1/0, API uses True/False
    df.reindex(columns=COLS).to_csv(f"filtered/{y}_extra.csv", index=False)   # same column layout as bulk
    print(f"{y}: {len(df):,} rows from {df['reporterCode'].nunique()} reporters")

# Rebuild the combined dataset (bulk files + extras)
pd.concat(pd.read_csv(f"filtered/{p}", dtype=str) for p in os.listdir("filtered") if p.endswith(".csv")).to_csv("polymer_trade_combined.csv", index=False)
