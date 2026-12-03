# Table 3 Data

| File | Description | Written by |
|---|---|---|
| `reg_<event>.csv` | Log price changes of ED2, ED3, ED4, and SP500 for each event in the common sample | `Code/table3/01_prepare_reg_inputs.py` |
| `factor_<event>.csv` | Standardized forward-guidance factor for each event | `Code/table3/02_build_forward_guidance.py` |

`<event>` is one of `fomc_announcement` (61 events), `chair_speeches` (52),
`interviews` (224), and `minutes` (61). The sample is
defined in `Code/common/analysis_sample.py`.

Both file types contain `date` (UTC calendar date), `event_time_utc`, and
`title`. The regression inputs also contain the four asset changes in
log-change units; the factor files contain `factor`. Events are identified
by `event_time_utc` and `title`, which distinguishes multiple interviews on
the same day.

The regression inputs are also read by `Code/common/prepare_figure_inputs.py`
to define the event sample of Figures 3–6.
