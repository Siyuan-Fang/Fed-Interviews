#!/usr/bin/env python3
"""Regenerate the Table 1 matched event-window files."""

from __future__ import annotations

import argparse
import hashlib
import os
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PACKAGE_ROOT / "Data" / "common"
EVENTS_DIR = DATA_DIR / "events"
RAW_DIR = DATA_DIR / "raw"
AUX_DIR = DATA_DIR / "auxiliary"
OUTPUT_DIR = Path(
    os.environ.get(
        "MATCHED_OUT_DIR",
        DATA_DIR / "matched",
    )
)

ASSETS = ["ED2", "ED3", "ED4", "SP500"]
EXTRA_ASSETS = ["MP1", "TFUT02", "TFUT10"]

EVENT_CONFIGS = [
    {
        "name": "fomc_announcement",
        "file": "fomc_announcement.csv",
        "time_col": "Time",
        "title_col": "Event",
        "before": 10,
        "after": 20,
        "start_price": "open",
    },
    {
        "name": "chair_speeches",
        "file": "chair_speeches.csv",
        "time_col": "Time",
        "title_col": "Event",
        "before": 15,
        "after": 75,
        "start_price": "close",
    },
    {
        "name": "interviews",
        "file": "interviews.csv",
        "time_col": "Publish_Times",
        "title_col": "title",
        "before": 15,
        "after": 75,
        "start_price": "close",
    },
    {
        "name": "minutes",
        "file": "minutes.csv",
        "time_col": "Time",
        "title_col": "Event",
        "before": 10,
        "after": 50,
        "start_price": "close",
    },
]

LEGACY_EVENT_CONFIGS = [
    {
        "name": "interviews_top100",
        "file": "backup/interviews_top100.csv",
        "time_col": "Publish_Times",
        "title_col": "title",
        "before": 15,
        "after": 75,
        "start_price": "close",
    },
    {
        "name": "interviews_top200",
        "file": "backup/interviews_top200.csv",
        "time_col": "Publish_Times",
        "title_col": "title",
        "before": 15,
        "after": 75,
        "start_price": "close",
    },
]


def load_events(config: dict) -> pd.DataFrame:
    path = EVENTS_DIR / config["file"]
    df = pd.read_csv(path)

    # Event CSVs contain US Eastern local times with explicit EST/EDT offsets.
    # Parse the offsets to UTC so matching uses the same instants year-round.
    times = pd.to_datetime(
        df[config["time_col"]], utc=True, format="%Y-%m-%d %H:%M:%S%z"
    )

    df["Publish_Times"] = times
    return df.dropna(subset=["Publish_Times"]).sort_values("Publish_Times").reset_index(drop=True)


def load_macro_releases() -> pd.Series:
    path = AUX_DIR / "macro_data_release_clean.csv"
    macro = pd.read_csv(path)
    times = pd.to_datetime(macro["Time"], format="%Y-%m-%d %H:%M:%S")
    times = times.dt.tz_localize("Asia/Shanghai").dt.tz_convert("UTC")

    extension = pd.read_csv(AUX_DIR / "macro_release_times_extension.csv")
    extension_times = pd.to_datetime(
        extension["release_time_et"], utc=True, format="%Y-%m-%d %H:%M:%S%z"
    )
    if extension_times.isna().any():
        raise ValueError("Missing timestamps in the macro release calendar extension")
    return (
        pd.concat([times, extension_times], ignore_index=True)
        .dropna().drop_duplicates().sort_values().reset_index(drop=True)
    )


