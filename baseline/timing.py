"""Align weather before the start of each return interval."""
import pandas as pd
from study import panel, load, fit, design, OUT
from validation import compare

a,w = panel()
p = load('prices.csv').fred.dropna()
dates = p.index.to_series().shift().reindex(a.index)-pd.Timedelta(days=1)
assert ((a.index.to_series()-dates).dt.days==a.gap+1).all()
a['early'] = dates.map(w.seasonal)
assert not a.early.isna().any()
rows = []
for y in ['simple','log']:
    train,test = a.iloc[:int(.8*len(a))],a.iloc[int(.8*len(a)):]
    pred = test[[y]].copy()
    pred[y+'_mean'] = train[y].mean()
    for key in ('d1','early'):
        model = fit(train,y,[key])
        pred[y+'_seasonal'] = model.predict(design(test,[key]))
        # Compare only with the training mean, so no prior quote is required as input.
        row = compare(pred,y,'original',pairs=[('mean','seasonal')])[0]
        row.update(model=key,beta=model.params[key],p=model.pvalues[key],
                   corr=pred[y+'_seasonal'].corr(test[y]))
        rows.append(row)
pd.DataFrame(rows).to_csv(OUT/'timing.csv',index=False)
