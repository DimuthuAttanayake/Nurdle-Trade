# Maritime Nurdle Trade Analysis

  This is an analysis of global nurdle trade data from [UN Comtrade](https://comtradeplus.un.org/). It was
  done as part of the analysis for the Inside Climate News story [*Ship Accidents Are Dumping Tons of 
  Plastic Pellets Into Our Oceans*](STORY_LINK), which looks at maritime nurdle pollution.

  **Nurdles** are small plastic pellets, usually 1–5 mm across, that are the raw material of almost all
  plastic products. Petrochemical plants make them from oil and gas. They are then shipped worldwide.

  **Data:** UN Comtrade, annual goods trade, HS chapter 39 headings 3901–3907 ("plastics in primary forms"),
  2020–2025. Three codes that are mostly traded as powder or liquid rather than as pellets are left out:
  PVC resin (390410), epoxide resins (390730) and alkyd resins (390750).
  The data was downloaded from the [UN Comtrade API](https://comtradeplus.un.org/) on 14–16 November 2026
  with a Premium subscription, using the two scripts in this repository.

  **Measure:** UN Comtrade records the weight of the pellets themselves, without packaging (bags or
  containers), in a column called `netWgt`, in kilograms. We convert that to metric tonnes (1 tonne = 1,000
  kg). Value (`primaryValue`, US$) is used only for prices and for estimating missing weights.

  ## Methodology

  The full reasoning, with the data checks behind each decision, is in Part A of the notebook.

  1. **Download.** Annual goods trade for imports and exports, all customs procedures, 2020–2025. Re-imports
  and re-exports are left out. Most data came from the Bulk API (every country's full yearly file, filtered
  to pellet codes, so no row limit). The Data API was used to download codes found missing afterwards.

  2. **HS codes.** The HS product list is revised about every five years, and revisions split some codes
  into new ones. Our first code list missed three of these (390140 LLDPE-type polyethylene, 390761/390769
  PET and 390721/390729 polyethers). Together they were worth tens of millions of tonnes a year, so they
  were downloaded and added. Results are compared by 4-digit family (for example 3901 polyethylene), which
  stays the same across HS editions.

  3. **Nurdles only.** Codes for liquids and powders are left out. Two remaining codes (390690 other
  acrylics and 390729 other polyethers) mix pellets with other forms. They are kept and noted as a
  limitation (about 9% of exports in 2025).

  4. **Cleaning.**
     - Only total rows are kept. Some countries report the same trade several times: once as a total, and
  again broken down by transport mode (sea, air, road) or by a second partner country. The breakdowns were
  excluded, so nothing is counted twice.
     - "World" rows are dropped and the partner rows are added up instead, because World rows often have
  blank weights.
     - EU and ASEAN block reports are dropped, because member countries already report the same trade.

  5. **Missing weights.** About 0.6% of trade value has a dollar value but no weight. Dropping these rows
  would undercount a few countries (Spain, France, the UK, Nigeria, Portugal and Canada), so the weight is
  estimated instead. We follow the method UN Comtrade uses to fill gaps in its own data, set out in [UNSD's 
  *Trade data processing and validation methodology* (2019)](https://comtradeapi.un.org/files/v1/app/wiki/UN
  SD_Method_trade_data_processing_v6-17_Jun_2019.pdf), sections I and II.

     There are three methods because the most accurate one is not always possible. Each row uses the first
  one that works, from most to least accurate:
     - **Weight reported in another column.** Some countries record a second quantity in kilograms. That is
  the actual weight, so no estimate is needed.
     - **The country's own price.** Weight = value ÷ price per kg. The price comes from the same country's
  rows that do have weights (same HS code, year and flow). This is the closest match, because prices differ
  between countries. It needs at least 3 such rows.
     - **The world price.** If the country has too few rows with weights, the price used is the median price
  per kg of all reporting countries for that HS code in the previous year, with extreme prices removed.
  This is the least precise, so it is the last resort.

     Examples from the data (export rows with no weight):

     | Exporter → destination | HS code | Year | Value (US$) | Method | Calculation | Weight (tonnes) |
     |---|---|---|---|---|---|---|
     | Israel → USA | 390610 (acrylic) | 2020 | 610,000 | Weight in another column | quantity reported:
  141,819 kg | 142 |
     | Spain → Italy | 390110 (polyethylene) | 2022 | 147,016,900 | Country's own price | 147,016,900 ÷
  $1.54 per kg (Spain's 2022 export price for this code) | 95,234 |
     | Egypt → USA | 390760 (PET) | 2021 | 102,642,400 | World price | 102,642,400 ÷ $0.72 per kg (median
  world price for this code, 2020) | 142,174 |

  Every row is labelled as reported or estimated. Leaving the estimated rows out changes world exports by
  only 0.2–0.6% a year and does not change the trend.

  6. **Mirror data.** Countries that did not report some years, such as Taiwan, Iran, the UAE, Viet Nam and
  Russia, are filled from their partners' reports. The partner figures are adjusted for how complete
  reporting is each year and for each country's usual reporting gap. Mirror data is used only where a
  country has no report of its own.

  7. **Robustness check.** The countries that report to UN Comtrade change from year to year. Some report
  late (many have not yet sent 2024 or 2025 data), and some stop, like Russia in 2022. So a rise or fall in
  world trade could simply come from more or fewer countries reporting, not from a real change in trade.

     To test this, the trend is recalculated using only the 110 countries that reported in every year from
  2020 to 2025, with their own reports only (no mirror data). Their exports grew 7% between 2020 and 2025;
  the headline figure, using all countries, grew 4%. Both show growth, so the trend is real and not caused
  by changes in who reported.

  8. **Regions.** Countries are grouped into UN M49 regions. Asia is split into East Asia, Southeast Asia,
  South Asia, the Middle East and Central Asia. North America is the USA and Canada; Mexico is in Latin
  America.

  9. **One source for each trade flow.** Every shipment shows up twice in UN Comtrade: the exporting country
  reports it as an export, and the importing country reports it as an import. The two figures rarely match,
  because of timing, transit through other countries and different ways of measuring. For example, the
  USA's reported exports to Mexico and Mexico's reported imports from the USA are different numbers.

     Mixing the two would make the results disagree with each other. So we use only the exporters' reports.
  What a country *received* is what all other countries say they sent to it. This way every figure,
  including imports, net trade (exports minus imports), regional totals and the sea estimates, comes from
  the same table and adds up. The importers' own reports are used only to fill in countries that did not
  report their exports (step 6).

  10. **Sea estimate.** UN Comtrade counts trade by any transport mode, and the four largest exporters do
  not split their trade by mode. So the share that travels by sea is estimated:
      - **Reported mode:** use the sea share where the exporter or importer reported it.
      - **Ocean crossings:** count routes between different landmasses (for example USA → Germany) as 100%
  sea. Landmasses and land borders come from the world map file.
      - **Everything else:** estimate from similar known routes.

      In tests on routes with a reported mode, the estimate was within −11% to +4% of the reported sea
  volume. About 69% of the 2025 sea volume rests on a reported mode or an ocean crossing rather than an
  estimate.

  ## Main findings

  **World trade**
  - **About 159 million tonnes a year.** World nurdle exports went from 152.9 million tonnes in 2020 to
  158.8 million tonnes in 2025 (+4%). That is about 435,000 tonnes a day.
  - **China overtook the USA as the largest exporter.** China's exports grew from 6.6 to 21.1 million tonnes
  between 2020 and 2025, moving it from 7th place to 1st. The USA was 2nd in 2025, with 19.2 million
  tonnes. *(Chart F2)*
  - **China went from a big net importer to nearly balanced trade.** Its imports fell from 36.5 to 25.4
  million tonnes (−30%). Its net trade went from −29.9 to −4.3 million tonnes.
  - **The top 5 exporters hold nearly half the market.** Their share of world exports rose from 39.3% in
  2020 to 47.2% in 2025. In 2025 they were China, the USA, Saudi Arabia, South Korea and Singapore.
  - **Pellets reach almost every country.** 226 countries and territories received pellets in 2025.
  - **Pellets travel further.** The share of exports staying inside their own region fell from 43.7% in 2020
  to 37.4% in 2025.

  **By sea (estimate)**
  - **About two in three tonnes travel by sea.** Sea-borne exports rose from 97.7 million tonnes in 2020
  (64% of all exports) to 107.5 million tonnes in 2025 (68%). Sea volume grew 10%, faster than all exports
  (+4%). *(Chart G1)*
  - **Three regions ship the surplus out by sea.** In 2025, net sea exports were:
    - Middle East: +13.9 million tonnes
    - North America: +10.7 million
    - East Asia: +9.4 million (−8.9 million in 2020)

    *(Chart G4)*
  - **Africa, Latin America, Europe and South Asia depend most on pellets arriving by sea.** In 2025 they
  received more by sea than they sent out:
    - Africa: 10.2 million tonnes
    - Latin America: 8.2 million
    - Europe: 6.3 million
    - South Asia: 5.8 million

    *(Chart G4)*
  - **By country, Saudi Arabia, South Korea and the USA are the biggest net senders by sea.** In 2025:
    - Saudi Arabia: +12.4 million tonnes
    - South Korea: +11.6 million
    - USA: +10.2 million

    The biggest net receivers by sea were:
    - Viet Nam: −5.5 million
    - India: −5.0 million
    - China: −4.6 million

    *(Chart G8)*
  - **69% of US exports go by sea.** The rest goes mostly by rail and road to Mexico and Canada. From 2021
  to 2025, the largest destinations of US sea exports were China (10.7 million tonnes), Brazil (6.4 million)
  and Belgium (5.6 million). *(Charts G6, G7)*

  ## Limitations

  - **Reported trade only.** Smuggling and unrecorded trade are not captured.
  - **2024–2025 are still being filled in.** UN Comtrade is still adding reports for these years. Mirror
  fill covers the gap, but figures may shift slightly with a later download.
  - **Transit hubs.** Belgium, the Netherlands and Singapore re-export pellets made elsewhere.
  - **Sea estimate.** Transport mode is reported by only 57–77 countries a year, mostly in Europe. Mode is
  recorded at the border, so some sea legs further along a route are missed. Trade inside a country (for
  example from a plant to its port) is not included.

  ## Files in this repository

  | File | What it is |
  |---|---|
  | [`polymer_trade_analysis_2020_2025_chart_data.ipynb`](polymer_trade_analysis_2020_2025_chart_data.ipynb)
  | The full analysis: methodology (Part A), data checks (Part B), building the dataset (Part C), findings
  (Part D), limitations (Part E), chart data (Part F) and the sea estimate (Part G). |
  | [`findings_notes.md`](findings_notes.md) | The findings written out as short notes, with the figures
  behind each one. |
  | [`comtrade_bulk_download.py`](comtrade_bulk_download.py) | Downloads each country's yearly trade file
  from the UN Comtrade Bulk API and keeps only the plastic pellet codes. Saves one CSV per country and year
  in `filtered/`. |
  | [`comtrade_missing_codes.py`](comtrade_missing_codes.py) | Downloads the HS codes missing from the bulk
  download (added in later HS revisions) from the UN Comtrade Data API, then joins all files into
  `polymer_trade_combined.csv`. |
  | [`un_m49_regions.csv`](un_m49_regions.csv) | UN M49 country list with regions, used to group countries
  into world regions. |
  | [`countries-50m.json`](countries-50m.json) | World map (country outlines), used to find which countries
  share a land border or a landmass for the sea estimate. |
  | [`charts/`](charts/) | The data behind each chart in the story, ready to paste into Datawrapper. |

  ### Chart data (`charts/`)
  
  | File | Chart |
  |---|---|
  | [`F2_top_exporters.csv`](charts/F2_top_exporters.csv) | The 10 largest exporters per year: China
  overtakes the USA |
  | [`G1_sea_share.csv`](charts/G1_sea_share.csv) | World pellet exports per year, by sea versus land, air
  and other transport |
  | [`G4_sea_net_panels.csv`](charts/G4_sea_net_panels.csv) | Net sea trade per region per year (sent out by
  sea minus received by sea) |
  | [`G6_sea_usa_destinations.csv`](charts/G6_sea_usa_destinations.csv) | Where US exports by sea gained and
  lost, 2020 to 2025 |
  | [`G7_us_sea_totals.csv`](charts/G7_us_sea_totals.csv) | The top 15 destinations of US exports by sea,
  total for 2021–2025 |
  | [`G8_sea_net_countries.csv`](charts/G8_sea_net_countries.csv) | Net sea trade per year for the 5 biggest
  net senders and 5 biggest net receivers |
  
