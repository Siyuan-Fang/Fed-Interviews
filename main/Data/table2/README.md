# Table 2 Data

`monthly_abs_change.csv` contains monthly sums of absolute log price
changes by event type and asset. It is written by
`Code/table2/run_table2.py` and read by `Code/figure2/run_figure2.py`.

## Contents

- 95 calendar months (UTC), January 2019 through November 2026, for each of
  ED2, ED3, ED4, and SP500 (380 rows). November 2026 includes events through
  18 November.
- One column per event type: `fomc_announcement`, `chair_speeches`,
  `interviews`, and `minutes`. Each value is the sum of
  `abs(change)` over the events in that month, in log-change units without
  scaling. Months without events are zero.
- `asset` identifies the futures series (for example `ED2`). `month` contains
  the UTC calendar month in `YYYY-MM` format.

The events are the common sample defined in `Code/common/analysis_sample.py`
(61 FOMC announcements, 52 Chair speeches, 225 interviews, and 61 Minutes
releases).
