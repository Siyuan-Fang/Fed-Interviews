#!/usr/bin/env python3
"""Prepare Table 3 regression inputs from shared matched files."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PACKAGE_ROOT / "Data" / "table3"
sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import ASSETS, EVENTS, load_event_samples


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for event, _ in EVENTS:
        samples = load_event_samples(event)
        keys = ["Publish_Times", "title"]
        data = samples["ED2"][keys + ["change"]].rename(columns={"change": "ED2"})

        for asset in ASSETS[1:]:
            asset_data = samples[asset][keys + ["change"]].rename(columns={"change": asset})
            data = data.merge(asset_data, on=keys, how="inner", validate="one_to_one")
        if len(data) != len(samples["ED2"]):
            raise ValueError(f"Asset alignment lost events for {event}")

        data = data.sort_values(keys, kind="stable").reset_index(drop=True)
        data.insert(0, "date", data["Publish_Times"].dt.strftime("%Y-%m-%d"))
        data["Publish_Times"] = data["Publish_Times"].astype(str)
        data = data.rename(columns={"Publish_Times": "event_time_utc"})
        output = OUTPUT_DIR / f"reg_{event}.csv"
        data.to_csv(output, index=False)
        print(f"wrote {output.relative_to(PACKAGE_ROOT)} ({len(data)} rows)")


if __name__ == "__main__":
    main()
