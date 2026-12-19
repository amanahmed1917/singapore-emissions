"""Analysis for "Singapore's emissions story in 8 charts".

Reads the raw Our World in Data CO2 dataset from data/raw, computes every
derived figure (growth, % change, rankings) and writes cleaned tables to
data/processed. Charts are added once the storyline is agreed.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

COUNTRIES = ["Singapore", "Malaysia", "Indonesia", "Thailand", "Vietnam", "Philippines"]
START_YEAR = 1990

# Chart style: Singapore in the portfolio site's teal, peers in grey.
SINGAPORE_COLOUR = "#0f766e"
PEER_COLOUR = "#9ca3af"


def main() -> None:
    pass


if __name__ == "__main__":
    main()
