# Table 2

Importance of each type of Federal Reserve communication for asset prices.

- Panel A: sum of absolute price changes over the sample, in percentage
  points.
- Panel B: mean absolute price change per event, in basis points.

## Files

- [`table2.csv`](table2.csv): full precision
- [`table2.md`](table2.md): rounded to two decimals

## Construction

```text
Data/common/matched/*.csv ──► Code/table2/run_table2.py ──► Tables/table2/table2.{csv,md}
                                                    └──► Data/table2/monthly_abs_change.csv
```

```bash
python3 Code/table2/run_table2.py
```

The number of events used in Panel B (61 FOMC announcements, 52 Chair
speeches, 224 interviews, and 61 Minutes releases) is the same as in
Table 1. The program also writes the monthly totals used in Figure 2 from
the same events.
