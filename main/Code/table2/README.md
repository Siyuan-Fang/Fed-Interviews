# Table 2 Code

| Program | Description |
|---|---|
| `run_table2.py` | Computes Table 2 and the monthly totals used by Figure 2 |

## Usage

From the package root:

```bash
python3 Code/table2/run_table2.py
```

Input: `Data/common/matched/`, restricted to the common sample defined in
`Code/common/analysis_sample.py`.

Outputs:

- `Tables/table2/table2.csv`
- `Tables/table2/table2.md`
- `Data/table2/monthly_abs_change.csv` (input to Figure 2)

## Definitions

- Panel A: `sum(abs(change)) * 100`, in percentage points.
- Panel B: `sum(abs(change)) / N * 10000`, in basis points, where `N` is the
  number of events of each type.
