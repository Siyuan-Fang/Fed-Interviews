# Table 3 Code

| Program | Description |
|---|---|
| `01_prepare_reg_inputs.py` | Writes the regression inputs `Data/table3/reg_*.csv` |
| `02_build_forward_guidance.py` | Writes the forward-guidance factors `Data/table3/factor_*.csv` |
| `03_estimate_table3_panel_a.py` | Estimates Panel A and writes `Tables/table3/` |

## Usage

From the package root, in this order:

```bash
python3 Code/table3/01_prepare_reg_inputs.py
python3 Code/table3/02_build_forward_guidance.py
python3 Code/table3/03_estimate_table3_panel_a.py
```

`01_prepare_reg_inputs.py` must also be run before
`Code/common/prepare_figure_inputs.py`, which reads its output.

## Method

- The sample is the common sample defined in `Code/common/analysis_sample.py`:
  61 FOMC announcements, 52 Chair speeches, 225 interviews, and 61 Minutes
  releases.
- The forward-guidance factor is the first principal component of ED2, ED3,
  and ED4. Each series is centered and divided by its sample standard
  deviation before the decomposition.
- The factor is scaled to unit standard deviation, and its sign is chosen so
  that the ED2 coefficient is positive.
- Each asset change is regressed on the factor and an intercept by OLS, with
  HC0 heteroskedasticity-robust standard errors. Coefficients and standard
  errors are multiplied by 10000.
- Asset changes and factors are merged one-to-one on UTC event time and
  title.
