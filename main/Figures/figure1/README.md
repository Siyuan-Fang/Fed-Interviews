# Figure 1

Histograms of high-frequency price changes in ED2, ED4, and SP500 around FOMC
announcements (61 events), Fed Chair speeches (52), and interviews with
Federal Reserve officials (225).

## File

- [`figure1.png`](figure1.png)

## Construction

```bash
python3 Code/figure1/run_figure1.py
```

Input: `Data/common/matched/`, restricted to the common sample defined in
`Code/common/analysis_sample.py`.

The horizontal axis is 100 times the log price change. Within each row
(asset), all panels share a symmetric horizontal range that contains every
observation.
