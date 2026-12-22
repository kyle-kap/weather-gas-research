"""Optional refresh. Offline analysis uses inputs/ only."""
import json
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
CITIES = {'Chicago':(41.88,-87.63),'NY':(40.71,-74.01),'Boston':(42.36,-71.06)}


def get(name,url,**params):
    f = ROOT/'raw'/name
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        r = requests.get(url,params=params,timeout=120)
        r.raise_for_status()
        f.write_bytes(r.content)
    return f


def temperatures():
    frames = []
    for start,end in [(1978,2007),(1997,2025)]:
        data = pd.DataFrame(index=pd.date_range(f'{start}-01-01',f'{end}-12-31'))
        for city,(lat,lon) in CITIES.items():
            name = city+('_1978' if start==1978 else '1997')+'.json'
            file = get(name,'https://archive-api.open-meteo.com/v1/archive',
                       latitude=lat,longitude=lon,start_date=f'{start}-01-01',
                       end_date=f'{end}-12-31',daily='temperature_2m_mean',
                       timezone='America/New_York',models='era5')
            raw = json.loads(file.read_text())
            if (not pd.to_datetime(raw['daily']['time']).equals(data.index)
                    or raw['daily_units']['temperature_2m_mean']!='°C'):
                raise ValueError(city)
            data[city] = raw['daily']['temperature_2m_mean']
        frames.append(data)
    # Independently requested overlap guards against a switch of grids or units.
    pd.testing.assert_frame_equal(frames[0].loc['1997':],frames[1].loc[:'2007'])
    return pd.concat([frames[0],frames[1].loc['2008':]])


if __name__=='__main__':
    t = temperatures()
    f = get('fred.csv','https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP')
    p = pd.read_csv(f,index_col=0,parse_dates=True).DHHNGSP.loc['2008':'2025'].dropna()
    if t.isna().any().any() or (t.abs()>60).any().any() or p.min()<=0:
        raise ValueError('Review refreshed sources')
    p.to_csv(ROOT/'inputs/gas.csv',index_label='date')
    t.to_csv(ROOT/'inputs/era5.csv',index_label='date')
