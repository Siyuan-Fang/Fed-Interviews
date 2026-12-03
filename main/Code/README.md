# Code

Code is organized by output identifier. All programs resolve paths relative
to the package root and can be run from the package root as described in
the [top-level README](../README.md#instructions-to-replicators).

## Programs

| Directory | Program | Description |
|---|---|---|
| [`common/`](common/) | `analysis_sample.py` | Selects the common event sample used by all outputs; builds monthly totals |
| | `prepare_figure_inputs.py` | Constructs the model variables for Figures 3–6 and the quote-gap audit |
| | `matlab/kr.m`, `matlab/nlogl_iidstudent_Wzn.m` | Student-t log-likelihood used by Figures 3–6 |
| [`table1/`](table1/) | `generate_matched.py` | Matches raw futures quotes to event windows |
| | `run_table1.py` | Table 1 |
| [`table2/`](table2/) | `run_table2.py` | Table 2 and the monthly input to Figure 2 |
| [`table3/`](table3/) | `01_prepare_reg_inputs.py` | Regression inputs |
| | `02_build_forward_guidance.py` | Forward-guidance factors |
| | `03_estimate_table3_panel_a.py` | Table 3, Panel A |
| [`figure1/`](figure1/) | `run_figure1.py` | Figure 1 |
| [`figure2/`](figure2/) | `run_figure2.py` | Figure 2 |
| [`figure3/`](figure3/) | `run_figure3.m` | Estimation and plotting for Figure 3 |
| [`figure4_6/`](figure4_6/) | `run_figures_4_5_6.m` | Estimation and plotting for Figures 4–6 |

## Common sample

`common/analysis_sample.py` defines the sample used throughout the paper:

- events between 1 January 2019 and 18 November 2026 (UTC);
- a finite log price change for each of ED2, ED3, ED4, and SP500;
- both matched quotes within 5 minutes (inclusive) of the intended window
  endpoints, for every asset;
- an event window that does not span the CME daily trading halt
  (17:00–18:00 ET), so that both endpoints fall in the same trading session
  and on the same futures contract;
- the intersection of eligible events across the four assets.

Events are identified by their full UTC timestamp and title. The `date`
field is used for display only.

## Figure 3–6 input preparation

`common/prepare_figure_inputs.py` reads the Table 3 regression inputs
(`Data/table3/reg_*.csv`) and the MP1 and Treasury event-window data in
`Data/common/matched/`, and writes the model inputs and the audit file
`input_readiness.csv` to `Data/figure3_6/`. It must therefore be run after
`table3/01_prepare_reg_inputs.py`. The option `--mp1-gap-policy` controls
whether MP1 quotes farther than 5 minutes from the window endpoints are
retained (`nearest`, used in the paper) or set to missing (`within-5min`).
Variable definitions are given in
[`Data/figure3_6/README.md`](../Data/figure3_6/README.md).

## MATLAB code

Figures 3–6 require MATLAB R2021b with the Optimization Toolbox. Both
drivers add `Code/common/matlab/` to the MATLAB path and resolve all paths
relative to the package root:

```matlab
addpath('Code/figure3');   run_figure3
addpath('Code/figure4_6'); run_figures_4_5_6(4)
run_figures_4_5_6(5)
run_figures_4_5_6(6)
```

The models estimate `Y = U C` with independent Student-t shocks `U` and
unknown degrees of freedom by maximum likelihood. Figure 3 uses four
variables (MP1, TFUT02, TFUT10, SP500) and `fminunc`; Figures 4–6 use two
variables (TFUT02, SP500) and `fmincon`. The optimizer function and step
tolerances are `1e-12`, with a limit of 2000 iterations. Each driver stores
the optimizer output and Hessian in the saved `maxl` structure.

The two drivers use different plotting routines that share the name
`plot_resp.m`. Each is stored in its driver's `private/` subdirectory so that
both drivers can be on the MATLAB path at the same time.
