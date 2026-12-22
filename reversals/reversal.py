"""Attribute the weather slope and test incremental prediction year by year."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
BASE = ['last_change','premium']
CLOCKS = ['before','yesterday']
BANDS = ['ordinary','elevated']


def inputs():
    def read(name):
        return pd.read_csv(ROOT/'inputs'/name,index_col=0,parse_dates=True)
    p = read('gas.csv').DHHNGSP
    t = read('era5.csv')
    if (not p.index.is_unique or not p.index.is_monotonic_increasing or
            not p.gt(0).all() or p.index.to_series().diff().dt.days.max()>5 or
            not t.index.equals(pd.date_range('1978','2025-12-31')) or t.isna().any().any()):
        raise ValueError('Invalid date coverage or values')
    hdd = (18.33-t).clip(lower=0).mean(axis=1)
    history = hdd.loc[:'2007']
    normal = history.groupby(history.index.strftime('%m-%d')).mean()
    normal['02-29'] = (normal['02-28']+normal['03-01'])/2
    return p,hdd-hdd.index.strftime('%m-%d').map(normal)


def panel(p,w):
    # Each row is indexed by the END quote. Median excludes both endpoints.
    start = p.index.to_series().shift()
    premium = np.log(p.shift()/p.shift(2).rolling(20).median())
    r = np.log(p).diff()
    d = pd.DataFrame(dict(start=start,opening=p.shift(),closing=p,r=r,
                          last_change=r.shift(),premium=premium,
                          before=(start-pd.Timedelta(days=1)).map(w),
                          yesterday=w.shift().reindex(p.index)))
    return d.iloc[21:].copy()


def fit(d,cols):
    return sm.OLS(d.r,d[cols].assign(const=1.),missing='raise').fit(
        cov_type='HAC',cov_kwds={'maxlags':5})


def contributions(d,key):
    # Exact contributions to the pooled simple OLS slope with an intercept.
    x = d[key]-d[key].mean()
    return x*(d.r-d.r.mean())/x.pow(2).sum()


def attribute(d):
    rows = []
    for period,z in [('all',d),('early',d.loc[:'2020']),('recent',d.loc['2021':])]:
        for key in CLOCKS:
            c = contributions(z,key)
            for threshold in (1.25,1.5,2.0):
                flag = z.premium>=np.log(threshold)
                for name,mask in zip(BANDS,[~flag,flag]):
                    s = z[mask]
                    m = fit(s,[key])
                    rows.append(dict(period=period,clock=key,threshold=threshold,state=name,
                                     n=len(s),mean_log_change=s.r.mean(),slope=m.params[key],
                                     contribution=c[mask].sum(),pooled=c.sum()))
    return pd.DataFrame(rows)


def annual(d):
    parts = []
    for year in range(2013,2026):
        train = d[d.index.year<year]
        test = d[d.index.year==year]
        out = test.copy()
        for name,cols in [('price',BASE),('ar',['last_change']),
                          ('ar_before',['last_change','before']),
                          ('price_before',BASE+['before']),('price_yesterday',BASE+['yesterday'])]:
            out['pred_'+name] = fit(train,cols).predict(test[cols].assign(const=1.))
        parts.append(out)
    return pd.concat(parts)


def compare(o):
    rows = []
    for base,new in [('ar','ar_before'),('price','price_before'),('price','price_yesterday')]:
        b = o.r-o['pred_'+base]
        e = o.r-o['pred_'+new]
        gain = b*b-e*e
        o['gain_'+new] = gain
        for year,z in [('all',o),*list(o.groupby(o.index.year))]:
            i = z.index
            rows.append(dict(year=year,model=new,n=len(z),sse_base=b[i].pow(2).sum(),
                             gain=gain[i].sum(),mse_gain=gain[i].sum()/b[i].pow(2).sum(),
                             mae_gain=1-e[i].abs().sum()/b[i].abs().sum()))
    return pd.DataFrame(rows)


def uncertainty(scores):
    # Resample matched annual totals, preserving within-year loss dependence.
    rng = np.random.default_rng(395)
    rows = []
    for model,z in scores[scores.year!='all'].groupby('model'):
        g,b = z.gain.to_numpy(),z.sse_base.to_numpy()
        pick = rng.integers(0,len(z),size=(20000,len(z)))
        boot = g[pick].sum(axis=1)/b[pick].sum(axis=1)
        loo = (g.sum()-g)/(b.sum()-b)
        rows.append(dict(model=model,wins=(g>0).sum(),low=np.quantile(boot,.025),
                         high=np.quantile(boot,.975),omit_min=loo.min(),omit_max=loo.max()))
    return pd.DataFrame(rows)


def run():
    OUT.mkdir(exist_ok=True)
    d = panel(*inputs())
    if d.isna().any().any():
        raise ValueError('Missing analysis inputs')
    a = attribute(d)
    o = annual(d)
    scores = compare(o)
    estimates = []
    for k in CLOCKS:
        for cols in [[],BASE]:
            m = fit(d,cols+[k])
            estimates.append([k,bool(cols),m.params[k],m.pvalues[k],*m.conf_int().loc[k]])
    pd.DataFrame(estimates,columns=['clock','controls','beta','p','lo','hi']).to_csv(OUT/'slopes.csv',index=False)
    for name,frame in [('attribution',a),('annual',scores),('uncertainty',uncertainty(scores))]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    o.to_csv(OUT/'predictions.csv',float_format='%.10g')
    for k in CLOCKS:
        d['contribution_'+k] = contributions(d,k)
    d.loc[d.premium>=np.log(1.5)].to_csv(OUT/'elevated.csv')
    print(len(d),len(o))
    print(a[a.threshold==1.5].round(6).to_string(index=False))
    print(scores[scores.year=='all'].round(6).to_string(index=False))
    print(uncertainty(scores).round(6).to_string(index=False))


if __name__=='__main__':
    run()
