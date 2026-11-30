#!/usr/bin/env python3
"""Generate Table 1 summary statistics from the committed matched files."""

from pathlib import Path
import sys

import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PACKAGE_ROOT / "Tables" / "table1"

sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import EVENTS, SAMPLE_NOTE, load_event_samples
ASSETS = ["ED2", "ED4", "SP500"]
METRICS = ["std", "min", "max", "mean"]


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    event_keys = [key for key, _ in EVENTS]
    event_labels = [label for _, label in EVENTS]

    samples = {event: load_event_samples(event) for event in event_keys}
    data = {
        event_key: {
            asset: samples[event_key][asset]["change"] * 10000
            for asset in ASSETS
        }
        for event_key in event_keys
    }

    rows = []

    counts = [len(data[event_key]["ED2"]) for event_key in event_keys]
    rows.append({"Metric": "Number", "Asset": "", **dict(zip(event_labels, counts))})

    for metric in METRICS:
        for asset in ASSETS:
            values = [
                getattr(data[event_key][asset], metric)()
                for event_key in event_keys
            ]
            rows.append(
                {"Metric": metric.capitalize(), "Asset": asset, **dict(zip(event_labels, values))}
            )

    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_DIR / "table1.csv", index=False)

    md_lines = [
        "# Table 1",
        "",
        "Interest rates are in basis points. SP500 is 10000 times the log change.",
        "",
        SAMPLE_NOTE,
        "",
        "| Metric | Asset | " + " | ".join(event_labels) + " |",
        "|---|:---|" + "---:|" * len(event_labels),
    ]
    for _, row in table.iterrows():
        values = []
        for label in event_labels:
            value = row[label]
            values.append(f"{value:.2f}" if row["Metric"] != "Number" else f"{int(value)}")
        md_lines.append(
            f"| {row['Metric']} | {row['Asset']} | " + " | ".join(values) + " |"
        )

    (OUTPUT_DIR / "table1.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT_DIR / 'table1.csv'}")
    print(f"wrote {OUTPUT_DIR / 'table1.md'}")


if __name__ == "__main__":
    main()
