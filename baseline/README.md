# Weather and Henry Hub spot prices | MFAMS research note

**The apparent signal weakens when weather must precede the entire price move.** Higher heating degree days (HDD) indicate colder conditions. The estimated slope runs against the original positive hypothesis. Replacing the rolling measure improves some retrospective scores, but neither lag selection nor a winter interaction provides persuasive evidence of predictability.

![Price spikes, seasonal normal, lag intervals and annual validation](results/evidence.png)

## What changed

The [original exploratory script and results](https://github.com/kyle-kap/weather-gas-research/tree/67742449e1183281f04e86f73152356160b51c78) remain in Git history. This study reconstructs the original training period (February 1, 2021 through January 3, 2025, 984 rows) and evaluation period (January 6 through December 31, 2025, 246 rows). The first 19 quotes are outside the common sample because of the rolling warm-up. The original 80/20 split was already examined. Treat every comparison here as exploratory.

| Model on simple price changes | Training slope per HDD | HAC p | Training R² | Holdout correlation | MSE reduction vs training mean |
|---|---:|---:|---:|---:|---:|
| Trailing 30 days, yesterday | −0.00159 | .111 | .00167 | .033 | 0.06% |
| Seasonal, yesterday | −0.00325 | .089 | .00481 | .078 | 0.58% |
| Seasonal, day before previous quote | −0.00222 | .440 | — | −.010 | −0.50% |

The middle estimate amounts to −0.325 percentage points per extra °C-day, with a pointwise 95% interval of −0.700 to +0.050. On log changes the same timing shift cuts correlation from .131 to .022 and the MSE reduction from 1.59% to 0.02%. The earlier specification improves chronology but cannot establish that a reanalysis was published in time.

## The tails change the interpretation

All 1,249 positive quotes agree across FRED and the underlying EIA table. Both lack quotes on 55 weekdays. This verifies transcription across publications of the same series. Returns span consecutive observed quotes, without filling missing days.

* January 11–12, 2024 went from $3.15 to $13.20 per MMBtu (+319.05%). The next quote on January 16 was $3.25 (−75.38%). January 12 alone contributes 54.34% of the original training residual sum of squares. The January 11 three-city proxy was 3.01 HDD below normal. A national price spike can coincide with locally mild weather.
* February 17, 2021 reached $23.86 from $11.32. Excluding returns ending February 11–22, 2021 and January 12–17, 2024 reduces original residual skewness from 13.28 to 1.17 and Pearson kurtosis from 299.10 to 12.15. The seasonal simple slope shrinks from −.00325 to −.00159. These post hoc exclusions are sensitivity checks only. All primary estimates retain the events.
* January 17–21, 2025 fell from $9.86 to $4.40. January 20 weather falls inside this interval. Removing only January 21 from scoring turns the log seasonal model's 1.59% MSE improvement into a 0.62% loss. This is the most favorable day selected after evaluation, a concentration diagnostic.

## Specification and validation

Compute positive parts of 18.33°C minus mean temperature before averaging cities equally. Preserve the original Eastern time convention for all three cities. Average HDD by month and day across 1991–2020, interpolating February 29 between adjacent normals. Subtract this fixed seasonal cycle from 2021–25 observations. This is a custom reanalysis climatology. Open-Meteo defaults may combine weather products across years. A single consistent model and demand weights would improve comparability.

Calendar lags are constructed before joining quotes. Each OLS includes an intercept. Bartlett HAC uses five observation lags, with 10 and 20 in sensitivity checks. The 14 separate tests cover days 1–7 and both return definitions. Minimum Holm-adjusted p is .920. Joint seven-lag Wald p-values are .298 (simple) and .232 (log). The December–February slope interaction gives .627 and .301. Pointwise intervals and other model comparisons lack a global selection adjustment. A handful of shocks can undermine asymptotic inference.

AR(1) uses the previous observed change with fixed training coefficients. Adding prior-day seasonal weather reduces log holdout MSE by 1.83% relative to AR alone but increases absolute error by 0.11%. Annual expanding fits train through the preceding December, dropping the first common row for the AR lag. MSE gains versus AR are −1.35%, +1.15%, +1.89% in 2023–25. The pooled gain is 1.09%, with a paired HAC 95% interval for the raw mean loss difference of [−0.000073, +0.000347]. These years overlap the original split. They provide a stability check, not independent replication. Never compare raw RMSE across different targets.

## Reproduction

From the repository root with its Python dependencies installed, run the following offline.

```bash
python baseline/test_study.py
python baseline/study.py
python baseline/validation.py
python baseline/timing.py
python baseline/figures.py
```

The frozen inputs were retrieved December 21, 2026 ET. The tests pin this vintage. To independently refresh in a separate copy, run python baseline/prepare.py from the original repository root with network access and an empty baseline/raw directory. It uses the original city definitions and caches responses. Review any changes before replacing the snapshot. Tested with pandas 2.2.3, numpy 2.3.5, scipy 1.17.0, statsmodels 0.15.0 and matplotlib 3.10.8.

The results directory includes coefficients, scores, separate lags, top 20 absolute training changes with original Cook's distances, sensitivity estimates, predictions, annual validation and timing comparisons. Positive loss reductions favor the new model. The validation low and high columns refer to raw baseline minus model squared loss. Source data come from [FRED DHHNGSP](https://fred.stlouisfed.org/series/DHHNGSP), [EIA](https://www.eia.gov/dnav/ng/hist/rngwhhdD.htm) and [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api).

## Next experiment | Forecast revisions

Freeze one test before examining a fresh period. For two consecutive model runs, difference forecast HDD over the same seven delivery dates and locations. Retain initialization, actual availability in UTC, valid date and model version. Reject missing vintages and any run available after the decision cutoff. Use a timestamped Henry Hub futures contract with a fixed roll rule and no cross-contract returns. Separate immediate repricing from subsequent drift. Test delayed returns against a price-only benchmark with overlapping-window inference and transaction costs. Keep storage-release windows and freeze-offs as specified sensitivity analyses. Without archived availability and executable prices, the present exercise cannot resolve market efficiency.
