from pathlib import Path
import pandas as pd
import requests
import matplotlib.pyplot as plt
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
START, END = '2021-01-01', '2025-12-31'
CITIES = {'Chicago': (41.88, -87.63), 'New York': (40.71, -74.01), 'Boston': (42.36, -71.06)}

def weather():
    series = []
    for city, (lat, lon) in CITIES.items():
        response = requests.get('https://archive-api.open-meteo.com/v1/archive', params={'latitude':lat,'longitude':lon,'start_date':START,'end_date':END,'daily':'temperature_2m_mean','timezone':'America/New_York'}, timeout=60)
        response.raise_for_status()
        daily = response.json()['daily']
        temp = pd.Series(daily['temperature_2m_mean'], index=pd.to_datetime(daily['time']), dtype=float, name=city)
        series.append((18.33-temp).clip(lower=0))
    hdd = pd.concat(series, axis=1).mean(axis=1, skipna=False).rename('hdd')
    return pd.DataFrame({'hdd':hdd,'anomaly':hdd-hdd.shift(1).rolling(30).mean()})

def main():
    for folder in ('data','results'):
        (ROOT/folder).mkdir(exist_ok=True)
    prices = pd.read_csv('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP', index_col=0, parse_dates=True).iloc[:,0].pipe(pd.to_numeric, errors='coerce').loc[START:END].dropna()
    prices = prices[prices>0]
    returns = prices.pct_change(fill_method=None).rename('return')
    w = weather()
    # Prior calendar day's weather; exploratory only, not a point-in-time backtest.
    df = returns.to_frame().join(w.shift(1)).dropna()
    df['winter'] = df.index.month.isin([12,1,2])
    df.to_csv(ROOT/'data'/'aligned.csv')
    if len(df)<30: raise ValueError('Insufficient aligned observations')
    train = df.iloc[:int(.8*len(df))]
    test = df.iloc[int(.8*len(df)):]
    model = sm.OLS(train['return'], sm.add_constant(train[['anomaly']])).fit(cov_type='HAC', cov_kwds={'maxlags':5})
    pred = model.predict(sm.add_constant(test[['anomaly']], has_constant='add'))
    report = model.summary().as_text() + f'\nHoldout correlation: {pred.corr(test["return"]):.4f}\n' + str(df.groupby('winter')[['anomaly','return']].corr())
    (ROOT/'results'/'summary.txt').write_text(report)
    print(report)
    fig, ax = plt.subplots()
    ax.scatter(df['anomaly'], df['return']*100, alpha=.25, s=10)
    ax.set(xlabel='Prior-day heating degree anomaly (°C-days)', ylabel='Spot price change (%)', title='Temperature anomalies and Henry Hub prices')
    fig.tight_layout(); fig.savefig(ROOT/'results'/'scatter.png', dpi=160)

if __name__ == '__main__': main()
