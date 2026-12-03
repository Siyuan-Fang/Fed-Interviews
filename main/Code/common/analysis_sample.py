"""Shared sample selection for Tables 1–3 Panel A and Figures 1–2."""

from pathlib import Path

import pandas as pd


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
MATCHED_DIR = PACKAGE_ROOT / "Data" / "common" / "matched"
ASSETS = ["ED2", "ED3", "ED4", "SP500"]
EVENTS = [
    ("fomc_announcement", "FOMC announcements"),
    ("chair_speeches", "Chair speeches"),
    ("interviews", "Interviews"),
    ("minutes", "Minutes"),
]
START_DATE = pd.Timestamp("2019-01-01", tz="UTC")
END_DATE_EXCLUSIVE = pd.Timestamp("2026-11-19", tz="UTC")
MAX_ENDPOINT_GAP = pd.Timedelta(minutes=5)
LAST_SAMPLE_DATE = END_DATE_EXCLUSIVE - pd.Timedelta(days=1)
SAMPLE_PERIOD = f"{START_DATE:%B %Y}–{LAST_SAMPLE_DATE:%d %B %Y}"
SAMPLE_NOTE = (
    f"{SAMPLE_PERIOD} (UTC). Only common events across ED2, ED3, ED4, and "
    "SP500 are retained; both endpoint quote gaps must be at most 5 minutes, "
    "and event windows may not span the CME daily trading halt."
)


def cme_session(times: pd.Series) -> pd.Series:
    """CME Globex trading day: the session that opens at 18:00 ET belongs to the next date."""
    return (times.dt.tz_convert("America/New_York") + pd.Timedelta(hours=7)).dt.date


def load_event_samples(event: str) -> dict[str, pd.DataFrame]:
    """Intersect eligible event identities across all four assets."""
    data = {}
    common_keys = None
    source_keys = None
    for asset in ASSETS:
        path = MATCHED_DIR / f"{event}_{asset}.csv"
        frame = pd.read_csv(path)
        for column in ["Publish_Times", "15bf", "75aft", "Datetime", "Datetime2"]:
            frame[column] = pd.to_datetime(frame[column], utc=True)
        frame["change"] = pd.to_numeric(frame["change"], errors="raise")
        keys = pd.MultiIndex.from_frame(frame[["Publish_Times", "title"]])
        if not keys.is_unique:
            raise ValueError(f"Duplicate event time/title in {path.name}")
        if source_keys is not None and set(keys) != source_keys:
            raise ValueError(f"Event identities differ across assets for {event}")
        source_keys = set(keys)
        eligible = (
            frame["Publish_Times"].ge(START_DATE)
            & frame["Publish_Times"].lt(END_DATE_EXCLUSIVE)
            & frame["change"].notna()
            & frame["change"].abs().lt(float("inf"))
            & (frame["Datetime"] - frame["15bf"]).abs().le(MAX_ENDPOINT_GAP)
            & (frame["Datetime2"] - frame["75aft"]).abs().le(MAX_ENDPOINT_GAP)
            & cme_session(frame["15bf"]).eq(cme_session(frame["75aft"]))
        )
        accepted = set(keys[eligible])
        common_keys = accepted if common_keys is None else common_keys & accepted
        data[asset] = (frame, keys)
    return {
        asset: frame.loc[keys.isin(common_keys)]
        .sort_values("Publish_Times", kind="stable")
        .reset_index(drop=True)
        for asset, (frame, keys) in data.items()
    }


def build_monthly_totals(samples: dict) -> pd.DataFrame:
    """Aggregate the same selected events used by the tables and histograms."""
    months = pd.period_range(START_DATE.date(), LAST_SAMPLE_DATE.date(), freq="M").astype(str)
    parts = []
    for asset in ASSETS:
        part = pd.DataFrame({"month": months, "asset": asset})
        for event, _ in EVENTS:
            frame = samples[event][asset]
            month = frame["Publish_Times"].dt.strftime("%Y-%m")
            totals = frame["change"].abs().groupby(month).sum().reindex(months, fill_value=0)
            part[event] = totals.to_numpy()
        parts.append(part)
    return pd.concat(parts, ignore_index=True)
