# Temperature anomalies and natural gas market behavior

**Status: initial research framework; empirical results pending.**

## Research question
Do unusually cold temperatures in major US heating-demand regions predict subsequent changes in Henry Hub natural gas spot prices, particularly during winter?

## Hypotheses
- Colder-than-normal conditions are associated with higher subsequent natural gas returns during heating season.
- The association is stronger in winter than outside winter.

## Methodology
Collect daily Henry Hub spot prices (FRED DHHNGSP) and historical daily temperatures from Open-Meteo for Chicago, New York and Boston. Construct an equal-weight regional heating-degree-day proxy, max(18.33°C − daily mean temperature, 0). Subtract the trailing 30-day mean as a preliminary anomaly proxy (not a climatological normal). Align weather observations conservatively to later price dates and estimate correlations and regressions. Compare winter and nonwinter samples, and reserve the final chronological portion for validation. Future work will replace this proxy with seasonal climatology and incorporate archived forecasts, storage reports and publication timestamps.

## Limitations
Retrospective weather reanalysis is not a real-time forecast. FRED observation dates are not necessarily publication dates. This initial analysis is exploratory, not a tradable backtest or causal identification. Three equally weighted cities are not a national demand index. Spot prices are not directly investable returns.

## Run
```bash
python -m pip install -r requirements.txt
python src/explore.py
```
Outputs are written to `data/` and `results/`. No API keys are required for these example endpoints. Network access is required.

## Sources
- https://fred.stlouisfed.org/series/DHHNGSP
- https://open-meteo.com/en/docs/historical-weather-api
