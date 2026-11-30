# Tables

Each directory contains the table as a CSV file at full precision, a
Markdown version with rounded values, and a `README.md` describing its
construction.

| Table | Directory | Program |
|---|---|---|
| Table 1 | [`table1/`](table1/) | `Code/table1/run_table1.py` |
| Table 2 | [`table2/`](table2/) | `Code/table2/run_table2.py` |
| Table 3, Panel A | [`table3/`](table3/) | `Code/table3/03_estimate_table3_panel_a.py` |

All tables use the common sample defined in `Code/common/analysis_sample.py`:
1 January 2019 through 18 November 2026 (UTC), with 61 FOMC announcements,
52 Chair speeches, 225 interviews, and 61 FOMC Minutes releases.
