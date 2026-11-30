# Table 1 Code

| Program | Description |
|---|---|
| `generate_matched.py` | Matches raw futures quotes to event windows and writes `Data/common/matched/` |
| `run_table1.py` | Computes Table 1 from `Data/common/matched/` |

## Usage

From the package root:

```bash
python3 Code/table1/run_table1.py
```

Outputs: `Tables/table1/table1.csv` and `Tables/table1/table1.md`.

Rebuilding the event-window data is optional and requires the raw futures
files described in [`Data/README.md`](../../Data/README.md):

```bash
python3 Code/table1/generate_matched.py --assets ED2 ED3 ED4 SP500 MP1 TFUT02 TFUT10
```

Without `--assets`, the program matches the four base assets (ED2, ED3, ED4,
SP500) only. Additional options:

| Option | Description |
|---|---|
| `--events` | Restrict matching to selected event groups (`fomc_announcement`, `chair_speeches`, `interviews`, `minutes`) |
| `--raw-dir` | Directory containing the raw futures files (default: `Data/common/raw/`) |
| `--output-dir` | Destination of the matched files (default: `Data/common/matched/`) |
| `--manifest` | Optional CSV recording the hash, coverage, and row count of each raw input |

## Inputs to `generate_matched.py`

- Event calendars in `Data/common/events/`
- Raw futures files in `Data/common/raw/` (not included)
- Macroeconomic release times:
  `Data/common/auxiliary/macro_data_release_clean.csv` and
  `Data/common/auxiliary/macro_release_times_extension.csv`

## Event windows

| Event type | Before | After |
|---|---:|---:|
| FOMC announcements | 10 minutes | 20 minutes |
| Fed Chair speeches | 15 minutes | 75 minutes |
| Interviews | 15 minutes | 75 minutes |
| FOMC Minutes | 10 minutes | 50 minutes |

If a macroeconomic data release falls inside a window, the window ends at the
first such release.

## Matching conventions

- Event times are stored in US Eastern time with explicit UTC offsets and
  are converted to UTC before matching. Macroeconomic release times are
  converted to UTC from their recorded time zones. All matched timestamps
  are in UTC.
- Each endpoint is matched to the nearest available one-minute bar. Endpoints
  outside the time coverage of the raw data are left missing. The quote-gap
  restriction is applied downstream by `Code/common/analysis_sample.py`.
- Starting prices: for ED2–ED4, SP500, and MP1, the bar `open` is used for
  FOMC announcements and the bar `close` for all other events; TFUT02 and
  TFUT10 always use the bar `open`. Ending prices always use the bar `close`.
- `change = log(CLOSE2) - log(CLOSE)`.

The column names `15bf` and `75aft` denote the window start and end for all
event types; the actual offsets are those in the table above. See
[`Data/common/README.md`](../../Data/common/README.md#matched-files) for the
full column definitions.
