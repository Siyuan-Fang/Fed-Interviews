# Figure 4

Responses of TFUT02 and SP500 to the two shocks identified from Fed Chair
speeches (52 events: 50 by Chair Powell and 2 by Chair Warsh), with bands of
±2 asymptotic standard errors. The two shocks are interpreted as pure forward
guidance and information forward guidance.

## File

- [`figure4_full.png`](figure4_full.png)

The file contains both shock panels; the paper displays them as separate
panels.

## Construction

After preparing the inputs (see [`Figures/figure3/README.md`](../figure3/README.md#construction)),
run in MATLAB from the package root:

```matlab
addpath('Code/figure4_6')
run_figures_4_5_6(4)
```

## Inputs and code

- Data: [`Data/figure3_6/reg_chair_speeches.csv`](../../Data/figure3_6/reg_chair_speeches.csv)
- Code: [`Code/figure4_6/run_figures_4_5_6.m`](../../Code/figure4_6/run_figures_4_5_6.m),
  [`Code/figure4_6/private/plot_resp.m`](../../Code/figure4_6/private/plot_resp.m),
  and [`Code/common/matlab/`](../../Code/common/matlab/)

## Additional output

- `Data/figure3_6/figure4_maxl.mat`: estimates, Hessian, shocks, and
  variance decomposition

The optimizer starts from `inv(chol(cov(Y)))`, so the estimation is
deterministic.
