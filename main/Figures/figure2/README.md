# Figure 2

Six-month trailing sums of absolute price changes in ED2, ED3, ED4, and
SP500 around FOMC announcements, Fed Chair speeches, interviews with Federal
Reserve officials, and FOMC Minutes releases.

## File

- [`figure2.png`](figure2.png)

## Construction

```bash
python3 Code/table2/run_table2.py     # writes the input file
python3 Code/figure2/run_figure2.py
```

Input: `Data/table2/monthly_abs_change.csv`, which contains monthly sums
of absolute log price changes for the common sample (see
[`Data/table2/README.md`](../../Data/table2/README.md)).

Values are in log-change units. The first value is plotted for June 2019,
the first month with six months of data. The last month, November 2026,
includes events through 18 November.
