# Figure 6

Responses of TFUT02 and SP500 to the two shocks identified from FOMC Minutes
releases (61 events), with bands of ±2 asymptotic standard errors. The model
is the same as in Figures 4 and 5.

## File

- [`figure6_full.png`](figure6_full.png)

The file contains both shock panels; the paper displays them as separate
panels.

## Construction

After preparing the inputs (see [`Figures/figure3/README.md`](../figure3/README.md#construction)),
run in MATLAB from the package root:

```matlab
addpath('Code/figure4_6')
run_figures_4_5_6(6)
```

## Inputs and code

- Data: [`Data/figure3_6/reg_minutes.csv`](../../Data/figure3_6/reg_minutes.csv)
- Code: [`Code/figure4_6/run_figures_4_5_6.m`](../../Code/figure4_6/run_figures_4_5_6.m),
  [`Code/figure4_6/private/plot_resp.m`](../../Code/figure4_6/private/plot_resp.m),
  and [`Code/common/matlab/`](../../Code/common/matlab/)

## Additional output

- `Data/figure3_6/figure6_maxl.mat`: estimates, Hessian, shocks, and
  variance decomposition

The optimizer starts from `inv(chol(cov(Y)))`, so the estimation is
deterministic.
