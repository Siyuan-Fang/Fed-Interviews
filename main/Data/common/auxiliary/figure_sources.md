# Raw Futures Data and Construction of the MP1 and Treasury Variables

This note documents the raw futures data used to build `Data/common/matched/`
and the construction of the MP1, TFUT02, and TFUT10 variables used in
Figures 3–6.

## Raw series

All raw files are one-minute OHLCV bars. Each file is a continuous series
stitched from individual contracts.

| File | Instrument | Contract root |
|---|---|---|
| `ED2.csv`, `ED3.csv`, `ED4.csv` | CME Eurodollar futures through 2022; CME 3-Month SOFR futures thereafter | `GE`, then `SR3` |
| `SP500.csv` | CME E-mini S&P 500 futures | `ES` |
| `MP1.csv` | CBOT 30-Day Federal Funds futures, current-month contract | `ZQ` |
| `TFUT02.csv` | CBOT 2-Year Treasury Note futures | `ZT` |
| `TFUT10.csv` | CBOT 10-Year Treasury Note futures | `ZN` |

The MP1, TFUT02, and TFUT10 series are from Databento (dataset `GLBX.MDP3`,
schema `ohlcv-1m`). The matching program requires the columns `ts_event`
(timestamp with an explicit UTC offset), `open`, and `close`; the files also
contain the instrument identifier, symbol, high, low, and volume.

The data were obtained in two steps:

- **Baseline** (through 30 August 2024). File identities are recorded in
  [`figure_raw_manifest.csv`](figure_raw_manifest.csv).
- **Extension** (through 30 November 2026, 04:51 UTC exclusive). File
  identities are recorded in
  [`figure_raw_extension_manifest.csv`](figure_raw_extension_manifest.csv).
  The extension was requested starting on 29 August 2024 so that the
  overlapping records could be verified against the baseline; the baseline
  records were kept unchanged and only later records were appended. All
  appended records were checked for chronological order and unique
  timestamps.

Contract rolls in the extension follow the conventions of the baseline:

- `MP1` uses each calendar month's `ZQ` contract. The roll occurs on the
  first day of the month at 11:00 UTC (April–October) or 12:00 UTC
  (November–March).
- `TFUT02` and `TFUT10` use the March, June, September, and December
  contracts. The next contract becomes active at 12:00 UTC on the first day
  of the expiring contract's delivery month; the expiring contract is used
  for bars before 11:00 UTC on that day, leaving a one-hour gap.

Bars exist only for minutes with at least one trade, so the last available
bar can differ across contracts. Databento reported dataset-level quality
degradation on 14 dates in the extension period: 2024-09-18, 2025-09-17,
2025-09-24, 2025-11-28, 2026-01-31, 2026-03-15, 2026-03-16, 2026-03-21,
2026-04-10, 2026-05-24, 2026-11-01, 2026-11-08, 2026-11-15, and 2026-11-22.
Two of these dates (2024-09-18 and 2025-09-17) are FOMC announcement dates.

## Event windows and endpoint prices

Event times are converted from US Eastern time to UTC. Windows are
−10/+20 minutes for FOMC announcements, −15/+75 minutes for Chair speeches
and interviews, and −10/+50 minutes for FOMC Minutes. As for the base
assets, a window ends at the first macroeconomic release that falls inside
it.

TFUT02 and TFUT10 use the `open` of the starting bar and the `close` of the
ending bar. MP1 uses the `open` of the starting bar for FOMC announcements
and the `close` for other events; the ending price is the bar `close`. Each
endpoint is matched to the nearest available bar, and endpoints outside the
coverage of the raw data are left missing.

## Variable construction

Let `r = log(CLOSE2) - log(CLOSE)` denote the matched log price change. The
model variables are

```text
MP1    = -10000 * r
TFUT02 = 100 * ((1 - 100*r)^(1/2)  - 1)
TFUT10 = 100 * ((1 - 100*r)^(1/10) - 1)
ED2, ED3, ED4 = -10000 * r
SP500         = +10000 * r
```

All variables are computed at full precision.

## Quote-gap restrictions

The common sample requires both endpoint quotes of ED2, ED3, ED4, and SP500
to lie within 5 minutes of the window endpoints, and excludes event windows
that span the CME daily trading halt. Figures 3–6 additionally
require:

- **TFUT02 and TFUT10**: both endpoint quotes within 5 minutes. This
  excludes one interview (29 May 2026; starting-quote gap of 16 minutes),
  so Figure 5 uses 223 of the 224 interviews.
- **MP1** (Figure 3 only): the nearest available quote is used without a
  gap restriction. Of the 61 FOMC announcements, 25 have an MP1 endpoint gap
  larger than 5 minutes, with a maximum of 56 minutes.

The MP1 rule applies only to Figure 3 and does not affect the sample of any
other table or figure. Quote times, gaps, and eligibility for every event are
reported in `Data/figure3_6/input_readiness.csv`.