def load_futures(asset: str, raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    path = raw_dir / f"{asset}.csv"
    futures = pd.read_csv(path)
    futures["Datetime"] = pd.to_datetime(
        futures["ts_event"], utc=True, format="%Y-%m-%d %H:%M:%S%z"
    )
    return futures[["Datetime", "open", "close"]].sort_values("Datetime")


def build_after_times(
    event_times: pd.Series, macro_releases: pd.Series, after_minutes: int
) -> pd.Series:
    values = []
    for time in event_times:
        end_time = time + timedelta(minutes=after_minutes)
        overlapping = macro_releases[(macro_releases >= time) & (macro_releases <= end_time)]
        values.append(overlapping.min() if not overlapping.empty else end_time)
    return pd.to_datetime(pd.Series(values, index=event_times.index), utc=True)


def generate(
    config: dict, asset: str, macro_releases: pd.Series,
    futures: pd.DataFrame | None = None,
) -> pd.DataFrame:
    events = load_events(config)
    futures = load_futures(asset) if futures is None else futures
    # The original Treasury matching pipeline uses the starting bar's open.
    start_price = "open" if asset in {"TFUT02", "TFUT10"} else config["start_price"]

    events["15bf"] = events["Publish_Times"] - timedelta(minutes=config["before"])
    events["75aft"] = build_after_times(events["Publish_Times"], macro_releases, config["after"])

    before = pd.merge_asof(
        events,
        futures,
        left_on="15bf",
        right_on="Datetime",
        direction="nearest",
    )
    after = pd.merge_asof(
        events,
        futures.rename(columns={"Datetime": "Datetime2", "open": "open2", "close": "close2"}),
        left_on="75aft",
        right_on="Datetime2",
        direction="nearest",
    )

    # A nearest match outside the data coverage is not an observed event window.
    first_time = futures["Datetime"].min()
    last_time = futures["Datetime"].max()
    before.loc[
        ~events["15bf"].between(first_time, last_time),
        ["Datetime", "open", "close"],
    ] = [pd.NaT, np.nan, np.nan]
    after.loc[
        ~events["75aft"].between(first_time, last_time),
        ["Datetime2", "open2", "close2"],
    ] = [pd.NaT, np.nan, np.nan]

    out = pd.DataFrame(
        {
            "15bf": events["15bf"],
            "Datetime": before["Datetime"],
            "CLOSE": before[start_price],
            "75aft": events["75aft"],
            "Datetime2": after["Datetime2"],
            "CLOSE2": after["close2"],
            "Publish_Times": events["Publish_Times"],
            "title": events[config["title_col"]],
        }
    )
    out["change"] = np.log(out["CLOSE2"]) - np.log(out["CLOSE"])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    event_configs = EVENT_CONFIGS + LEGACY_EVENT_CONFIGS
    parser.add_argument("--events", nargs="+", choices=[c["name"] for c in event_configs])
    parser.add_argument("--assets", nargs="+", choices=ASSETS + EXTRA_ASSETS, default=ASSETS)
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--manifest", type=Path, help="Optional input-file identity CSV")
    args = parser.parse_args()
    configs = EVENT_CONFIGS if args.events is None else [
        config for config in event_configs if config["name"] in args.events
    ]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    macro_releases = load_macro_releases()
    manifest = []

    for asset in args.assets:
        futures = load_futures(asset, args.raw_dir)
        if args.manifest:
            source = args.raw_dir / f"{asset}.csv"
            with source.open("rb") as handle:
                checksum = hashlib.file_digest(handle, "sha256").hexdigest()
            manifest.append({
                "file": source.name, "rows": len(futures), "bytes": source.stat().st_size,
                "first_time_utc": futures["Datetime"].min(),
                "last_time_utc": futures["Datetime"].max(), "sha256": checksum,
            })
        for config in configs:
            matched = generate(config, asset, macro_releases, futures=futures)
            separator = "_" if config in EVENT_CONFIGS else ""
            output = args.output_dir / f"{config['name']}{separator}{asset}.csv"
            matched.to_csv(output, index=False, encoding="utf-8-sig")
            print(f"wrote {output} ({len(matched)} rows)")
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(manifest).to_csv(args.manifest, index=False)


if __name__ == "__main__":
    main()
