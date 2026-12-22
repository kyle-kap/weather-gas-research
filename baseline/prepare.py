"""Refresh the frozen sample only on explicit invocation."""
from pathlib import Path
import re
from datetime import datetime
import pandas as pd
import requests
import numpy as np

START, END = '2021-01-01', '2025-12-31'
CITIES = {'Chicago': (41.88, -87.63), 'New York': (40.71, -74.01), 'Boston': (42.36, -71.06)}

HERE = Path(__file__).resolve().parent
FRED = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP'
EIA = 'https://www.eia.gov/dnav/ng/hist/rngwhhdD.htm'
ARCHIVE = 'https://archive-api.open-meteo.com/v1/archive'


def fetch(name, url, **params):
    path = HERE/'raw'/name
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        response = requests.get(url, params=params, timeout=120)
        response.raise_for_status()
        path.write_bytes(response.content)
    return path


def prices():
    p = pd.read_csv(fetch('fred.csv', FRED), index_col=0, parse_dates=True)['DHHNGSP']
    p = pd.to_numeric(p.loc[START:END])
    if not p.index.is_unique or not p.index.is_monotonic_increasing:
        raise ValueError('Duplicate or unordered FRED dates')
    days = pd.bdate_range(START, END)
    if len(p.index.difference(days)):
        raise ValueError('Unexpected weekend price')
    source = fetch('eia.html', EIA).read_text()
    values = {}
    for row in source.split('</tr>'):
        match = re.search(r'(20[12][0-9] [A-Za-z]{3}- *[0-9]+) to', row)
        if not match:
            continue
        monday = pd.Timestamp(datetime.strptime(match[1].replace('- ', '-'), '%Y %b-%d'))
        cells = re.findall("class='B3'>(.*?)</td>", row)
        if monday.weekday() or len(cells) != 5:
            raise ValueError(monday)
        for i, cell in enumerate(cells):
            values[monday + pd.Timedelta(days=i)] = float('nan' if cell in ('', 'NA') else cell)
    out = pd.DataFrame({'fred':p, 'eia':pd.Series(values)}, index=days)
    if not out.fred.equals(out.eia) or out.fred.count() < 1200:
        raise ValueError(out.loc[~out.fred.eq(out.eia) & out.notna().any(axis=1)])
    if not np.isfinite(out.fred.dropna()).all() or out.fred.dropna().min() <= 0:
        raise ValueError('Invalid price')
    return out


def weather():
    import json
    frames = []
    for start, end in [('1991-01-01','2020-12-31'), (START,END)]:
        frame = pd.DataFrame(index=pd.date_range(start, end))
        for city, (lat, lon) in CITIES.items():
            file = fetch(city.replace('New York','NY')+start[:4]+'.json', ARCHIVE,
                         latitude=lat, longitude=lon, start_date=start, end_date=end,
                         daily='temperature_2m_mean', timezone='America/New_York')
            obj = json.loads(file.read_text())
            daily = obj['daily']
            if (obj['daily_units']['temperature_2m_mean'] != '°C'
                    or not frame.index.equals(pd.to_datetime(daily['time']))):
                raise ValueError(city)
            frame[city] = daily['temperature_2m_mean']
        frames.append(frame)
    temp = pd.concat(frames)
    if not np.isfinite(temp.values).all() or temp.abs().max().max() > 60:
        raise ValueError('Missing or implausible temperature')
    return temp


if __name__ == '__main__':
    p, t = prices(), weather()
    print(p.count(), p.isna().sum(), t.describe())
    p.to_csv(HERE/'inputs/prices.csv', index_label='date')
    t.to_csv(HERE/'inputs/temperature.csv', index_label='date')
