# Accounting for the negative weather coefficient

![January 2024 and the decomposition of the weather slope](results/reversals.png)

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

Adding the price premium changes the conclusion. Adding earlier weather to the second model slightly increases squared error even when any single evaluation year is omitted. Both effects are small. This is a retrospective comparison on spot quotes. The [forecast revision study](../revisions/README.md) examines futures quotes and archived weather forecasts separately.

[Methods and sensitivity checks](#sample-construction) · [Event ledger](results/events.csv) · [Annual scores](results/annual.csv) · [Coefficient estimates](results/slopes.csv)

## Sample construction

The frozen [Henry Hub series](https://fred.stlouisfed.org/series/DHHNGSP) contains 4,524 positive quotes from 2008 through 2025. Earlier observations are sparse, particularly before 2007. No quote gap in this sample exceeds five calendar days. We discard the first 21 quotes for predictor construction, leaving 4,503 intervals. An interval has equal weight regardless of duration. No missing price is carried forward. The 2021–25 quotes match the earlier EIA reconciliation.

The temperature file contains daily means in °C from [ERA5 via Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) for Chicago, New York and Boston. All three use Eastern time to preserve the original convention. The two API windows agree throughout the 1997–2007 overlap. The data were retrieved December 21, 2026 ET. The optional refresh.py script caches raw responses and replaces local inputs when run. Use a separate checkout for a new vintage.

Average max(18.33 − temperature, 0) across cities. Subtract the 1978–2007 mean for the same month and day, with February 29 interpolated. Positive deviations mean greater heating needs. The fixed normal ages over time. The three-city index misses southern production disruptions, regional basis risk, storage and other demand. Reanalysis provides a retrospective proxy with no real-time availability guarantee.

## Exact decomposition

For log price change $r_i$ and HDD anomaly $x_i$, define

$$c_i = \frac{(x_i-\bar{x})(r_i-\bar{r})}{\sum_j(x_j-\bar{x})^2}.$$

Summing $c_i$ within any set of intervals gives its contribution to the pooled OLS slope with an intercept. The contributions sum exactly to the slope. Means and denominator are computed over the full regression sample. A negative share means that a group offsets the net slope. Removing a group and refitting changes the denominator and the means.

For each pair of quotes, freeze the reference at the median of the 20 quotes strictly before the starting quote. Classify each endpoint against the same multiple of that reference. The threshold can move between intervals. Entries and exits need not pair up. These are interval counts, not independent storms.

| Multiple | Downward crossings | Share using day before end | Share using day before start |
|---|---:|---:|---:|
| 1.25 | 36 | 38.3% | 65.2% |
| 1.50 | 12 | 40.8% | 9.5% |
| 2.00 | 5 | 33.2% | 0.2% |

The concentration at the later weather date persists across these definitions. **The decline in share at the earlier date is threshold-sensitive.** At 1.25 the share rises even though the contribution shrinks in magnitude from −5.59 to −3.44 basis points because the total slope shrinks faster. Thresholds were chosen for exploration. The full ledger at 1.50 appears in events.csv, with contributions scaled by 10,000. See legs.csv for all thresholds. The additional attribution.csv splits observations using only the starting price, with slopes in decimal units estimated separately within each group.

## Incremental forecast test

The price premium is the natural log of the starting price divided by that frozen median. Every fit has an intercept. The stronger benchmark uses the last observed log change and the premium. An early exploratory nonlinear premium term was discarded because no opening prices reached the 1.5 threshold in the initial training window. The continuous linear premium is identifiable throughout. Both price-only benchmarks and both timing conventions use the same rows where compared.

The annual.csv gain column measures benchmark squared loss minus augmented squared loss, summed within the period. Relative reductions divide by benchmark loss. Positive favors weather. Predictions are in log units. In the model names, before uses the day before the starting quote and yesterday uses the day before the ending quote. The latter is a diagnostic that can overlap the return interval.

The uncertainty file reports 20,000 paired calendar-year resamples of loss totals with seed 395 and the range after dropping one year at a time. The 2.5% and 97.5% quantiles condition on fitted forecasts. Thirteen years provide limited information about rare shocks. Annual resampling ignores dependence between years and shared expanding training sets. The tests measure historical stability and do not correct for research choices.

## Audit trail

The six tests check both weather dates, predictor invariance to future data, exact coefficient reconstruction, crossing labels, within-year coefficient freezing and agreement with baseline prices. Run the commands in the root README. All CSV outputs use decimal units unless labeled bp. The figure text describes the frozen snapshot and should be reviewed after refreshing inputs.
