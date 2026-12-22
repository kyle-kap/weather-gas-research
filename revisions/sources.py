"""Optional network refresh. Cached raw files stay outside version control."""

from pathlib import Path
import re
import json
from datetime import datetime
import time
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "inputs"
RAW = ROOT / "raw"


def get(name, url, **params):
    path = RAW / name
    if not path.exists():
        RAW.mkdir(exist_ok=True)
        response = requests.get(url, params=params, timeout=150)
        response.raise_for_status()
        path.write_bytes(response.content)
    return path


def contract(num):
    src = get(
        f"ng{num}.html", f"https://www.eia.gov/dnav/ng/hist/rngc{num}d.htm"
    ).read_text()
    if f"Futures Contract {num}" not in src:
        raise ValueError("Unexpected EIA contract")
    quotes = {}
    for row in src.split("</tr>"):
        found = re.search(r"(202[0-4] [A-Za-z]{3}- *[0-9]+) to", row)
        if not found:
            continue
        mon = pd.Timestamp(datetime.strptime(found[1].replace("- ", "-"), "%Y %b-%d"))
        values = re.findall("class='B3'>(.*?)</td>", row)
        if mon.weekday() != 0 or len(values) != 5:
            raise ValueError(mon)
        for offset, v in enumerate(values):
            if v not in ("", "NA"):
                day = mon + pd.Timedelta(days=offset)
                if day in quotes or float(v) <= 0:
                    raise ValueError(day)
                quotes[day] = float(v)
    return pd.Series(quotes, name=f"F{num}").loc["2020-08-01":]


def futures():
    frame = pd.concat([contract(i) for i in range(1, 5)], axis=1)
    if frame.isna().any().any() or frame.index[-1] != pd.Timestamp("2024-04-05"):
        raise ValueError("Mismatched EIA coverage")
    return frame


AIRPORTS = {
    "KORD": (41.98, -87.90, "America/Chicago"),
    "KLGA": (40.78, -73.87, "America/New_York"),
    "KBOS": (42.36, -71.01, "America/New_York"),
}


def forecasts(station):
    path = get(
        station + ".csv",
        "https://mesonet.agron.iastate.edu/cgi-bin/request/mos.py",
        station=station,
        model="MEX",
        year1=2020,
        month1=8,
        day1=1,
        hour1=0,
        year2=2026,
        month2=1,
        day2=1,
        hour2=0,
    )
    d = pd.read_csv(path, parse_dates=["runtime", "ftime"])
    if not (d.station.eq(station) & d.model.eq("MEX")).all():
        raise ValueError(station)
    d = d[(d.runtime.dt.hour == 0) & (d.runtime < "2026-01-01")].copy()
    d["lead"] = (d.ftime - d.runtime).dt.total_seconds() / 3600
    z = d.pivot(index="runtime", columns="lead", values="n_x")
    # MEX 00 UTC sequence: high, low, high, ... . Pair the low at 36h
    # with the high at 48h for the first full target day, then advance 24h.
    pairs = {}
    for h in range(1, 8):
        pairs[f"{station}_min{h}"] = z[24 * h + 12]
        pairs[f"{station}_max{h}"] = z[24 * h + 24]
    df = pd.DataFrame(pairs)
    if ((df.abs() > 140) & df.notna()).any().any():
        raise ValueError("Check temperature encoding")
    return df


def reference(station):
    lat, lon, tz = AIRPORTS[station]
    f = get(
        station + ".era",
        "https://archive-api.open-meteo.com/v1/archive",
        latitude=lat,
        longitude=lon,
        start_date="2020-08-01",
        end_date="2026-01-07",
        daily="temperature_2m_max,temperature_2m_min",
        timezone=tz,
        models="era5",
        temperature_unit="fahrenheit",
    )
    obj = json.loads(f.read_text())
    if obj["daily_units"]["temperature_2m_max"] != "°F" or obj["timezone"] != tz:
        raise ValueError(station)
    z = pd.DataFrame(obj["daily"])
    return pd.Series(
        (z.temperature_2m_max + z.temperature_2m_min).values / 2,
        index=pd.to_datetime(z.time),
        name=station,
    )


def build():
    DATA.mkdir(exist_ok=True)
    frames = []
    for station in AIRPORTS:
        if frames and not (RAW / (station + ".csv")).exists():
            time.sleep(30)
        frames.append(forecasts(station))
    f = pd.concat(frames, axis=1).reindex(pd.date_range("2020-08-01", "2025-12-31"))
    ref = pd.concat([reference(station) for station in AIRPORTS], axis=1)
    print(f.count().groupby(f.columns.str[:4]).min(), ref.count())
    f.to_csv(DATA / "mex.csv", index_label="date", float_format="%.1f")
    ref.to_csv(DATA / "reference.csv", index_label="date", float_format="%.2f")
    futures().to_csv(DATA / "futures.csv", index_label="date")


if __name__ == "__main__":
    build()
