# Weather forecasts and Henry Hub natural gas prices

**Kyle Kaplan · Michigan Finance and Mathematics Society · Independent research**

On January 12, 2024, Henry Hub spot gas rose **319%** in one day. February futures rose **7%**. Three days earlier, NOAA forecasts had already captured nearly all the cold that the January 12 forecast projected for the holiday weekend.

How much of a price move can we explain with information that was new to the market?

![January 12 weather revisions and the difference between spot and futures prices](revisions/results/forecast.png)

## Findings

**The dates in a forecast matter.** Across 1,168 comparisons where both measures changed by at least one Fahrenheit degree day, the rolling six-day total and the forecast revision for the same six dates moved in opposite directions 250 times.

**A few reversals explain much of the historical relationship.** Twelve of 4,503 price intervals accounted for 40.8% of the negative weather slope under the main spike definition. Using weather from before the starting quote reduced that share to 9.5%. The size of this decline depends on the spike threshold.

**Evidence of predictability is weak.** Newer forecasts reduced mean absolute weather error by 12.8%. Across 449 matched price intervals, none of 24 comparisons survived adjustment for multiple testing. Earlier revisions reduced first-contract mean squared error by 0.28% overall, with worse performance in two of three evaluation periods.

Daily quotes and forecast initialization times cannot establish how quickly traders responded. That question requires publication timestamps and intraday quotes for the same contract.

## Research guide

| Study | Sample | What to look for |
|---|---|---|
| [Forecast revisions](revisions/README.md) | 2020–25 forecasts, futures through April 2024 | Matched target dates, forecast accuracy and the futures curve |
| [Price reversals](reversals/README.md) | 2008–25 | Which intervals drive the regression slope and how timing changes it |
| [Baseline analysis](baseline/README.md) | 2021–25 | Source reconciliation, seasonal normals, lag tests and sensitivity to extreme prices |

Each study includes its inputs, code, results and methods. The studies use different weather sources, units and periods. Compare estimates within each study.

## Reproduce

From the repository root, install the dependencies once. All three studies then run offline using the included data.

```bash
python -m pip install -r requirements.txt
python run.py
```

Use `python run.py --tests-only` for the 17 checks without rebuilding figures or tables. The optional download scripts are separate from the offline workflow.
