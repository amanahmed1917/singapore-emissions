"""
Singapore's emissions story: analysis and charts.

Run from the project folder:    python analysis.py

Reads : data/raw/owid-co2-data.csv   (the original download, never edited)
Writes: data/processed/*.csv          small tables behind the charts
        data/processed/key_numbers.json   every number quoted in the report and slides
        figures/*.png                 the 8 charts

Rule for this project: every derived figure (growth, % change, index, share,
rank) is computed HERE, so you can see exactly how it was made. Chart titles
are built from the computed numbers, so a title can never drift from the data.
"""
import json
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # draw to files only, no pop-up windows
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# ----------------------------------------------------------------------------
# 1. Settings
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "owid-co2-data.csv"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
PROCESSED.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

COUNTRIES = ["Singapore", "Malaysia", "Indonesia", "Thailand", "Vietnam", "Philippines"]
PEERS = COUNTRIES[1:]
START_YEAR = 1990
LAST_YEAR = 2025       # last year with CO2 data (verified in section 3)
LAST_GDP_YEAR = 2022   # GDP and CO2-per-GDP stop here (verified in section 3)
CONS_YEAR = 2024       # last year with consumption-based CO2 (verified in section 3)

# Colours: Singapore teal (same as the portfolio site), everything else grey.
TEAL = "#0f766e"
GREY = "#9ca3af"
DARK = "#374151"
LIGHT = "#d1d5db"
TEXT = "#1f2937"

# The data accessed date is recorded in data/SOURCES.md.
SRC = ("Source: Our World in Data, CO2 and greenhouse gas emissions dataset (legacy CSV, "
       "accessed 2026-12-19), built on the Global Carbon Budget 2026. Territorial "
       "(production-based) CO2, in line with the dataset's main series.")
SRC_GDP = SRC + " GDP: Maddison Project Database 2023, international-$ at 2011 prices."

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "font.size": 11,
    "text.color": TEXT, "axes.labelcolor": TEXT, "axes.edgecolor": "#6b7280",
    "xtick.color": "#4b5563", "ytick.color": "#4b5563",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e5e7eb", "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})

# ----------------------------------------------------------------------------
# 2. Load the raw file and keep only what we need (filtering rows)
# ----------------------------------------------------------------------------
raw = pd.read_csv(RAW)
# Keep rows where the country is one of our six AND the year is 1990 or later.
d = raw[raw["country"].isin(COUNTRIES) & (raw["year"] >= START_YEAR)].copy()
d = d.sort_values(["country", "year"]).reset_index(drop=True)

# ----------------------------------------------------------------------------
# 3. Sanity checks: the script stops loudly if the data is not what we assumed
# ----------------------------------------------------------------------------
assert set(d["country"]) == set(COUNTRIES)
assert (d.groupby("country")["year"].count() == LAST_YEAR - START_YEAR + 1).all()
for col, last in [("co2", LAST_YEAR), ("co2_per_capita", LAST_YEAR), ("gdp", LAST_GDP_YEAR),
                  ("co2_per_gdp", LAST_GDP_YEAR), ("consumption_co2", CONS_YEAR)]:
    last_seen = d[d[col].notna()].groupby("country")["year"].max()
    assert (last_seen == last).all(), f"{col}: last year is not {last} for every country"
    first_seen = d[d[col].notna()].groupby("country")["year"].min()
    assert (first_seen == START_YEAR).all(), f"{col}: gaps at the start"

