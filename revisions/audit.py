"""Separate weather news from changes in the dates included in the horizon."""

from study import paths, updates, read, DATA, ROOT, OUT, DAY, estimate
import pandas as pd
import numpy as np


def accounting(f):
    x = paths(f)
    u = updates(f)
    u["rolling"] = u.new.diff()
    u["leaving"] = x[1].shift()
    u["entering"] = x[7].shift()
    u["calendar"] = u.entering - u.leaving
    u = u.dropna().round(8)
    u["opposite"] = u["rolling"] * u["update"] < 0
    u["material"] = (u["rolling"].abs() >= 1) & (u["update"].abs() >= 1)
    return u


def event(f):
    x = paths(f)
    days = pd.date_range("2024-01-09", "2024-01-12")
    window = pd.date_range("2024-01-13", "2024-01-16")
    e = pd.DataFrame(
        {t.strftime("%b%d"): [x.loc[d, (t - d).days] for d in days] for t in window},
        index=days,
    )
    e["fixed_total"] = e.sum(axis=1, min_count=4)
    e["spot"] = read(ROOT.parent / "reversals/inputs/gas.csv").DHHNGSP
    e["front"] = read(DATA / "futures.csv").F1
    return e


def evaluate(z):
    # Fit only to previous calendar years. The opening-date update, same-date
    # update and future negative control are never inputs to either model.
    frames = []
    for y in ["F1", "F1_minus_F4"]:
        for yr in [2022, 2023, 2024]:
            tr, te = z[z.index.year < yr], z[z.index.year == yr]
            X = np.column_stack([np.ones(len(tr)), tr.early])
            b = np.linalg.lstsq(X, tr[y], rcond=None)[0]
            frame = pd.DataFrame(
                dict(
                    market=y,
                    year=yr,
                    actual=te[y],
                    mean=tr[y].mean(),
                    forecast=b[0] + b[1] * te.early,
                ),
                index=te.index,
            )
            frames.append(frame)
    return pd.concat(frames)


def scores(o):
    rows = []
    for y, d in o.groupby("market"):
        for yr, g in [("pool", d), *list(d.groupby("year"))]:
            b, v = g.actual - g["mean"], g.actual - g.forecast
            rows.append(
                [
                    y,
                    yr,
                    len(g),
                    1 - v.pow(2).sum() / b.pow(2).sum(),
                    1 - v.abs().sum() / b.abs().sum(),
                ]
            )
    return pd.DataFrame(rows, columns="market year n mse_gain mae_gain".split())


def run():
    f = read(DATA / "mex.csv")
    u = accounting(f)
    u.to_csv(OUT / "calendar.csv")
    e = event(f)
    e.to_csv(OUT / "january.csv", index_label="run_utc")
    z = read(OUT / "panel.csv")
    from study import market

    available = market(
        updates(f),
        read(DATA / "futures.csv"),
        read(ROOT.parent / "reversals/inputs/gas.csv").DHHNGSP,
        early_only=True,
    )
    o = evaluate(available)
    o.to_csv(OUT / "heldout.csv")
    s = scores(o)
    s.to_csv(OUT / "scores.csv", index=False)
    print(e.round(3), s.round(5), sep="\n")
    for label, g in [("all", u), ("heating", u[u.index.month.isin([11, 12, 1, 2, 3])])]:
        print(
            label,
            len(g),
            g.material.sum(),
            (g.opposite & g.material).sum(),
            g.opposite[g.material].mean(),
            g.calendar.std(),
            g["update"].std(),
        )
    print(u.loc["2024-01-12"])
    print(z.groupby(z.index.year).size())
    print(z.loc["2024-01-12"])
    print(estimate(z.drop(index="2024-01-12"), "spot", "same"))


if __name__ == "__main__":
    run()
