# Figure 3

Responses of MP1, TFUT02, TFUT10, and SP500 to the four shocks identified
from FOMC announcements (61 events), with bands of ±2 asymptotic standard
errors.

## Files

- [`figure3_full.png`](figure3_full.png)
- [`figure3_full.pdf`](figure3_full.pdf)

The file contains all four shock panels; the paper displays them as
separate panels.

## Construction

From the package root:

```bash
python3 Code/table3/01_prepare_reg_inputs.py
python3 Code/common/prepare_figure_inputs.py --mp1-gap-policy nearest
```

Then, in MATLAB:

```matlab
addpath('Code/figure3')
run_figure3
```

`run_figure3(seed)` accepts an optional seed for the random starting value of
the optimizer; the default is `0`.

## Inputs and code

- Data: [`Data/figure3_6/reg_fomc_announcement.csv`](../../Data/figure3_6/reg_fomc_announcement.csv)
- Code: [`Code/figure3/run_figure3.m`](../../Code/figure3/run_figure3.m),
  [`Code/figure3/private/plot_resp.m`](../../Code/figure3/private/plot_resp.m),
  [`Code/figure3/private/normalize1.m`](../../Code/figure3/private/normalize1.m),
  and [`Code/common/matlab/`](../../Code/common/matlab/)

## Additional output

- `Data/figure3_6/figure3_maxl.mat`: estimates of `C`, `W`, and the degrees
  of freedom, the Hessian, the shocks, and the variance decomposition
- `Data/figure3_6/figure3_U.csv`, `figure3_U1s.csv`, `figure3_U1bp.csv`:
  estimated shocks in original units, in standard-deviation units, and in
  basis points

## Sample

MP1 is matched to the nearest available quote without a gap restriction. For
25 of the 61 announcements, an MP1 endpoint quote is more than 5 minutes from
the window endpoint (maximum: 56 minutes). Event-level gaps are reported in
`Data/figure3_6/input_readiness.csv`.
