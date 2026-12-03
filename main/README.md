# Replication Package for "[Paper Title]"

[Author 1], [Author 2], and [Author 3]

[Journal, Year. DOI: to be added.]

## Overview

This package reproduces Tables 1–3 (Panel A) and Figures 1–6 of the paper.
The empirical analysis measures high-frequency asset-price responses around
four types of Federal Reserve communication: FOMC announcements, Fed Chair
speeches, interviews with Federal Reserve officials, and FOMC Minutes.

The package is organized by output. Each table or figure has a stable
identifier (for example `table1` or `figure3`), and its code, data, and
output are stored under `Code/<id>/`, `Data/<id>/`, and `Tables/<id>/` or
`Figures/<id>/`. Inputs used by more than one output are stored under
`Data/common/` and `Code/common/`.

Tables 1–3 and Figures 1–2 are produced in Python. Figures 3–6 are estimated
in MATLAB from inputs prepared in Python. Every table and figure can be
reproduced from the intraday event-window data included in
`Data/common/matched/`. The raw minute-level futures data are needed only
to rebuild those event-window files (step 0 below).

## Data Availability and Provenance Statements

### Statement about rights

[To be completed by the authors: confirm that the authors have legitimate
access to all data used in this manuscript and state whether each data
source may be redistributed in this package.]

### Summary of availability

- Some data **cannot be made** publicly available. The raw minute-level
  futures data are licensed commercial data and are not included.
- All derived data needed to reproduce the tables and figures **are**
  included.

### Data sources

| Data | Source | Provided | Location |
|---|---|---|---|
| Intraday futures, ED2, ED3, ED4 (CME Eurodollar `GE` through 2022, CME 3-Month SOFR `SR3` thereafter) and SP500 (CME E-mini S&P 500 `ES`) | [Vendor to be specified], one-minute OHLCV bars | No | `Data/common/raw/` (not included) |
| Intraday futures, MP1 (CME `ZQ`), TFUT02 (CBOT `ZT`), TFUT10 (CBOT `ZN`) | Databento, dataset `GLBX.MDP3`, schema `ohlcv-1m` | No | `Data/common/raw/` (not included) |
| FOMC announcement, Chair speech, and Minutes calendars | [Source to be specified] | Yes | `Data/common/events/` |
| Interviews with Federal Reserve officials | Bloomberg ECO calendar export, extended by the authors | Yes | `Data/common/events/` |
| Macroeconomic release times | BLS, BEA, and MNI/ISM-Chicago release schedules | Yes | `Data/common/auxiliary/` |
| Event-window prices and log changes | Constructed from the sources above | Yes | `Data/common/matched/` |

See [`Data/common/README.md`](Data/common/README.md) and
[`Data/common/auxiliary/figure_sources.md`](Data/common/auxiliary/figure_sources.md)
for detailed descriptions of each source, the time conventions, and the
construction of the event windows. File hashes, row counts, and time
coverage of the raw MP1 and Treasury futures files are recorded in
[`Data/common/auxiliary/figure_raw_manifest.csv`](Data/common/auxiliary/figure_raw_manifest.csv)
and
[`Data/common/auxiliary/figure_raw_extension_manifest.csv`](Data/common/auxiliary/figure_raw_extension_manifest.csv).

### Sample

