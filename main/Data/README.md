# Data

| Directory | Contents | Produced by |
|---|---|---|
| [`common/`](common/) | Event calendars, macroeconomic release times, and event-window price data used by all outputs | Collected by the authors; `Code/table1/generate_matched.py` |
| [`table2/`](table2/) | Monthly sums of absolute price changes (input to Figure 2) | `Code/table2/run_table2.py` |
| [`table3/`](table3/) | Regression inputs and forward-guidance factors for Table 3 | `Code/table3/01_prepare_reg_inputs.py`, `02_build_forward_guidance.py` |
| [`figure3_6/`](figure3_6/) | Model inputs, quote-gap audit, and estimation results for Figures 3–6 | `Code/common/prepare_figure_inputs.py`, MATLAB drivers |

All files needed to reproduce the tables and figures are included, with the
exception of the raw futures data described below.

## Raw futures data (not included)

The raw one-minute futures data are licensed from commercial vendors and
cannot be redistributed. They are needed only to rebuild
`Data/common/matched/` with `Code/table1/generate_matched.py`. To rebuild,
place the files in `Data/common/raw/`:

```text
Data/common/raw/
├── ED2.csv
├── ED3.csv
├── ED4.csv
├── SP500.csv
├── MP1.csv
├── TFUT02.csv
└── TFUT10.csv
```

Each file must contain a timestamp with an explicit UTC offset and the bar
`open` and `close` prices. Alternatively, pass a different directory with
`--raw-dir`. Sources and contract rolls are documented in
[`common/auxiliary/figure_sources.md`](common/auxiliary/figure_sources.md).
The hashes, row counts, and time coverage of the MP1, TFUT02, and TFUT10
files are recorded in
[`common/auxiliary/figure_raw_manifest.csv`](common/auxiliary/figure_raw_manifest.csv)
and
[`common/auxiliary/figure_raw_extension_manifest.csv`](common/auxiliary/figure_raw_extension_manifest.csv).
