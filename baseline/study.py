"""Run from the frozen inputs. No network or API keys required."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy.stats import skew, kurtosis
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
LAGS = [f'd{i}' for i in range(1,8)]
SPECS = {'mean':[], 'rolling':['trail'], 'seasonal':['d1'],
         'winter':['d1','djf','interaction'], 'AR':['prev'],
         'AR_weather':['prev','d1'], 'distributed':LAGS,
         'AR_distributed':['prev']+LAGS}


def load(name):
    return pd.read_csv(ROOT/'inputs'/name, index_col=0, parse_dates=True)


def panel():
    t = load('temperature.csv')
    q = load('prices.csv')
    if (not t.index.equals(pd.date_range('1991-01-01','2025-12-31'))
            or t.isna().any().any() or not q.index.equals(pd.bdate_range('2021','2025-12-31'))
            or not q.fred.equals(q.eia) or (q.fred.dropna() <= 0).any()):
        raise ValueError('Check frozen source files')
    h = (18.33-t).clip(lower=0).mean(axis=1)
    past, h = h.loc[:'2020'], h.loc['2021':]
    normals = past.groupby(past.index.strftime('%m-%d')).mean()
    normals['02-29'] = (normals['02-28']+normals['03-01'])/2
    w = h.to_frame('hdd')
    w['normal'] = h.index.strftime('%m-%d').map(normals)
    w['seasonal'] = h-w.normal
    w['trail'] = h-h.shift().rolling(30).mean()
    p = q.fred.dropna()
    a = pd.DataFrame({'price':p, 'prior':p.shift(), 'gap':p.index.to_series().diff().dt.days,
                      'simple':p.pct_change(fill_method=None), 'log':np.log(p).diff()})
    a['trail'] = w.trail.shift()
    for i, key in enumerate(LAGS,1):
        a[key] = w.seasonal.shift(i)
    a['djf'] = a.index.month.isin([12,1,2]).astype(float)
    a['interaction'] = a.djf*a.d1
    return a.dropna(), w


def design(d, cols):
    return d[cols].assign(intercept=1.0)


def fit(d, y, cols, bandwidth=5):
    return sm.OLS(d[y], design(d,cols)).fit(cov_type='HAC', cov_kwds={'maxlags':bandwidth})


def evaluate(a):
    n = int(.8*len(a))
    scores, params, checks, scans = [], [], [], []
    preds = pd.DataFrame(index=a.index[n:])
    for y in ['simple','log']:
        d = a.assign(prev=a[y].shift())
        tr, te = d.iloc[:n].copy(), d.iloc[n:]
        # The first row has a valid preceding price change before the rolling warm-up.
        p = load('prices.csv').fred.dropna()
        prior = p.pct_change(fill_method=None) if y=='simple' else np.log(p).diff()
        tr.loc[tr.index[0],'prev'] = prior.shift().loc[tr.index[0]]
        preds[y] = te[y]
        for name, cols in SPECS.items():
            m = fit(tr,y,cols)
            pred = m.predict(design(te,cols))
            preds[y+'_'+name] = pred
            err = te[y]-pred
            joint = float(m.wald_test(', '.join(k+'=0' for k in LAGS), scalar=True).pvalue) if 'distributed' in name else np.nan
            scores.append(dict(target=y,model=name,r2=m.rsquared,joint_lag_p=joint,
                               corr=pred.corr(te[y]) if cols else np.nan,
                               rmse=np.sqrt((err**2).mean()),mae=err.abs().mean(),
                               skill_zero=1-(err**2).sum()/(te[y]**2).sum(),
                               skill_mean=1-(err**2).sum()/((te[y]-tr[y].mean())**2).sum()))
            for key,b in m.params.items():
                params.append([y,name,key,b,m.bse[key],m.pvalues[key],*m.conf_int().loc[key]])
            if name=='rolling' and y=='simple':
                print(n,len(te),tr.index[[0,-1]],te.index[0],skew(m.resid),kurtosis(m.resid,fisher=False))
                print('largest residual SSE share',m.resid.pow(2).max()/m.ssr)
                tr['resid'] = m.resid
                tr['cook'] = m.get_influence().cooks_distance[0]
                tr.loc[tr.simple.abs().nlargest(20).index].to_csv(OUT/'extremes.csv')
        for key in LAGS:
            m = fit(tr,y,[key])
            scans.append([y,key,m.params[key],m.pvalues[key],*m.conf_int().loc[key]])
        feb = tr.index.to_series().between('2021-02-11','2021-02-22')
        jan = tr.index.to_series().between('2024-01-12','2024-01-17')
        for key in ['trail','d1']:
            for label, sample in [('full',tr),('omit_Feb21',tr[~feb]),('omit_Jan24',tr[~jan]),
                                  ('omit_both',tr[~(feb|jan)]),('one_day',tr[tr.gap==1])]:
                for bw in [5,10,20]:
                    m = fit(sample,y,[key],bw)
                    checks.append([y,key,label,len(sample),bw,m.params[key],m.pvalues[key],
                                   skew(m.resid),kurtosis(m.resid,fisher=False)])
    scores = pd.DataFrame(scores)
    scan = pd.DataFrame(scans,columns='target lag beta p low high'.split())
    scan['holm14'] = multipletests(scan.p,method='holm')[1]
    scores.to_csv(OUT/'scores.csv',index=False)
    scan.to_csv(OUT/'lags.csv',index=False)
    preds.to_csv(OUT/'predictions.csv')
    pd.DataFrame(params,columns='target model term beta se p low high'.split()).to_csv(OUT/'coefficients.csv',index=False)
    pd.DataFrame(checks,columns='target term sample n bandwidth beta p skew pearson_kurtosis'.split()).to_csv(OUT/'sensitivity.csv',index=False)
    return scores, scan


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    a,w = panel()
    scores,scan = evaluate(a)
    print(scores.round(5).to_string(index=False))
    print(scan.round(5).to_string(index=False))
