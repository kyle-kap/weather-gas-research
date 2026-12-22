"""Forecast updates, verification, and contemporaneous versus delayed price moves."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from sources import ROOT, DATA, AIRPORTS

OUT = ROOT / "results"
DAY = pd.Timedelta(days=1)
MARKETS = ["F1", "F2", "F3", "F4", "F1_minus_F4", "spot"]


def read(file):
    d = pd.read_csv(file, index_col=0, parse_dates=True)
    if not d.index.is_unique or not d.index.is_monotonic_increasing:
        raise ValueError(file)
    return d


def hdd(t):
    return (65 - t).clip(lower=0).mean(axis=1, skipna=False)


def paths(f):
    """Columns are lead days. Rows are 00 UTC initialization dates."""
    if not f.index.equals(pd.date_range(f.index.min(), f.index.max())):
        raise ValueError("Calendar gaps must be explicit")
    values = {}
    for h in range(1, 8):
        t = pd.DataFrame(
            {s: (f[f"{s}_min{h}"] + f[f"{s}_max{h}"]) / 2 for s in AIRPORTS}
        )
        values[h] = hdd(t)
    return pd.DataFrame(values)


def updates(f):
    x = paths(f)
    # The previous run's day 2 covers today's day 1. Never subtract
    # successive rolling totals with different target dates.
    new = x.loc[:, 1:6].sum(axis=1, min_count=6)
    old = x.loc[:, 2:7].shift(1).sum(axis=1, min_count=6)
    return pd.DataFrame({"old": old, "new": new, "update": new - old})


def skill(u, reference):
    realized = hdd(reference)
    total = pd.concat([realized.shift(-i) for i in range(1, 7)], axis=1).sum(
        axis=1, min_count=6
    )
    z = u.join(total.rename("realized")).dropna()
    rows = []
    for yr, g in [("all", z), *list(z.groupby(z.index.year))]:
        old, new = g.old - g.realized, g.new - g.realized
        rows.append(
            [
                yr,
                len(g),
                old.abs().mean(),
                new.abs().mean(),
                1 - new.abs().sum() / old.abs().sum(),
                1 - (new**2).sum() / (old**2).sum(),
            ]
        )
    return pd.DataFrame(
        rows, columns="year n old_mae new_mae mae_gain mse_gain".split()
    )


def market(u, p, spot, early_only=False):
    # Each endpoint is in the same month and no later than the 20th.
    # Use exact calendar joins for BOTH prices and all forecast clocks.
    i = p.index[(p.index.day >= 2) & (p.index.day <= 20)]
    t = p.join(spot.rename("spot"))
    r = np.log(t.reindex(i)) - np.log(t.reindex(i - DAY).set_axis(i))
    r["F1_minus_F4"] = r.F1 - r.F4
    for k, off in [("early", -2), ("opening", -1), ("same", 0), ("future", 1)]:
        r[k] = u["update"].reindex(i + off * DAY).to_numpy()
    if early_only:
        return r[["F1", "F1_minus_F4", "early"]].dropna()
    return r[MARKETS + ["early", "opening", "same", "future"]].dropna()


def estimate(z, y, x):
    # Coefficient in basis points per 10 Fahrenheit degree days.
    months = z.index.to_period("M").astype("int64")
    X = pd.DataFrame({"constant": 1.0, "change": z[x] / 10})
    m = sm.OLS(10000 * z[y], X).fit(
        cov_type="cluster", cov_kwds={"groups": months}, use_t=True
    )
    return dict(
        n=len(z),
        months=len(set(months)),
        beta=m.params.change,
        lo=m.conf_int().loc["change", 0],
        hi=m.conf_int().loc["change", 1],
        p=m.pvalues.change,
        r2=m.rsquared,
    )


def regression(z):
    rows = []
    for y in MARKETS:
        for x in ["early", "opening", "same", "future"]:
            rows.append(dict(market=y, clock=x, **estimate(z, y, x)))
    table = pd.DataFrame(rows)
    table["holm24"] = multipletests(table.p, method="holm")[1]
    return table


def sensitivity(z):
    rows = []
    for y in ["F1", "F1_minus_F4"]:
        for x in ["same", "early"]:
            slices = [
                ("heating", z[z.index.month.isin([11, 12, 1, 2, 3])]),
                ("days_2_15", z[z.index.day <= 15]),
                ("omit_Jan24", z[z.index.to_period("M") != "2024-01"]),
            ]
            for month in z.index.to_period("M").unique():
                slices.append(
                    ("omit_" + str(month), z[z.index.to_period("M") != month])
                )
            for label, g in slices:
                rows.append(dict(market=y, clock=x, sample=label, **estimate(g, y, x)))
    return pd.DataFrame(rows)


def run():
    OUT.mkdir(exist_ok=True)
    f = read(DATA / "mex.csv")
    ref = read(DATA / "reference.csv")
    p = read(DATA / "futures.csv")
    spot = read(ROOT.parent / "reversals/inputs/gas.csv").DHHNGSP
    u = updates(f)
    z = market(u, p, spot)
    score = skill(u, ref)
    table = regression(z)
    score.to_csv(OUT / "skill.csv", index=False)
    z.to_csv(OUT / "panel.csv", float_format="%.10g")
    u.to_csv(OUT / "updates.csv", float_format="%.10g")
    table.to_csv(OUT / "estimates.csv", index=False)
    sensitivity(z).to_csv(OUT / "checks.csv", index=False)
    print(score.round(4).to_string(index=False))
    print(table.round(4).to_string(index=False))
    print(z.index.min(), z.index.max(), u["update"].count())
    print(u.loc["2024-01-08":"2024-01-16"].round(3))
    print(p.loc["2024-01-10":"2024-01-16"])


if __name__ == "__main__":
    run()
