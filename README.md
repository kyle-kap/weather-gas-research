# When the cold arrives after the price spike

**Kyle Kaplan · MFAMS independent research · Henry Hub natural gas, 2008–2025**

On Friday, January 12, 2024, Henry Hub spot gas rose from $3.15 to $13.20 per MMBtu. The next quote, on Tuesday, was $3.25. Monday was unusually cold across Chicago, New York and Boston. A regression using Monday's weather pairs that cold with a 75% price collapse. By Monday, the price had already quadrupled.

How much of the negative relationship between cold weather and gas price changes comes from intervals like this one?

![Weather timing over the January 2024 holiday weekend and exact contributions to the regression slope](extension/results/reversals.png)

[Jump to the forecast revision study](#what-the-forecasts-actually-said)

## Twelve crossings

Across 4,503 consecutive quote intervals, 12 fell from at least 1.5 times the recent median to below that threshold. They account for **40.8% of the negative slope** when weather is dated one day before the ending quote. Move the weather measurement to one day before the starting quote and their share falls to **9.5%**. The same 12 intervals enter both calculations.

The 15 upward crossings contribute +1.92 basis points per extra heating degree day under the first convention. They offset some of the negative slope. The remaining 4,462 intervals with both prices below the threshold still contribute −8.27 basis points. Reversals explain part of the puzzle.

These are signed contributions to a fitted coefficient. The categories use both prices and can only be assigned after the move. The forecasting exercise below uses no crossing labels.

## What information survives the timing check?

| Weather date | Price controls | Log change in basis points per extra °C-day | 95% HAC interval | p |
|---|---|---:|---:|---:|
| Day before ending quote | None | −14.58 | [−26.01, −3.15] | .012 |
| Day before starting quote | None | −5.28 | [−13.81, 3.25] | .225 |
| Day before ending quote | Prior change and price premium | −5.92 | [−16.63, 4.78] | .278 |
| Day before starting quote | Prior change and price premium | +1.64 | [−9.07, 12.34] | .765 |

The estimated association weakens when the weather date moves earlier. This also changes the age of the weather observation. The comparison alone cannot distinguish a timing problem from a short-lived physical effect. Intervals are pointwise, with five HAC lags. The specifications were explored on this history.

## Can weather improve a price forecast?

Each January from 2013 to 2025, refit using previous years only. Keep coefficients fixed for a year and update predictors at each quote. Compare 3,279 log changes using weather from before the starting quote.

| Price information already available | Years weather reduced MSE | Pooled MSE reduction | Pooled MAE reduction |
|---|---:|---:|---:|
| Last log change | 10 of 13 | +0.052% | −0.002% |
| Last log change and premium over recent median | 5 of 13 | −0.032% | −0.030% |

A cheap price variable changes the conclusion. Adding earlier weather to the second model slightly increases squared error even when any single evaluation year is omitted. Both effects are small. This is a retrospective comparison on spot quotes. Actual publication times, tradable futures prices and forecast revisions remain open work.

[Methods and sensitivity checks](extension/README.md) · [Event ledger](extension/results/events.csv) · [Annual scores](extension/results/annual.csv) · [Coefficient estimates](extension/results/slopes.csv)

## Reproduce

Run from the repository root. The analysis uses frozen inputs and requires no network after installation.

```bash
python -m pip install -r requirements.txt
python extension/reversal.py
python extension/legs.py
python extension/exhibit.py
python extension/test_reversal.py
```

The [initial exploration](src/explore.py) and [2021–25 replication](phase2/README.md) preserve the earlier specifications. The longer study uses a different reanalysis configuration and reference period. Its estimates should be compared within the same sample.

## What the forecasts actually said

The January 9 NOAA forecast already projected 158.5 heating degree days for January 13–16 across three airports. On January 12 the estimate for those same four days was 159.8. Most of the cold was visible in the forecast before the spot price spiked.

![How the six-day forecast changed on January 12](revisions/results/forecast.png)

[Forecast revisions and the futures curve](revisions/README.md) compares 1,970 pairs of dated forecasts. The calendar matters. In 250 of 1,168 comparisons where both measures moved by at least one degree day, the change in the rolling six-day total pointed in the opposite direction from the revision for the same dates.

New forecasts reduced weather error by 12.8%. Evidence of a predictable price response was weaker. Across 449 matched intervals, none of 24 comparisons survived adjustment for multiple testing. A test using only earlier updates improved first-contract mean squared error by 0.28% overall, with losses in two of three evaluation periods.

## Next question

How quickly does the same futures contract reprice after a forecast becomes publicly available? Identifying this requires actual release timestamps and intraday quotes.
