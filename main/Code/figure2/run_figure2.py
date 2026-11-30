#!/usr/bin/env python
"""Reproduce Figure 2: rolling importance by announcement type."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PACKAGE_ROOT / "Data" / "table2" / "monthly_abs_change.csv"
OUTPUT_DIR = PACKAGE_ROOT / "Figures" / "figure2"
sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import ASSETS, EVENTS, LAST_SAMPLE_DATE, SAMPLE_PERIOD


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(INPUT_FILE)

    fig, axes = plt.subplots(2, 2, figsize=(10, 9), layout="constrained")

    for index, ax in enumerate(axes.flat):
        asset_data = data[data["asset"] == ASSETS[index]].sort_values("month")
        dates = pd.to_datetime(asset_data["month"], format="%Y-%m")

        for event, label in EVENTS:
            ax.plot(
                dates,
                asset_data[event].rolling(window=6).sum(),
                label=label,
            )

        ax.set_title(ASSETS[index])
        ax.set_ylabel("Six-month sum of |log change|")
        ax.set_xlim(right=LAST_SAMPLE_DATE.tz_localize(None))
        ax.tick_params(axis="x", labelrotation=30)
        if index == 0:
            ax.legend(fontsize=8)
    fig.suptitle(f"{SAMPLE_PERIOD} | Common sample | Endpoint gaps ≤5 min", fontsize=11)

    output = OUTPUT_DIR / "figure2.png"
    fig.savefig(output, dpi=200)
    plt.close(fig)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
