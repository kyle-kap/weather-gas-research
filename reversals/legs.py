"""Ex post interval labels are used only for accounting, never in the fit."""
import numpy as np
import pandas as pd
from reversal import inputs,panel,contributions,OUT,CLOCKS


def classify(d,threshold=1.5):
    # Hold the same reference fixed at both ends of an interval.
    high = d.premium>=np.log(threshold)
    ends_high = d.premium+d.r>=np.log(threshold)
    return pd.Series(np.select([high & ~ends_high,high,ends_high],
                               ['exit','stay','entry'],default='other'),index=d.index)


def legs(d):
    out = []
    for k in CLOCKS:
        c = contributions(d,k)
        for th in [1.25,1.5,2]:
            for state,z in d.groupby(classify(d,th)):
                x = c.loc[z.index]
                out.append(dict(clock=k,threshold=th,leg=state,n=len(z),beta=x.sum(),
                                share=x.sum()/c.sum(),largest=x.abs().idxmax().date()))
    return pd.DataFrame(out)


if __name__=='__main__':
    d = panel(*inputs())
    table = legs(d)
    table.to_csv(OUT/'legs.csv',index=False)
    print(table[table.threshold==1.5])
    d['leg'] = classify(d)
    for k in CLOCKS:
        d['bp_'+k] = contributions(d,k)*10000
    d[d.leg!='other'].to_csv(OUT/'events.csv')
    print(d.loc[d.bp_yesterday.abs().nlargest(8).index].round(3).to_string())