The sample runs from 1 January 2019 through 18 November 2026 (UTC). An event
is retained only if ED2, ED3, ED4, and SP500 all have a finite price change
both matched quotes are within 5 minutes of the window endpoints, and the
event window does not span the CME daily trading halt (17:00–18:00 ET). The
resulting sample contains 61 FOMC announcements, 52 Chair speeches, 224
interviews, and 61 Minutes releases. The same sample is used in every table
and figure; [Notes on the sample](#notes-on-the-sample) lists the
model-specific restrictions applied in Figures 3–6.

## Computational Requirements

### Software

- Python 3.12 with the packages pinned in [`requirements.txt`](requirements.txt):
  pandas 2.2.2, numpy 1.26.4, statsmodels 0.14.2, and matplotlib 3.8.4.
- MATLAB R2021b with the Optimization Toolbox (`fminunc`, `fmincon`), for
  Figures 3–6.

```bash
pip install -r requirements.txt
```

### Randomness

Figure 3 draws a random starting value for the optimizer. The seed is set in
`Code/figure3/run_figure3.m` with `rng(seed, "twister")`, and the default
seed is `0`. All other programs are deterministic.

### Hardware and runtime

[To be completed: machine used for the reference run and approximate
runtime of each step.] Rebuilding the event-window data from the raw futures
files (step 0) reads approximately 1 GB of minute-level data.

## Description of Programs

| Directory | Language | Description |
|---|---|---|
| [`Code/common/`](Code/common/) | Python, MATLAB | Common sample selection, Figure 3–6 input preparation, and shared MATLAB likelihood routines |
| [`Code/table1/`](Code/table1/) | Python | Event-window matching from raw futures data; Table 1 |
| [`Code/table2/`](Code/table2/) | Python | Table 2 and the monthly totals used by Figure 2 |
| [`Code/table3/`](Code/table3/) | Python | Regression inputs, forward-guidance factors, and Table 3 Panel A |
| [`Code/figure1/`](Code/figure1/) | Python | Figure 1 |
| [`Code/figure2/`](Code/figure2/) | Python | Figure 2 |
| [`Code/figure3/`](Code/figure3/) | MATLAB | Estimation and plotting for Figure 3 |
| [`Code/figure4_6/`](Code/figure4_6/) | MATLAB | Estimation and plotting for Figures 4, 5, and 6 |

All programs resolve paths relative to the package root and contain no
machine-specific paths. Details are in [`Code/README.md`](Code/README.md).

## Instructions to Replicators

Run all commands from the package root (the directory containing this file).

**Step 0 (optional): rebuild the event-window data.** This step requires the
raw futures files in `Data/common/raw/` (see [`Data/README.md`](Data/README.md)).
It overwrites `Data/common/matched/`.

```bash
python3 Code/table1/generate_matched.py --assets ED2 ED3 ED4 SP500 MP1 TFUT02 TFUT10
```

**Step 1: tables and Figures 1–2.** Table 2 must be run before Figure 2, and
the first Table 3 script must be run before step 2.

```bash
python3 Code/table1/run_table1.py
python3 Code/table2/run_table2.py
python3 Code/table3/01_prepare_reg_inputs.py
python3 Code/table3/02_build_forward_guidance.py
python3 Code/table3/03_estimate_table3_panel_a.py
python3 Code/figure1/run_figure1.py
python3 Code/figure2/run_figure2.py
```

**Step 2: prepare inputs for Figures 3–6.**

```bash
python3 Code/common/prepare_figure_inputs.py --mp1-gap-policy nearest
```

**Step 3: estimate and plot Figures 3–6** in MATLAB, from the package root:

```matlab
addpath('Code/figure3');   run_figure3
addpath('Code/figure4_6'); run_figures_4_5_6(4)
run_figures_4_5_6(5)
run_figures_4_5_6(6)
```

## List of Tables and Figures

| Output | Program(s) | Input data | Output file(s) |
|---|---|---|---|
| Table 1 | `Code/table1/run_table1.py` | `Data/common/matched/` | `Tables/table1/` |
| Table 2 | `Code/table2/run_table2.py` | `Data/common/matched/` | `Tables/table2/`, `Data/table2/monthly_abs_change.csv` |
| Table 3, Panel A | `Code/table3/01_prepare_reg_inputs.py`, `02_build_forward_guidance.py`, `03_estimate_table3_panel_a.py` | `Data/common/matched/` | `Tables/table3/`, `Data/table3/` |
| Figure 1 | `Code/figure1/run_figure1.py` | `Data/common/matched/` | `Figures/figure1/figure1.png` |
| Figure 2 | `Code/figure2/run_figure2.py` | `Data/table2/monthly_abs_change.csv` | `Figures/figure2/figure2.png` |
| Figure 3 | `Code/common/prepare_figure_inputs.py`, `Code/figure3/run_figure3.m` | `Data/figure3_6/reg_fomc_announcement.csv` | `Figures/figure3/figure3_full.{png,pdf}` |
| Figure 4 | `Code/common/prepare_figure_inputs.py`, `Code/figure4_6/run_figures_4_5_6.m` (argument 4) | `Data/figure3_6/reg_chair_speeches.csv` | `Figures/figure4/figure4_full.png` |
| Figure 5 | `Code/common/prepare_figure_inputs.py`, `Code/figure4_6/run_figures_4_5_6.m` (argument 5) | `Data/figure3_6/reg_interviews.csv` | `Figures/figure5/figure5_full.png` |
| Figure 6 | `Code/common/prepare_figure_inputs.py`, `Code/figure4_6/run_figures_4_5_6.m` (argument 6) | `Data/figure3_6/reg_minutes.csv` | `Figures/figure6/figure6_full.png` |

All tables and figures use the common sample selected by
`Code/common/analysis_sample.py`. Each output directory contains a
`README.md` describing the output and how it is generated.

## Notes on the sample

- **Figure 3** uses MP1 in addition to the four base assets. MP1 is matched
  to the nearest available quote without the 5-minute restriction, which
  affects 25 of the 61 FOMC announcements (maximum endpoint gap: 56 minutes).
  This choice does not affect any other table or figure.
- **Figure 5** uses 223 of the 224 interviews. One interview (29 May 2026)
  is excluded because its TFUT02 starting quote is 16 minutes from the
  window endpoint.
- The actual quote times, endpoint gaps, and model eligibility of every event
  are reported in `Data/figure3_6/input_readiness.csv`.

## Directory Structure

```text
.
├── README.md
├── requirements.txt
├── Code/
│   ├── common/          shared Python and MATLAB code
│   ├── table1/  table2/  table3/
│   ├── figure1/ figure2/
│   ├── figure3/         MATLAB
│   └── figure4_6/       MATLAB
├── Data/
│   ├── common/          event calendars, event-window data, auxiliary data
│   ├── table2/  table3/
│   └── figure3_6/       inputs and estimates for Figures 3–6
├── Tables/
│   └── table1/  table2/  table3/
└── Figures/
    └── figure1/ … figure6/
```

## Citation

[To be added.]

## License

[To be added: license for the code and for the included data.]
