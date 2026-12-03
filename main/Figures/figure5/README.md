# Figure 5

Responses of TFUT02 and SP500 to the two shocks identified from interviews
with Federal Reserve officials (223 events), with bands of ±2 asymptotic
standard errors. The two shocks are interpreted as pure forward guidance and
information forward guidance.

## File

- [`figure5_full.png`](figure5_full.png)

The file contains both shock panels; the paper displays them as separate
panels.

## Construction

After preparing the inputs (see [`Figures/figure3/README.md`](../figure3/README.md#construction)),
run in MATLAB from the package root:

```matlab
addpath('Code/figure4_6')
run_figures_4_5_6(5)
```

## Inputs and code

- Data: [`Data/figure3_6/reg_interviews.csv`](../../Data/figure3_6/reg_interviews.csv)
- Code: [`Code/figure4_6/run_figures_4_5_6.m`](../../Code/figure4_6/run_figures_4_5_6.m),
  [`Code/figure4_6/private/plot_resp.m`](../../Code/figure4_6/private/plot_resp.m),
  and [`Code/common/matlab/`](../../Code/common/matlab/)

## Additional output

- `Data/figure3_6/figure5_maxl.mat`: estimates, Hessian, shocks, and
  variance decomposition

The optimizer starts from `inv(chol(cov(Y)))`, so the estimation is
deterministic.

## Sample

The common sample contains 224 interviews, broadcast by Bloomberg, CNBC, Fox
Business, Yahoo Finance, and CNN. The interview of 29 May 2026 is excluded
because its TFUT02 starting quote is 16 minutes from the window start. See
`Data/figure3_6/input_readiness.csv`.
