# What changed in the forecast?

On January 12, 2024, the next six days looked colder than they had on Thursday. There are two ways that can happen. A weather model can revise its temperatures, or an especially cold date can enter the six-day window. The second effect was twice as large as the first.

![January 2024 forecast runs matched by target date](results/forecast.png)

## One weekend, three measurements

The January 9 run already forecast 158.5 Fahrenheit heating degree days (HDD) for January 13–16. By January 12 that estimate reached 159.8, a rise of just 0.84%. Over the same three days, spot gas went from $3.25 to $13.20. The weather index was already forecasting a cold weekend well before Friday's jump.

| 00 UTC model run | Jan 13 | Jan 14 | Jan 15 | Jan 16 | Total HDD | Henry Hub spot | February futures |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jan 9 | 28.3 | 42.3 | 44.7 | 43.2 | 158.5 | $3.25 | $3.190 |
| Jan 10 | 27.8 | 41.5 | 44.7 | 44.5 | 158.5 | $3.25 | $3.039 |
| Jan 11 | 26.2 | 41.8 | 44.5 | 43.8 | 156.3 | $3.15 | $3.097 |
| Jan 12 | 27.0 | 40.5 | 46.8 | 45.5 | 159.8 | $13.20 | $3.313 |

The four-day event window holds the holiday weekend fixed. The six-day test below follows the same rule on every date. The January episode was selected after observing the spike. A three-airport forecast cannot tell us how national demand, pipeline capacity, supply disruptions or holiday delivery conventions affected the spot quote. February futures and January spot gas also represent different delivery periods.

## Separating revisions from the calendar

Let $H_{t,j}$ be projected HDD from the 00 UTC run on date $t$ for date $t+j$. For a common set of six target dates, forecast news is

$$U_t=\sum_{j=1}^{6}(H_{t,j}-H_{t-1,j+1}).$$

The change between two successive next-six-day totals equals

$$\Delta W_t=U_t+H_{t-1,7}-H_{t-1,1}.$$

The final two terms use only the previous forecast. On January 12 they added 41.00 − 26.67 = 14.33 HDD. The remaining 7.17 HDD was new information relative to this particular forecast.

| Minimum absolute move in both measures | Run pairs | Opposite signs | Fraction |
|---|---:|---:|---:|
| All pairs including zero changes | 1,970 | 401 | 20.4% |
| 1 HDD | 1,168 | 250 | 21.4% |
| 2 HDD | 869 | 159 | 18.3% |
| 5 HDD | 410 | 28 | 6.8% |

A zero change never counts as an opposite sign. The one-HDD floor limits near-zero comparisons. During November–March the corresponding share is 162/667 (24.3%). Forecast windows overlap. These are descriptive frequencies.

## Is the weather information useful?

Compare each run's six-day total with a local-day ERA5 reference for precisely those dates. Mean absolute error falls from 6.95 to 6.06 °F-days, a 12.8% improvement. All six calendar-year slices improve, including the partial first year. ERA5 is a gridded reanalysis, and its local-day extrema can differ from station forecast windows. This tests the direction of skill improvement against a common proxy. Reference data never enter a price forecast.

## What moved with the update?

The table reports log price changes in basis points per 10 additional forecast HDD. Each regression includes an intercept. Pointwise 95% intervals use month-clustered standard errors and a t reference with 44 degrees of freedom.

| Update dated on ending quote day | Slope | 95% interval | Unadjusted p |
|---|---:|---:|---:|
| Henry Hub spot | +253.2 | [42.4, 464.1] | .020 |
| First futures contract | +18.7 | [−53.7, 91.1] | .605 |
| Fourth futures contract | +8.3 | [−45.6, 62.1] | .758 |
| First minus fourth log change | +10.4 | [−11.2, 32.1] | .338 |

The spot coefficient looks compelling in isolation. Yet even **tomorrow's** forecast revision lines up with today's first-contract return (unadjusted p = .021). This future-date comparison cannot be traded. Common information, serial dependence and chance can all produce alignment. None of the 24 comparisons survives Holm adjustment at 5%. The smallest adjusted p is .367. The different spot and futures p-values alone do not establish a difference in their slopes.

### Sample and evaluation

* EIA supplies 922 joint quotes from August 3, 2020 through April 5, 2024. Require adjacent calendar dates within one month, with the later date between the 2nd and 20th. This conservatively avoids end-of-month contract changes. It removes weekends and many holiday shocks, including January 12–16. The results apply to the retained intervals.
* Index an interval by ending date t. Compare each price series with updates dated t−2, t−1, t and t+1. The 449-row common sample requires spot, all four futures contracts and all four forecast dates. The sixth outcome is the change in log(F1/F4). The t+1 diagnostic is deliberately forward looking. Month clustering allows dependence within a month and can miss cross-month dependence.
* For prediction use only t−2, the day before the first quote. Rebuild the sample independently of spot and subsequent forecast availability. Every January from 2022 onward, refit on earlier years and compare with the training mean. The 279 evaluation intervals cover 2022, 2023 and part of 2024. First-contract MSE reductions were +0.64%, −0.20% and −0.80%, respectively. Pooling squared errors gives +0.28%. The relative first-versus-fourth outcome worsens by 0.15%. The history informed model design, so these are exploratory walk-forward results.
* Initialization time differs from public dissemination time. A daily quote cannot separate a fast response from later drift. A defensible event study needs publication logs, intraday prices for the same contract, and a forecast benchmark reflecting what traders already knew.

## Data and reproduction

[NOAA extended GFS MOS](https://vlab.noaa.gov/web/mdl/extended-range-gfs-mos) data come from the [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/mos/). Use MEX 00 UTC runs from August 2020 through December 2025 at KORD, KLGA and KBOS. Pair the low at +36 hours with the high at +48 hours, then advance by 24 hours up to day seven. Compute max(65°F − midpoint, 0) at each station and average equally. Earlier project sections used Celsius. One Fahrenheit degree day equals 5/9 Celsius degree days. Missing forecasts remain blank. Of 1,979 calendar dates, 1,975 have full runs and 1,970 have consecutive pairs.

[Open-Meteo ERA5](https://open-meteo.com/en/docs/historical-weather-api) supplies daily maximum and minimum temperatures near each airport. [EIA NYMEX futures](https://www.eia.gov/dnav/ng/ng_pri_fut_s1_d.htm) provide the first four [delivery ranks](https://www.eia.gov/dnav/ng/tbldefs/ng_pri_fut_tbldef2.asp). Spot quotes come from the earlier [FRED DHHNGSP](https://fred.stlouisfed.org/series/DHHNGSP) snapshot. Inputs are frozen as retrieved December 21, 2026 ET.

Run from the repository root with the existing dependencies installed.

```bash
python revisions/study.py
python revisions/audit.py
python revisions/exhibit.py
python revisions/test_revision.py
```

The optional sources.py rebuilds inputs using the network. Run it in a separate checkout with an empty revisions/raw directory. The tests and exhibit document this frozen vintage. [Forecast accounting](results/calendar.csv) · [Weather skill](results/skill.csv) · [January runs](results/january.csv) · [Common price sample](results/panel.csv) · [Regressions](results/estimates.csv) · [Sensitivity checks](results/checks.csv) · [Forecast errors and scores](results/scores.csv)
