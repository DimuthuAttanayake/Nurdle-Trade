"""Polymer (nurdle) trade: UN Comtrade Bulk API, HS 3901–3907, 2020–2026.

Codes: C = goods, A = annual, HS = Harmonized System | flowCode M = import, X = export
customsCode C00 = total of all customs procedures | motCode 0 / partner2Code 0 = totals
reporter/partner codes = UN M49 (842 = USA, 156 = China) | netWgt = kg, primaryValue = US$
"""
import io, os, re, time, requests, pandas as pd

KEY = re.search(r'"(\w+)"', open(".env").read())[1]  # subscription key kept in .env, not in code
YEARS = range(2020, 2027)
HS = ["390110","390120","390130","390190","390210","390220","390230","390290",
      "390311","390319","390320","390330","390390","390410","390421","390422","390430",
      "390440","390450","390461","390469","390490","390511","390519","390520","390590",
      "390610","390690","390710","390720","390730","390740","390750","390760",
      "390140","390721","390729","390761","390769",  # codes added by HS2017 / HS2022 revisions
      "390770","390799"]  # PLA, other saturated polyesters (pellets)
H = {"Ocp-Apim-Subscription-Key": KEY}
os.makedirs("filtered", exist_ok=True)

for y in YEARS:
    # List one bulk file per reporter country for year y (C/A/HS)
    files = requests.get("https://comtradeapi.un.org/bulk/v1/get/C/A/HS", headers=H, params={"period": y}).json()["data"]  # fails loudly on an API error instead of skipping the year
    print(f"=== {y}: {len(files)} files ===")
    for f in files:
        out = f"filtered/{y}_{f['reporterCode']}.csv"
        if os.path.exists(out): continue  # already done -> resume
        # Download the full country file (all commodities), filter in chunks to save memory
        for _ in range(10):  # API sometimes returns an error message instead of the file -> wait, retry
            r = requests.get(f["fileUrl"], headers=H)
            if r.content[:2] == b"\x1f\x8b": break  # gzip file signature = real data
            print("  API said:", r.text[:150], "-> waiting 60s"); time.sleep(60)
        raw = io.BytesIO(r.content)
        df = pd.concat(c[c.cmdCode.isin(HS) & c.flowCode.isin(["M","X"]) & (c.customsCode == "C00")]
                       for c in pd.read_csv(raw, sep="\t", compression="gzip", dtype=str, chunksize=500_000))
        df.to_csv(out, index=False)
        print(f"  reporter {f['reporterCode']}: {len(df):,} rows")  # names come from M49 codes at analysis

# Combine all country-year files into one dataset
pd.concat(pd.read_csv(f"filtered/{p}", dtype=str) for p in os.listdir("filtered") if p.endswith(".csv")).to_csv("polymer_trade_combined.csv", index=False)
