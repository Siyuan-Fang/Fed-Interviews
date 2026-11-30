#!/usr/bin/env python
"""Reproduce Figure 1: histograms of announcement effects."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PACKAGE_ROOT / "Figures" / "figure1"
sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import SAMPLE_PERIOD, load_event_samples

ASSETS = ["ED2", "ED4", "SP500"]
EVENTS = [
    ("fomc_announcement", "FOMC Announcement effects"),
    ("chair_speeches", "Fed Chair effects"),
    ("interviews", "Calendar interview effects"),
]


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    data_list = []
    titles = []
    samples = {event: load_event_samples(event) for event, _ in EVENTS}
    for asset in ASSETS:
        for event_key, event_title in EVENTS:
            matched = samples[event_key][asset]
            data_list.append(matched["change"] * 100)
            titles.append(f"{event_title}\n{asset}")

    fig, axes = plt.subplots(3, 3, figsize=(10, 10), layout="constrained")
    for index, ax in enumerate(axes.flat):
        ax.hist(data_list[index], bins=15, color="skyblue", edgecolor="black")
        ax.set_title(titles[index])
        row = index // 3
        limit = max(0.2 if row < 2 else 2, max(s.abs().max() for s in data_list[row*3:row*3+3]) * 1.05)
        ax.set_xlim(-limit, limit)
        ax.text(0.97, 0.95, f"N = {len(data_list[index])}", transform=ax.transAxes,
                ha="right", va="top")
        if index % 3 == 0:
            ax.set_ylabel("Event count")
        if row == 2:
            ax.set_xlabel("100 × log change")
    fig.suptitle(f"{SAMPLE_PERIOD} | Common sample | Endpoint gaps ≤5 min", fontsize=11)

    output = OUTPUT_DIR / "figure1.png"
    fig.savefig(output, dpi=200)
    plt.close(fig)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
