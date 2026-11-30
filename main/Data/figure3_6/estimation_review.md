# Figure 3–6 Estimation Diagnostics

Reference run: MATLAB R2021b. Figure 3 uses the default seed of 0. The
sample runs from January 2019 through 18 November 2026 (UTC).

| Figure | Event type | N | Student-t degrees of freedom | Exit flag | First-order optimality |
|---|---|---:|---|---:|---:|
| 3 | FOMC announcements | 61 | 1.023, 1.076, 2.365, 3.053 | 3 | 6.59e-04 |
| 4 | Chair speeches | 52 | 1.057, 2.747 | 3 | 5.68e-05 |
| 5 | Interviews | 224 | 2.432, 4.436 | 3 | 8.42e-04 |
| 6 | FOMC Minutes | 61 | 3.946, 1.662 | 3 | 2.17e-04 |

Full diagnostics, including the gradient norm, Hessian condition number and
minimum eigenvalue, and log-likelihood, are in
[`estimation_diagnostics.csv`](estimation_diagnostics.csv).

## Numerical checks

- Exit flag 3 indicates that the change in the objective function fell
  below the function tolerance (`1e-12`).
- The Hessian at the optimum is positive definite for all four models, and
  all standard errors of the impact matrix are real and finite.

## Interpretation

- The response bands are ±2 asymptotic standard errors.
- Student-t components with two or fewer degrees of freedom have infinite
  population variance. For these components, the plotted responses and
  variance shares are based on sample scaling of the shocks.

## Sample

- Figure 3 retains the nearest MP1 quote for 25 of the 61 FOMC
  announcements whose MP1 endpoint gap exceeds 5 minutes (maximum: 56
  minutes).
- Figure 5 excludes one of the 225 interviews (29 May 2026) because its
  TFUT02 starting quote is 16 minutes from the window start.

Event-level quote gaps are reported in
[`input_readiness.csv`](input_readiness.csv).
