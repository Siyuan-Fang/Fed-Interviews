# Table 1

Summary statistics of high-frequency asset-price changes around FOMC
announcements, Fed Chair speeches, interviews with Federal Reserve officials,
and FOMC Minutes releases.

## Files

- [`table1.csv`](table1.csv): full precision
- [`table1.md`](table1.md): rounded to two decimals

## Construction

```text
Data/common/matched/*.csv ──► Code/table1/run_table1.py ──► Tables/table1/table1.{csv,md}
```

```bash
python3 Code/table1/run_table1.py
```

The table reports the number of events and the standard deviation, minimum,
maximum, and mean of the price change for ED2, ED4, and SP500. Interest-rate
changes are in basis points; SP500 changes are 10000 times the log change.

The interview sample includes interviews broadcast by all five outlets in
the calendar (Bloomberg, CNBC, Fox Business, Yahoo Finance, and CNN). The
number of events is the same for all assets because the sample is restricted
to events that satisfy the selection criteria for ED2, ED3, ED4, and SP500.
