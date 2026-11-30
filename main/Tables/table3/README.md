# Table 3, Panel A

Response of ED2, ED3, ED4, and SP500 to a one-standard-deviation change in
the forward-guidance factor, by type of communication.

## Files

- [`table3_panel_a.csv`](table3_panel_a.csv): full precision, including the
  number of observations (`nobs`) in each regression
- [`table3_panel_a.md`](table3_panel_a.md): rounded to two decimals

## Construction

```text
Data/common/matched/*.csv
    │
    ▼
Code/table3/01_prepare_reg_inputs.py ──► Data/table3/reg_*.csv
    │
    ▼
Code/table3/02_build_forward_guidance.py ──► Data/table3/factor_*.csv
    │
    ▼
Code/table3/03_estimate_table3_panel_a.py ──► Tables/table3/table3_panel_a.{csv,md}
```

```bash
python3 Code/table3/01_prepare_reg_inputs.py
python3 Code/table3/02_build_forward_guidance.py
python3 Code/table3/03_estimate_table3_panel_a.py
```

The forward-guidance factor is the first principal component of the
standardized ED2, ED3, and ED4 changes, scaled to unit standard deviation and
signed so that the ED2 coefficient is positive. Each column reports the OLS
coefficient from a regression of the asset change on the factor and an
intercept, in basis points, with HC0 heteroskedasticity-robust standard
errors in parentheses. The factor is estimated separately for each type of
communication.
