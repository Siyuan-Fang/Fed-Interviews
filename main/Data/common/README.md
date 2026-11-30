# Shared Data

This directory contains the inputs shared by all tables and figures.

```text
Data/common/
├── events/       event calendars
├── auxiliary/    macroeconomic release times; raw-data documentation and manifests
├── matched/      event-window prices and log changes
└── raw/          raw one-minute futures data (not included)
```

## Event calendars

| Event group | Calendar | Rows |
|---|---|---:|
| FOMC announcements | `events/fomc_announcement.csv` | 63 |
| Fed Chair speeches | `events/chair_speeches.csv` | 81 |
| Interviews with Federal Reserve officials | `events/interviews.csv` | 264 |
| FOMC Minutes | `events/minutes.csv` | 72 |

Rows are the full calendars before sample selection. The Chair speech
calendar covers speeches by Chairs Powell and Warsh. The interview calendar
is based on the Bloomberg ECO calendar (export of 20 November 2026) and
covers interviews broadcast by Bloomberg, CNBC, Fox Business, Yahoo Finance,
and CNN.

Event times are recorded in US Eastern time (`America/New_York`) with an
explicit offset of `-05:00` (EST) or `-04:00` (EDT), for example
`2019-01-30 14:00:00-05:00`. The matching program converts them to UTC.

## Macroeconomic release times

If a macroeconomic data release falls inside an event window, the window is
truncated at the first such release. Release times are taken from two files:

- `auxiliary/macro_data_release_clean.csv`: release times and surprises
  from January 2019 through October 2024, recorded in Asia/Shanghai local
  time.
- `auxiliary/macro_release_times_extension.csv`: release times from November
  2024 through 30 November 2026, recorded in US Eastern time with explicit
  offsets. The file contains 122 releases at 110 distinct times.

Both files cover the same release families: CPI and the Employment Situation
(BLS), monthly and quarterly PCE prices (BEA), and the Chicago Business
Barometer (MNI/ISM-Chicago). Each row of the extension lists the publisher's
release or schedule document. Release dates in late 2025 follow the
rescheduled dates announced during the federal funding lapse. The extension
is used only for event-window timing.

## Matched files

`Code/table1/generate_matched.py` writes one file per event group and asset,
named `<event>_<asset>.csv`, using the event calendar stem. For example,
`chair_speeches_TFUT02.csv` matches `events/chair_speeches.csv` to TFUT02. The
assets are ED2, ED3, ED4, SP500, MP1, TFUT02, and TFUT10, giving 28 files.
Each file contains every event in the corresponding calendar; sample
selection is applied downstream.

| Column | Description |
|---|---|
| `15bf` | Window start (UTC) |
| `Datetime` | Timestamp of the bar used for the starting price (UTC) |
| `CLOSE` | Starting price |
| `75aft` | Window end (UTC), after truncation at macroeconomic releases |
| `Datetime2` | Timestamp of the bar used for the ending price (UTC) |
| `CLOSE2` | Ending price |
| `Publish_Times` | Event time (UTC) |
| `title` | Event title |
| `change` | `log(CLOSE2) - log(CLOSE)` |

The column names `15bf` and `75aft` are used for all event groups; the
window offsets for each group are listed in
[`Code/table1/README.md`](../../Code/table1/README.md#event-windows). Prices
are missing when an endpoint lies outside the time coverage of the raw data.
Within the coverage, the nearest bar is used; the gap between `Datetime` and
`15bf` (and between `Datetime2` and `75aft`) is restricted downstream.

## Lineage

```text
events/*.csv + raw/*.csv + auxiliary/macro_*.csv
        │
        ▼
Code/table1/generate_matched.py
        │
        ▼
matched/*.csv ──► Code/common/analysis_sample.py ──► Tables 1–3, Figures 1–2
        │                                  │
        └──────────────────────────────────┴──► Code/common/prepare_figure_inputs.py ──► Figures 3–6
```

## Raw futures data

The raw one-minute futures files in `raw/` (approximately 1 GB in total) are
licensed and are not included in this package. They are required only to
rebuild `matched/`; all tables and figures can be reproduced from the
included matched files. Sources, contract rolls, endpoint-price rules, and
the construction of the MP1 and Treasury variables are documented in
[`auxiliary/figure_sources.md`](auxiliary/figure_sources.md). The file
identities of the raw MP1, TFUT02, and TFUT10 files are recorded in
[`auxiliary/figure_raw_manifest.csv`](auxiliary/figure_raw_manifest.csv)
(data through 30 August 2024) and
[`auxiliary/figure_raw_extension_manifest.csv`](auxiliary/figure_raw_extension_manifest.csv)
(data through 30 November 2026).