# The fuel columns must add up to total CO2. If they do, a blank fuel value
# (e.g. Singapore gas in 1990-91) means "none used", so we can treat it as 0.
FUEL_COLS = ["coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "other_industry_co2"]
d["fuel_sum"] = d[FUEL_COLS].sum(axis=1)  # blanks count as 0
assert (d["co2"] - d["fuel_sum"]).abs().max() < 0.01, "fuel columns do not add up to total CO2"
# Consumption-based = production-based + net imports of CO2 (trade_co2).
chk = d[d["year"] <= CONS_YEAR]
assert (chk["consumption_co2"] - chk["co2"] - chk["trade_co2"]).abs().max() < 0.01


def val(col, country, year):
    """One number from the table: column, country, year."""
    return float(d.loc[(d["country"] == country) & (d["year"] == year), col].iloc[0])


def pct(new, old):
    """Percentage change from old to new."""
    return (new / old - 1) * 100


def wide(col):
    """Reshape to one column per country, one row per year."""
    return d.pivot(index="year", columns="country", values=col)[COUNTRIES]


# ----------------------------------------------------------------------------
# 4. Derived numbers
# ----------------------------------------------------------------------------
K = {}  # key numbers, saved to JSON at the end

# --- Singapore total CO2 (chart 1)
sg = d[d["country"] == "Singapore"].set_index("year")
K["sg_co2_1990"] = val("co2", "Singapore", 1990)
K["sg_co2_2025"] = val("co2", "Singapore", LAST_YEAR)
K["sg_co2_change_1990_2025_pct"] = pct(K["sg_co2_2025"], K["sg_co2_1990"])
nineties = sg.loc[1990:1999, "co2"]
K["sg_co2_1990s_min"], K["sg_co2_1990s_min_year"] = float(nineties.min()), int(nineties.idxmin())
K["sg_co2_1990s_max"], K["sg_co2_1990s_max_year"] = float(nineties.max()), int(nineties.idxmax())

# --- Decoupling: GDP, population, CO2 for Singapore, 1990 = 100 (chart 2)
idx_sg = pd.DataFrame({
    "GDP": sg["gdp"], "Population": sg["population"], "CO2 emissions": sg["co2"],
}).loc[START_YEAR:LAST_GDP_YEAR]
idx_sg = idx_sg / idx_sg.loc[START_YEAR] * 100
K["sg_gdp_multiple_1990_2022"] = float(idx_sg.loc[LAST_GDP_YEAR, "GDP"] / 100)
K["sg_pop_multiple_1990_2022"] = float(idx_sg.loc[LAST_GDP_YEAR, "Population"] / 100)
K["sg_co2_change_1990_2022_pct"] = float(idx_sg.loc[LAST_GDP_YEAR, "CO2 emissions"] - 100)

# --- Total CO2 as a multiple of 1990, all six (chart 3)
co2_multiple = {c: val("co2", c, LAST_YEAR) / val("co2", c, START_YEAR) for c in COUNTRIES}
K["co2_multiple_1990_2025"] = co2_multiple
K["peer_multiple_min"] = min(co2_multiple[c] for c in PEERS)
K["peer_multiple_max"] = max(co2_multiple[c] for c in PEERS)

# --- CO2 per person (chart 4)
pc = wide("co2_per_capita")
K["per_person_1990"] = {c: float(pc.loc[START_YEAR, c]) for c in COUNTRIES}
K["per_person_2025"] = {c: float(pc.loc[LAST_YEAR, c]) for c in COUNTRIES}
K["sg_per_person_change_1990_2025_pct"] = pct(K["per_person_2025"]["Singapore"], K["per_person_1990"]["Singapore"])
rank_pc_2025 = pc.loc[LAST_YEAR].sort_values(ascending=False)
K["per_person_rank_2025"] = list(rank_pc_2025.index)
K["malaysia_per_person_multiple_1990_2025"] = K["per_person_2025"]["Malaysia"] / K["per_person_1990"]["Malaysia"]

# --- CO2 per dollar of GDP (chart 5), kg CO2 per international-$
pg = wide("co2_per_gdp").loc[:LAST_GDP_YEAR]
K["per_gdp_1990"] = {c: float(pg.loc[START_YEAR, c]) for c in COUNTRIES}
K["per_gdp_2022"] = {c: float(pg.loc[LAST_GDP_YEAR, c]) for c in COUNTRIES}
K["sg_per_gdp_change_1990_2022_pct"] = pct(K["per_gdp_2022"]["Singapore"], K["per_gdp_1990"]["Singapore"])
K["per_gdp_rank_1990_high_to_low"] = list(pg.loc[START_YEAR].sort_values(ascending=False).index)
K["per_gdp_rank_2022_high_to_low"] = list(pg.loc[LAST_GDP_YEAR].sort_values(ascending=False).index)

# --- Fuel mix (charts 6 and 7). Blank fuel values are 0 (checked in section 3).
fuel = d.copy()
fuel[FUEL_COLS] = fuel[FUEL_COLS].fillna(0)
fuel["other"] = fuel["co2"] - fuel["coal_co2"] - fuel["oil_co2"] - fuel["gas_co2"]  # cement, flaring, other
for f in ["coal_co2", "oil_co2", "gas_co2", "other"]:
    fuel[f.replace("_co2", "") + "_share"] = fuel[f] / fuel["co2"] * 100
fs = fuel[fuel["country"] == "Singapore"].set_index("year")
K["sg_fuel_share_1990"] = {k: float(fs.loc[START_YEAR, k + "_share"]) for k in ["coal", "oil", "gas", "other"]}
K["sg_fuel_share_2025"] = {k: float(fs.loc[LAST_YEAR, k + "_share"]) for k in ["coal", "oil", "gas", "other"]}
K["sg_fuel_mt_2025"] = {k: float(fs.loc[LAST_YEAR, k]) for k in ["coal_co2", "oil_co2", "gas_co2", "other"]}
K["fuel_share_2025_by_country"] = {
    c: {k: float(fuel.loc[(fuel.country == c) & (fuel.year == LAST_YEAR), k + "_share"].iloc[0])
        for k in ["coal", "oil", "gas", "other"]} for c in COUNTRIES}

# --- Production vs consumption per person (chart 8)
prod = {c: val("co2_per_capita", c, CONS_YEAR) for c in COUNTRIES}
cons = {c: val("consumption_co2_per_capita", c, CONS_YEAR) for c in COUNTRIES}
K["prod_per_person_2024"], K["cons_per_person_2024"] = prod, cons
K["sg_consumption_to_production_ratio_2024"] = cons["Singapore"] / prod["Singapore"]
K["peer_max_ratio_between_measures_2024"] = max(max(cons[c] / prod[c], prod[c] / cons[c]) for c in PEERS)
K["sg_co2_production_mt_2024"] = val("co2", "Singapore", CONS_YEAR)
K["sg_co2_consumption_mt_2024"] = val("consumption_co2", "Singapore", CONS_YEAR)

# --- Check that the claims in the chart titles are true before we write them
assert rank_pc_2025.index[0] == "Singapore" and rank_pc_2025.index[1] == "Malaysia"
assert K["per_gdp_rank_1990_high_to_low"][0] == "Singapore"
assert K["per_gdp_rank_2022_high_to_low"][-1] == "Singapore"
assert K["peer_max_ratio_between_measures_2024"] < 1.5
assert K["sg_fuel_share_1990"]["oil"] > 95

# --- Save the tidy tables
cols = ["country", "year", "population", "gdp", "co2", "co2_per_capita", "co2_per_gdp",
        "coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "consumption_co2",
        "consumption_co2_per_capita", "trade_co2"]
d[cols].to_csv(PROCESSED / "six_countries_1990_onward.csv", index=False)
idx_sg.round(2).to_csv(PROCESSED / "singapore_index_1990_100.csv")
fuel[fuel.year == LAST_YEAR][["country", "year", "co2", "coal_share", "oil_share", "gas_share", "other_share"]] \
    .round(2).to_csv(PROCESSED / "fuel_shares_2025.csv", index=False)
pd.DataFrame({"production_t_per_person": prod, "consumption_t_per_person": cons}).round(2) \
    .to_csv(PROCESSED / "production_vs_consumption_2024.csv")
with open(PROCESSED / "key_numbers.json", "w") as fh:
    json.dump(K, fh, indent=2)


# ----------------------------------------------------------------------------
# 5. Chart helpers (same look for every chart)
# ----------------------------------------------------------------------------
def new_fig(right=0.84, left=0.085):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(left=left, right=right, top=0.80, bottom=0.20)
    return fig, ax


def finish(fig, title, source, filename):
    """Action title at the top (the takeaway as a sentence), source line at the bottom."""
    wrapped = textwrap.fill(title, 72)
    n_lines = wrapped.count("\n") + 1
    fig.subplots_adjust(top=0.975 - 0.052 * n_lines - 0.06)  # leave room for the title
    fig.text(0.01, 0.975, wrapped, ha="left", va="top",
             fontsize=13.5, fontweight="bold", color=TEXT, linespacing=1.25)
    fig.text(0.01, 0.015, textwrap.fill(source, 128), ha="left", va="bottom",
             fontsize=7.5, color="#6b7280")
    fig.savefig(FIGURES / filename, dpi=200)
    plt.close(fig)


def spread(values, min_gap):
    """Nudge label positions apart so end-of-line labels do not overlap."""
    items = sorted(values.items(), key=lambda kv: kv[1])
    out, prev = {}, None
    for name, y in items:
        if prev is not None and y - prev < min_gap:
            y = prev + min_gap
        out[name] = y
        prev = y
    return out


def end_labels(ax, ends, fmt, last_x, top):
    adj = spread(ends, 0.055 * top)
    for name, y in ends.items():
        sg_ = name == "Singapore"
        ax.annotate(f"{name} {y:{fmt}}", xy=(last_x, adj[name]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10,
                    color=TEAL if sg_ else DARK, fontweight="bold" if sg_ else "normal",
                    annotation_clip=False)


def six_line_chart(table, last_year, title, ylabel, source, filename, fmt):
    fig, ax = new_fig()
    for c in PEERS:
        ax.plot(table.index, table[c], color=GREY, lw=1.7, zorder=2)
    ax.plot(table.index, table["Singapore"], color=TEAL, lw=3.2, zorder=3)
    top = float(table.max().max()) * 1.08
    ax.set_xlim(START_YEAR, last_year)
    ax.set_ylim(0, top)
    ax.set_xticks(range(START_YEAR, last_year + 1, 5))
    ax.set_ylabel(ylabel)
    end_labels(ax, {c: float(table.loc[last_year, c]) for c in COUNTRIES}, fmt, last_year, top)
    finish(fig, title, source, filename)


# ----------------------------------------------------------------------------
# 6. The 8 charts. One message each; the title is the takeaway.
# ----------------------------------------------------------------------------
# Chart 1: Singapore's total CO2 over time
fig, ax = new_fig(right=0.95)
ax.plot(sg.index, sg["co2"], color=TEAL, lw=3.2)
ax.set_xlim(START_YEAR, LAST_YEAR)
ax.set_ylim(0, float(sg["co2"].max()) * 1.18)
ax.set_xticks(range(START_YEAR, LAST_YEAR + 1, 5))
ax.set_ylabel("Million tonnes of CO2")
for yr, dx, dy, ha in [(START_YEAR, 8, -22, "left"), (K["sg_co2_1990s_max_year"], 0, 12, "center"),
                       (LAST_YEAR, -2, 12, "right")]:
    v = float(sg.loc[yr, "co2"])
    ax.annotate(f"{yr}: {v:.1f}", xy=(yr, v), xytext=(dx, dy),
                textcoords="offset points", ha=ha, fontsize=10, color=TEAL, fontweight="bold")
    ax.plot([yr], [v], "o", color=TEAL, zorder=4)
finish(fig,
       f"Singapore's CO2 emissions in {LAST_YEAR} were {K['sg_co2_change_1990_2025_pct']:.0f}% above 1990, "
       f"with 1990s swings between {K['sg_co2_1990s_min']:.0f} and {K['sg_co2_1990s_max']:.0f} million tonnes",
       SRC, "fig1_singapore_total_co2.png")

# Chart 2: GDP vs population vs CO2 for Singapore (1990 = 100)
fig, ax = new_fig(right=0.76)
styles = {"GDP": (DARK, 2.2), "Population": (GREY, 2.2), "CO2 emissions": (TEAL, 3.4)}
for name, (colr, lw) in styles.items():
    ax.plot(idx_sg.index, idx_sg[name], color=colr, lw=lw, zorder=3 if name == "CO2 emissions" else 2)
top = float(idx_sg.max().max()) * 1.08
ax.set_xlim(START_YEAR, LAST_GDP_YEAR)
ax.set_ylim(0, top)
ax.set_xticks(range(START_YEAR, LAST_GDP_YEAR + 1, 5))
ax.set_ylabel("Index, 1990 = 100")
adj = spread({n: float(idx_sg.loc[LAST_GDP_YEAR, n]) for n in styles}, 0.055 * top)
for name, (colr, lw) in styles.items():
    ax.annotate(f"{name} {idx_sg.loc[LAST_GDP_YEAR, name]:.0f}", xy=(LAST_GDP_YEAR, adj[name]),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=10,
                color=TEAL if name == "CO2 emissions" else DARK,
                fontweight="bold" if name == "CO2 emissions" else "normal", annotation_clip=False)
finish(fig,
       f"Singapore's economy grew {K['sg_gdp_multiple_1990_2022']:.1f}× between 1990 and {LAST_GDP_YEAR}, "
       f"while its CO2 emissions rose only {K['sg_co2_change_1990_2022_pct']:.0f}%",
       SRC_GDP + f" Index chart ends in {LAST_GDP_YEAR}, the last year with GDP data.",
       "fig2_decoupling.png")

# Chart 3: total CO2 in 2025 as a multiple of 1990, all six
fig, ax = new_fig(right=0.95, left=0.15)
order = ["Singapore"] + sorted(PEERS, key=lambda c: co2_multiple[c])
vals = [co2_multiple[c] for c in order]
ax.barh(order, vals, color=[TEAL if c == "Singapore" else GREY for c in order], height=0.62)
ax.invert_yaxis()
ax.axvline(1, color=DARK, lw=1, ls="--")
ax.set_xlim(0, max(vals) * 1.12)
ax.grid(axis="y", visible=False)
ax.set_xlabel(f"Total CO2 in {LAST_YEAR} as a multiple of 1990 (1.0 = no change)")
for i, v in enumerate(vals):
    ax.text(v + max(vals) * 0.01, i, f"{v:.1f}×", va="center", fontsize=10.5,
            color=TEAL if order[i] == "Singapore" else DARK,
            fontweight="bold" if order[i] == "Singapore" else "normal")
finish(fig,
       f"Singapore's emissions grew {co2_multiple['Singapore']:.1f}× since 1990, against "
       f"{K['peer_multiple_min']:.0f}× to {K['peer_multiple_max']:.0f}× for its five ASEAN peers",
       SRC, "fig3_total_growth_multiple.png")

# Chart 4: CO2 per person, six countries
six_line_chart(
    pc, LAST_YEAR,
    f"Singapore's emissions per person fell {abs(K['sg_per_person_change_1990_2025_pct']):.0f}% since 1990 but are "
    f"still the highest of the six, with Malaysia close behind",
    "Tonnes of CO2 per person", SRC, "fig4_per_person.png", ".1f")

# Chart 5: CO2 per dollar of GDP, six countries (ends 2022)
six_line_chart(
    pg, LAST_GDP_YEAR,
    f"Singapore cut its CO2 per dollar of GDP by {abs(K['sg_per_gdp_change_1990_2022_pct']):.0f}% between 1990 and "
    f"{LAST_GDP_YEAR}, from the highest of the six to the lowest",
    "kg of CO2 per $ of GDP",
    SRC_GDP + f" Chart ends in {LAST_GDP_YEAR}, the last year with GDP data.",
    "fig5_per_gdp.png", ".2f")

# Chart 6: Singapore's CO2 by fuel over time (stacked area)
fig, ax = new_fig(right=0.80)
# Cement, flaring and other are zero or negligible for Singapore, so they are left out of the picture.
assert fs["other"].max() < 0.01
parts = [("Oil", fs["oil_co2"], GREY), ("Gas", fs["gas_co2"], TEAL), ("Coal", fs["coal_co2"], DARK)]
ax.stackplot(fs.index, [p[1] for p in parts], colors=[p[2] for p in parts], labels=[p[0] for p in parts])
ax.set_xlim(START_YEAR, LAST_YEAR)
ax.set_ylim(0, float(fs["co2"].max()) * 1.05)
ax.set_xticks(range(START_YEAR, LAST_YEAR + 1, 5))
ax.set_ylabel("Million tonnes of CO2")
handles, labels = ax.get_legend_handles_labels()
ax.legend(handles[::-1], labels[::-1], loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
finish(fig,
       f"Singapore shifted from oil to gas: oil supplied {K['sg_fuel_share_1990']['oil']:.1f}% of its CO2 in 1990 "
       f"but {K['sg_fuel_share_2025']['oil']:.0f}% in {LAST_YEAR}, while gas rose from zero to {K['sg_fuel_share_2025']['gas']:.0f}%",
       SRC + " Blank fuel values are shown as zero: the fuel columns add up exactly to total CO2. "
             "Cement and flaring are negligible for Singapore and not drawn.",
       "fig6_singapore_fuel_mix.png")

# Chart 7: fuel mix in 2025, six countries (100% bars)
fig, ax = new_fig(right=0.95, left=0.15)
sh = {c: K["fuel_share_2025_by_country"][c] for c in COUNTRIES}
order = ["Singapore"] + sorted(PEERS, key=lambda c: -sh[c]["coal"])
left = np.zeros(len(order))
for key, name, colr in [("coal", "Coal", DARK), ("oil", "Oil", GREY), ("gas", "Gas", TEAL),
                        ("other", "Cement, flaring and other", LIGHT)]:
    w = np.array([sh[c][key] for c in order])
    ax.barh(order, w, left=left, color=colr, label=name, height=0.62)
    for i, (x0, wi) in enumerate(zip(left, w)):
        if wi >= 7:
            ax.text(x0 + wi / 2, i, f"{wi:.0f}%", ha="center", va="center", fontsize=9.5,
                    color="white" if key in ("coal", "gas") else TEXT)
    left += w
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.grid(axis="y", visible=False)
ax.set_xlabel(f"Share of each country's {LAST_YEAR} CO2 emissions, by fuel (%)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, frameon=False)
finish(fig,
       f"Coal supplies {sh['Indonesia']['coal']:.0f}% of Indonesia's and {sh['Vietnam']['coal']:.0f}% of Vietnam's CO2, "
       f"but only {sh['Singapore']['coal']:.0f}% of Singapore's",
       SRC + " This is CO2 by fuel, not an energy mix: the dataset has no energy-share-by-source columns.",
       "fig7_fuel_mix_by_country.png")

# Chart 8: production vs consumption per person in 2024
fig, ax = new_fig(right=0.95)
x = np.arange(len(COUNTRIES))
wd = 0.38
for i, c in enumerate(COUNTRIES):
    colr = TEAL if c == "Singapore" else GREY
    ax.bar(i - wd / 2, prod[c], wd, color=colr)
    ax.bar(i + wd / 2, cons[c], wd, color=colr, alpha=0.45, hatch="///", edgecolor="white")
    ax.text(i - wd / 2, prod[c] + 0.5, f"{prod[c]:.1f}", ha="center", fontsize=9.5)
    ax.text(i + wd / 2, cons[c] + 0.5, f"{cons[c]:.1f}", ha="center", fontsize=9.5,
            fontweight="bold" if c == "Singapore" else "normal")
ax.set_xticks(x)
ax.set_xticklabels(COUNTRIES)
ax.grid(axis="x", visible=False)
ax.set_ylim(0, max(cons.values()) * 1.12)
ax.set_ylabel(f"Tonnes of CO2 per person, {CONS_YEAR}")
ax.legend(handles=[Patch(facecolor=DARK, label="Production-based: emitted inside the country"),
                   Patch(facecolor=DARK, alpha=0.45, hatch="///", edgecolor="white",
                         label="Consumption-based: includes imports, excludes exports")],
          loc="upper right", frameon=False, fontsize=9.5)
finish(fig,
       f"Counting imported emissions, Singapore's footprint is {cons['Singapore']:.0f} tonnes per person, "
       f"{K['sg_consumption_to_production_ratio_2024']:.1f}× its territorial figure; for its peers the two "
       f"measures differ by under {np.ceil(K['peer_max_ratio_between_measures_2024'] * 10) / 10:.1f}×",
       SRC + f" Consumption-based CO2 is a model estimate and ends in {CONS_YEAR}.",
       "fig8_production_vs_consumption.png")

# ----------------------------------------------------------------------------
# 7. Print a summary so you can read the numbers in the terminal
# ----------------------------------------------------------------------------
print("All checks passed. 8 charts written to figures/, tables to data/processed/.")
print(json.dumps(K, indent=2))
