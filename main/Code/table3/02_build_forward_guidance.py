#!/usr/bin/env python3
"""Build standardized forward-guidance factors for Table 3."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = PACKAGE_ROOT / "Data" / "table3"
OUTPUT_DIR = INPUT_DIR
sys.path.insert(0, str(PACKAGE_ROOT / "Code" / "common"))
from analysis_sample import ASSETS, EVENTS
EVENT_KEYS = ["event_time_utc", "title"]
PCA_VARIABLES = ["ED2", "ED3", "ED4"]


def ols_beta(y: np.ndarray, factor: np.ndarray) -> float:
    design = np.column_stack([np.ones(len(y)), factor])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return float(beta[1])


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for event, _ in EVENTS:
        data = pd.read_csv(INPUT_DIR / f"reg_{event}.csv")
        if data.duplicated(EVENT_KEYS).any():
            raise ValueError(f"Duplicate event identities for {event}")
        if not np.isfinite(data[ASSETS].to_numpy(dtype=float)).all():
            raise ValueError(f"Nonfinite regression inputs for {event}")
        pca_data = data[PCA_VARIABLES]
        values = pca_data.to_numpy(dtype=float)

        centered = values - values.mean(axis=0)
        deviations = values.std(axis=0, ddof=1)
        if len(values) < 3 or not (deviations > 0).all():
            raise ValueError(f"Insufficient variation for PCA in {event}")
        scaled = centered / deviations
        _, _, vh = np.linalg.svd(scaled, full_matrices=False)
        first_pc = scaled @ vh[0]
        factor = first_pc / first_pc.std(ddof=1)

        ed2 = pca_data["ED2"].to_numpy(dtype=float)
        if ols_beta(ed2, factor) < 0:
            factor = -factor

        output = data[["date"] + EVENT_KEYS].copy()
        output["factor"] = factor
        output.to_csv(OUTPUT_DIR / f"factor_{event}.csv", index=False)
        print(f"wrote {event}: {len(output)} observations")


if __name__ == "__main__":
    main()
