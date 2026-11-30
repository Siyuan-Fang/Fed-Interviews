#!/usr/bin/env python3
"""Prepare current Figure 3/4/5/6 inputs without estimating any models."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from analysis_sample import ASSETS, MAX_ENDPOINT_GAP, SAMPLE_NOTE, load_event_samples


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PACKAGE_ROOT / "Data" / "figure3_6"
EVENT_KEYS = ["event_time_utc", "title"]
EXTRA_VARIABLES = ["MP1", "TFUT02", "TFUT10"]
SPECS = [
    (3, "fomc_announcement"),
    (4, "chair_speeches"),
    (5, "interviews"),
    (6, "minutes"),
]


def prepare(figure: int, event: str, mp1_gap_policy: str):
    data = pd.read_csv(PACKAGE_ROOT / "Data" / "table3" / f"reg_{event}.csv")
    if data.duplicated(EVENT_KEYS).any():
        raise ValueError(f"Duplicate event keys in {event}")
    # Ensure the regression inputs still represent the approved common sample.
    samples = load_event_samples(event)
    for asset in ASSETS:
        expected = samples[asset][["Publish_Times", "title", "change"]].copy()
        expected["event_time_utc"] = expected.pop("Publish_Times").astype(str)
        joined = data.merge(expected, on=EVENT_KEYS, how="outer", validate="one_to_one", indicator=True)
        if not joined["_merge"].eq("both").all():
            raise ValueError(f"Stale regression event identities for {event}")
        np.testing.assert_allclose(joined[asset], joined["change"], rtol=1e-12, atol=1e-15)

    windows = samples["ED2"][["Publish_Times", "title", "15bf", "75aft"]].copy()
    windows["event_time_utc"] = windows.pop("Publish_Times").astype(str)
    windows = data[EVENT_KEYS].merge(windows, on=EVENT_KEYS, validate="one_to_one")
    result = data[["date"] + EVENT_KEYS + ASSETS].copy()
    for asset in ASSETS:
        result[asset] *= 10000 if asset == "SP500" else -10000
    audit = data[["date"] + EVENT_KEYS].copy()
    audit.insert(0, "event_type", event)
    audit.insert(0, "figure", figure)
    for asset in EXTRA_VARIABLES:
        path = PACKAGE_ROOT / "Data" / "common" / "matched" / f"{event}_{asset}.csv"
        matched = pd.read_csv(path)
        matched["event_time_utc"] = pd.to_datetime(matched["Publish_Times"], utc=True).astype(str)
        matched = data[EVENT_KEYS].merge(matched, on=EVENT_KEYS, how="left", validate="one_to_one", indicator=True)
        if not matched["_merge"].eq("both").all():
            raise ValueError(f"Missing event identities in {path.name}")
        for column in ["15bf", "75aft", "Datetime", "Datetime2"]:
            matched[column] = pd.to_datetime(matched[column], utc=True)
        if not all(matched[column].equals(windows[column]) for column in ["15bf", "75aft"]):
            raise ValueError(f"Extra-variable windows differ from the base assets in {path.name}")
        start_gap = (matched["Datetime"] - matched["15bf"]).abs()
        end_gap = (matched["Datetime2"] - matched["75aft"]).abs()
        within_gap = start_gap.le(MAX_ENDPOINT_GAP) & end_gap.le(MAX_ENDPOINT_GAP)
        raw_change = pd.to_numeric(matched["change"], errors="raise")
        scaled = -10000 * raw_change
        eligible = np.isfinite(scaled) & start_gap.notna() & end_gap.notna()
        if asset == "MP1":
            transformed = scaled
            if mp1_gap_policy == "within-5min":
                eligible &= within_gap
        else:
            maturity = 2 if asset == "TFUT02" else 10
            eligible &= within_gap & (1 + scaled / 100).gt(0)
            transformed = pd.Series(np.nan, index=scaled.index)
            transformed.loc[eligible] = 100 * np.expm1(np.log1p(scaled.loc[eligible] / 100) / maturity)
        result[asset] = transformed.where(eligible)
        audit[f"{asset}_start_quote_utc"] = matched["Datetime"].astype(str)
        audit[f"{asset}_end_quote_utc"] = matched["Datetime2"].astype(str)
        audit[f"{asset}_start_gap_minutes"] = start_gap.dt.total_seconds() / 60
        audit[f"{asset}_end_gap_minutes"] = end_gap.dt.total_seconds() / 60
        audit[f"{asset}_within_5min"] = within_gap
        audit[f"{asset}_raw_change"] = raw_change
    required = ["MP1", "TFUT02", "TFUT10", "SP500"] if figure == 3 else ["TFUT02", "SP500"]
    audit["required_variables"] = ",".join(required)
    audit["missing_variables"] = result.apply(
        lambda row: ",".join(column for column in required if not np.isfinite(row[column])), axis=1,
    )
    audit["model_ready"] = audit["missing_variables"].eq("")
    audit["MP1_gap_exception_used"] = (figure == 3) & (mp1_gap_policy == "nearest") & ~audit["MP1_within_5min"] & result["MP1"].notna()
    columns = ["date"] + EVENT_KEYS + ["MP1"] + ASSETS + ["TFUT02", "TFUT10"]
    return result[columns], audit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mp1-gap-policy", choices=["nearest", "within-5min"], default="nearest")
    args = parser.parse_args()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    audits = []
    summary = []
    for figure, event in SPECS:
        data, audit = prepare(figure, event, args.mp1_gap_policy)
        model_data = data.loc[audit["model_ready"]]
        if model_data.empty:
            raise ValueError(f"Figure {figure} has no complete model inputs")
        model_data.to_csv(OUTPUT_DIR / f"reg_{event}.csv", index=False)
        audits.append(audit)
        summary.append(f"| {figure} | `reg_{event}.csv` | {len(data)} | {len(model_data)} |")
        print(f"Figure {figure}: {len(model_data)} complete model inputs from {len(data)} common events")
    pd.concat(audits, ignore_index=True).to_csv(OUTPUT_DIR / "input_readiness.csv", index=False)
    notes = [
        "# Figure 3–6 Data", "",
        "This file is generated by `Code/common/prepare_figure_inputs.py`.", "",
        "## Model inputs", "",
        f"Sample: {SAMPLE_NOTE}", "",
        "| Figure | Input | Common-sample events | Events used |",
        "|---|---|---:|---:|", *summary, "",
        "Figure 3 uses MP1, TFUT02, TFUT10, and SP500. Figures 4–6 use TFUT02 and SP500.",
        "An event is used if all variables required by its model are available.",
        "TFUT02 and TFUT10 additionally require both endpoint quotes within 5 minutes of the window endpoints.",
        f"MP1 quote policy: `{args.mp1_gap_policy}`"
        + (" (nearest available quote, without a gap restriction)." if args.mp1_gap_policy == "nearest"
           else " (quotes farther than 5 minutes from the endpoints are set to missing)."), "",
        "Each input file contains `date` (UTC calendar date), `event_time_utc`, `title`, and the model variables.",
        "The event is identified by `event_time_utc` and `title`. With `r = log(CLOSE2) - log(CLOSE)`:", "",
        "```text",
        "MP1           = -10000 * r",
        "TFUT02        = 100 * ((1 - 100*r)^(1/2)  - 1)",
        "TFUT10        = 100 * ((1 - 100*r)^(1/10) - 1)",
        "ED2, ED3, ED4 = -10000 * r",
        "SP500         = +10000 * r",
        "```", "",
        "See `Data/common/auxiliary/figure_sources.md` for the raw data and endpoint-price conventions.", "",
        "## Quote-gap audit", "",
        "`input_readiness.csv` lists every common-sample event for each figure, with the actual quote times,",
        "endpoint gaps, raw log changes, required and missing variables, whether the event is used",
        "(`model_ready`), and whether the MP1 quote-gap exception applies (`MP1_gap_exception_used`).", "",
        "## Estimation output", "",
        "The MATLAB drivers `Code/figure3/run_figure3.m` and `Code/figure4_6/run_figures_4_5_6.m` write",
        "`figure<N>_maxl.mat` (estimates, Hessian, shocks, variance decomposition, and optimizer output)",
        "and, for Figure 3, the extracted shocks `figure3_U.csv`, `figure3_U1s.csv`, and `figure3_U1bp.csv`.",
        "Numerical diagnostics are summarized in `estimation_diagnostics.csv` and `estimation_review.md`.", "",
        "## Usage", "",
        "From the package root, after `Code/table3/01_prepare_reg_inputs.py`:", "",
        "```bash",
        "python3 Code/common/prepare_figure_inputs.py --mp1-gap-policy nearest",
        "```", "",
    ]
    (OUTPUT_DIR / "README.md").write_text("\n".join(notes), encoding="utf-8")


if __name__ == "__main__":
    main()
