"""A fixed-vintage exhibit. The numeric annotations refer to Jan 2024."""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from study import read, OUT, DATA, paths
import pandas as pd

x = paths(read(DATA / "mex.csv"))
u = read(OUT / "calendar.csv").loc["2024-01-12"]
e = read(OUT / "january.csv")
ink, gray, red, blue, paper, line = (
    "#192b31",
    "#54646b",
    "#b6411c",
    "#006961",
    "#faf9f4",
    "#cad0cd",
)
fig = plt.figure(figsize=(12.4, 7.45), facecolor=paper)


def txt(x, y, s, size=11, c=ink, weight="normal", align="left", family="DejaVu Sans"):
    fig.text(
        x,
        y,
        s,
        fontsize=size,
        color=c,
        weight=weight,
        ha=align,
        fontfamily=family,
        parse_math=False,
    )


def rule(y, start=0.05, end=0.95):
    fig.add_artist(
        Line2D([start, end], [y, y], color=line, lw=0.9, transform=fig.transFigure)
    )


def rect(x, y, w, h, col):
    fig.add_artist(
        Rectangle((x, y), w, h, fc=col, ec="none", transform=fig.transFigure)
    )


txt(
    0.05,
    0.941,
    "KYLE KAPLAN     /     MFAMS                                     HENRY HUB     •     12 JANUARY 2024",
    10,
    blue,
    "bold",
)
rule(0.917)
txt(0.05, 0.842, "How much colder did the forecast get?", 26, family="DejaVu Serif")
txt(
    0.05,
    0.787,
    "The next six days gained 21.5 heating degree days. Only one third of that increase came from revised temperatures.",
    12,
)
rule(0.75)
txt(0.05, 0.692, "Forecast run", 11, gray, "bold")
for j in range(7):
    a = 0.255 + j * 0.1
    txt(a, 0.692, f"Jan {12+j}", 11, gray, "bold", "center")
    for i in [0, 1]:
        b = 0.606 - i * 0.079
        h = j + 1 - i
        color = "#f1decf" if j in (0, 6) else "#deede9"
        if h >= 1:
            v = x.loc[f"2024-01-{11+i}", h]
            rect(a - 0.047, b - 0.022, 0.094, 0.072, color)
            txt(a, b, f"{v:.1f}", 13, red if j in (0, 6) else blue, "bold", "center")
        else:
            txt(a, b, "out", 11, gray, "normal", "center")
for i in [0, 1]:
    txt(0.05, 0.606 - i * 0.079, f"Jan {11+i}   00 UTC", 12, ink, "bold")
txt(0.05, 0.457, "Six-day totals", 11, gray, "bold")
txt(
    0.21,
    0.457,
    "Jan 11 run includes Jan 12–17. Jan 12 run includes Jan 13–18. The top-right cell is the old day 7.",
    10,
    gray,
)
w = 0.9 * u["update"] / u["rolling"]
rect(0.05, 0.362, w, 0.058, blue)
rect(0.05 + w, 0.362, 0.9 - w, 0.058, red)
txt(0.062, 0.381, f"+{u['update']:.2f}   Revised forecast", 12, "white", "bold")
txt(
    0.065 + w,
    0.381,
    f"+{u.calendar:.2f}   Replacing Jan 12 with Jan 18 in the old forecast",
    12,
    "white",
    "bold",
)
txt(0.05, 0.30, "What prices did that Friday", 14, ink, "bold")
for i, (key, title) in enumerate(
    [("spot", "Henry Hub spot"), ("front", "February futures")]
):
    a = 0.05 + i * 0.47
    p, q = e[key].iloc[-2:]
    rule(0.277, a, a + 0.43)
    txt(a, 0.224, title, 12, gray, "bold")
    txt(a, 0.162, f"${p:.3f}  →  ${q:.3f}", 17)
    txt(a + 0.425, 0.162, f"{100*(q/p-1):+.2f}%", 18, ink, "bold", "right")
rule(0.119)
txt(
    0.05,
    0.078,
    "Forecast cells show mean °F-days across Chicago O’Hare, New York LaGuardia and Boston Logan. Prices in dollars per MMBtu.",
    10,
    gray,
)
txt(
    0.05,
    0.04,
    "NOAA GFS extended MOS via Iowa Environmental Mesonet    /    FRED DHHNGSP    /    EIA NYMEX Contract 1    /    Rounded display",
    9,
    gray,
)
fig.savefig(OUT / "forecast.png", dpi=170)
