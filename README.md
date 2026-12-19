# Singapore's emissions story in 8 charts

**Key finding:** Singapore's economy grew 6.7× between 1990 and 2022 while its CO2 emissions rose only 10%, taking it from the highest to the lowest CO2 per dollar of GDP among six ASEAN economies.

![Singapore's economy grew 6.7 times between 1990 and 2022, while its CO2 emissions rose only 10%.](figures/fig2_decoupling.png)

- 📄 Report: https://amanahmed1917.github.io/singapore-emissions/report.html
- 📊 Slides: https://amanahmed1917.github.io/singapore-emissions/slides.html · PDF: `slides.pdf` in this repository (added once exported)

## Question

How has Singapore's emissions profile changed since 1990, and how does it compare with ASEAN peers (Malaysia, Indonesia, Thailand, Vietnam, Philippines) per person and per dollar of GDP?

## Approach

- **Data:** Our World in Data CO2 and greenhouse gas emissions dataset (legacy CSV, accessed 2026-12-19), built on the Global Carbon Budget 2026 and the Maddison Project Database 2023. Raw files are in `data/raw/` and never edited.
- **Method:** `analysis.py` checks the raw data (row counts, fuel columns sum to total CO2), computes every number quoted and draws 8 charts. All main series are territorial (production-based) CO2.
- **Presentation:** a Quarto website with a 4-page report and an 8-slide reveal.js deck.
- **Tools:** Python (pandas, matplotlib), Quarto, Claude Code, GitHub Pages.

## Findings

- **Decoupling:** 1990 to 2022, GDP rose 6.7×, population 1.9× and CO2 10%. Per person, emissions fell 39% (1990 to 2025); per dollar of GDP they fell 84% (1990 to 2022).
- **Still highest per person, peers closing:** Singapore emitted 9.2 tonnes per person in 2025 against 8.5 for Malaysia, which is 2.8× its 1990 level. Peers' totals grew 3× to 17× since 1990 against 1.2× for Singapore.
- **Cleaner fuel mix, large imported footprint:** coal is 3% of Singapore's CO2 against 51% to 58% in Indonesia, Vietnam and the Philippines. Counting imports, Singapore's 2024 footprint is 32.3 tonnes per person, 3.5× its territorial figure.

## Recommendations

- Measure and disclose value-chain (scope 3) emissions, not just operational ones.
- Aim efficiency and fuel-switching at oil and gas, which supply 56% and 40% of Singapore's CO2.
- Review the carbon intensity of regional suppliers and markets.

(These are judgements drawn from the charts; the data does not test them.)

## Limitations

- Per-GDP charts end in 2022 (GDP data stops there); consumption-based CO2 is a modelled estimate ending in 2024; the 1990s series is volatile, so "change since 1990" depends on the baseline year.
- "Per dollar of GDP" is country-level and purchasing-power-adjusted (international dollars, 2011 prices), not company-level. CO2 by fuel is not an energy mix, and OWID's repository was archived on 2026-12-15, so the data will not update.

## Inspiration and sources

Project brief from a portfolio roadmap for data and consulting internships. Data: Our World in Data (CC BY 4.0); third-party data inside it keeps its original licences. See `data/SOURCES.md`.
Every number in the report is computed in `analysis.py` from `data/raw/` and saved in `data/processed/key_numbers.json`.

## Tools

Python (pandas, matplotlib), Quarto, Claude Code, GitHub Pages

## Reproduce

```bash
source ~/projects/.venv/bin/activate
python analysis.py        # checks the data, writes figures/ and data/processed/
quarto render             # builds the site into _site/
```
