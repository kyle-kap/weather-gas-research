import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from study import panel, OUT

navy, green, red = '#153453','#08786e','#bb452d'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#bdc8ce','text.color':navy,
                     'xtick.color':navy,'ytick.color':navy,'axes.labelcolor':navy})
a,w = panel()
fig, axes = plt.subplots(2,2,figsize=(12,8))
fig.subplots_adjust(top=.84,bottom=.11,left=.08,right=.97,wspace=.26,hspace=.52)
fig.text(.08,.934,'Can yesterday’s heating demand predict Henry Hub price changes?',fontsize=18,weight='bold')
fig.text(.08,.89,'Chicago, New York and Boston   /   Daily spot quotes, 2021–25   /   Historical weather proxy',fontsize=11)
ax,b,c,d = axes.flat
for axis in axes.flat:
    axis.grid(axis='y',alpha=.22)
    axis.set_axisbelow(True)
ax.plot(a.index,a.price,color=navy,lw=1.1)
for date,label in [('2021-02-17','Feb 2021  ·  $23.86'),('2024-01-12','Jan 2024  ·  $13.20')]:
    value = a.price.loc[date]
    ax.scatter(pd.Timestamp(date),value,color=red,zorder=3)
    ax.annotate(label,(pd.Timestamp(date),value),xytext=(8,-1),textcoords='offset points',color=red)
ax.set(ylabel='Dollars per MMBtu',ylim=(0,27))
s = w.loc['2024']
b.plot(s.index,s.hdd,color='#86a6bf',lw=1,label='Observed proxy')
b.plot(s.index,s.normal,color=green,lw=1.6,label='1991–2020 mean')
b.set(ylabel='Heating degree days (°C-days)')
import matplotlib.dates as mdates
b.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
b.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
b.legend(frameon=False,loc='upper center',fontsize=9)
lags = pd.read_csv(OUT/'lags.csv').query("target=='log'")
c.axhline(0,color=navy,lw=1)
c.errorbar(range(1,8),100*lags.beta,yerr=100*(lags.high-lags.beta),fmt='o',color=green,capsize=5)
c.set(xlabel='Weather lag in calendar days',ylabel='100 × log slope per °C-day',xlim=(.4,7.6))
v = pd.read_csv(OUT/'validation.csv').query("target=='log' and baseline=='AR'").iloc[1:]
d.bar(v.window,v.mse_reduction,color=[green if x>0 else red for x in v.mse_reduction],width=.59)
d.axhline(0,color=navy,lw=.8)
d.yaxis.set_major_formatter(PercentFormatter(1,1))
d.set(ylabel='Reduction in mean squared error',xlabel='Evaluation year  ·  log changes')
for axis,title in zip(axes.flat,['01   Two spikes dominate the price history','02   Heating demand relative to the season',
                                '03   Each 95% HAC interval includes zero','04   Weather adds little to the AR(1) model']):
    axis.set_title(title,loc='left',pad=12,fontsize=12,weight='bold')
fig.text(.08,.025,'03   Separate training regressions, pointwise intervals.      04   Annual expanding fits. Positive values favor adding prior-day weather.',fontsize=9)
fig.savefig(OUT/'evidence.png',dpi=180)
