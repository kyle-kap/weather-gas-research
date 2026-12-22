"""Expanding annual tests and paired holdout loss comparisons."""
import numpy as np
import pandas as pd
from study import panel, fit, design, SPECS, OUT


def compare(pred, y, window, pairs=(('mean','seasonal'), ('AR','AR_weather'))):
    rows = []
    for base, new in pairs:
        b = pred[y]-pred[y+'_'+base]
        v = pred[y]-pred[y+'_'+new]
        gain = b**2-v**2
        peak = gain.idxmax()
        reduced = gain.drop(peak)
        # Descriptive paired HAC intervals, without model-selection adjustment.
        model = fit(gain.to_frame('gain'),'gain',[])
        lo,hi = model.conf_int().iloc[0]
        rows.append(dict(window=window,target=y,baseline=base,model=new,n=len(v),
                         mse_reduction=gain.sum()/b.pow(2).sum(),
                         mae_reduction=1-v.abs().sum()/b.abs().sum(),
                         mse_difference=gain.mean(),low=lo,high=hi,
                         most_helpful=peak.date(),
                         excluding_best=reduced.sum()/b.drop(peak).pow(2).sum()))
    return rows


def run():
    a,_ = panel()
    pred = pd.read_csv(OUT/'predictions.csv',index_col=0,parse_dates=True)
    rows = []
    for y in ['simple','log']:
        rows.extend(compare(pred,y,'original'))
        samples = []
        d = a.assign(prev=a[y].shift()).dropna()
        for year in [2023,2024,2025]:
            train = d[d.index.year<year]
            test = d[d.index.year==year]
            forecasts = test[[y]].copy()
            for name in ['mean','seasonal','AR','AR_weather']:
                cols = SPECS[name]
                forecasts[y+'_'+name] = fit(train,y,cols).predict(design(test,cols))
            samples.append(forecasts)
            rows.extend(compare(forecasts,y,str(year)))
        rows.extend(compare(pd.concat(samples),y,'pooled'))
    pd.DataFrame(rows).to_csv(OUT/'validation.csv',index=False)


if __name__=='__main__':
    run()
