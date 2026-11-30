#!/usr/bin/env python3
"""Generate Table 2 from shared matched event-window files."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
MONTHLY_PATH = PACKAGE_ROOT / "Data" / "table2" / "monthly_abs_change.csv"
OUTPUT_DIR = PACKAGE_ROOT / "Tables" / "table2"

sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import ASSETS, EVENTS, SAMPLE_NOTE, build_monthly_totals, load_event_samples


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    samples = {event: load_event_samples(event) for event, _ in EVENTS}
    monthly = build_monthly_totals(samples)
    monthly.to_csv(MONTHLY_PATH, index=False)
    rows = []

    for event_key, event_label in EVENTS:
        panel_a = {}
        panel_b = {}
        for asset in ASSETS:
            sum_abs = monthly.loc[monthly["asset"].eq(asset), event_key].sum()
            count = len(samples[event_key][asset])
            panel_a[asset] = sum_abs * 100
            panel_b[asset] = sum_abs / count * 10000 if count else float("nan")

        rows.append(
            {"Panel": "A", "Event": event_label, **panel_a}
        )
        rows.append(
            {"Panel": "B", "Event": event_label, **panel_b}
        )

    table = pd.DataFrame(rows)
    table.to_csv(OUTPUT_DIR / "table2.csv", index=False)

    md_lines = [
        "# Table 2",
        "",
        "Panel A is the sum of absolute changes in percentage points.",
        "Panel B is the mean absolute change per announcement in basis points.",
        "",
        SAMPLE_NOTE,
        "",
        "| Panel | Event | ED2 | ED3 | ED4 | SP500 |",
        "|:---:|---|---:|---:|---:|---:|",
    ]
    for _, row in table.iterrows():
        values = [f"{row[asset]:.2f}" for asset in ASSETS]
        md_lines.append(
            f"| {row['Panel']} | {row['Event']} | " + " | ".join(values) + " |"
        )

    (OUTPUT_DIR / "table2.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT_DIR / 'table2.csv'}")
    print(f"wrote {OUTPUT_DIR / 'table2.md'}")


if __name__ == "__main__":
    main()
