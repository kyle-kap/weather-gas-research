"""Render the repository exhibit from the frozen event ledger."""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from reversal import OUT

ink, slate, rust, teal, rule = '#172d36','#536872','#b44020','#00746f','#cbd3d0'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'font.size':11})
fig = plt.figure(figsize=(13,7.3),facecolor='#fcfbf7')
def text(x,y,s,size=11,color=ink,**kw):
    fig.text(x,y,s,fontsize=size,color=color,**kw)
def line(x1,x2,y,color=rule,lw=1):
    fig.add_artist(Line2D([x1,x2],[y,y],color=color,lw=lw,transform=fig.transFigure))

text(.05,.935,'MFAMS     /     ENERGY MARKETS                                     HENRY HUB     •     2008–2025',10,teal,weight='bold')
line(.05,.95,.91,ink)
text(.05,.835,'When the cold arrives after the price spike',25,family='DejaVu Serif')
text(.05,.78,'Twelve downward crossings account for 41% of the negative weather slope. Moving the weather date earlier cuts their share to 10%.',11,slate)
line(.05,.95,.745)
text(.05,.686,'One holiday weekend',15,weight='bold')
text(.05,.644,'Henry Hub spot price, dollars per MMBtu',10,slate)
text(.515,.686,'Where the slope comes from',15,weight='bold')
text(.515,.644,'Contribution in basis points of log change per extra °C-day',10,slate)
ev = pd.read_csv(OUT/'events.csv',index_col='date')
v = ev.loc['2024-01-16']
ax = fig.add_axes([.055,.335,.385,.265],facecolor='none')
ax.set(xlim=(-.3,5.45),ylim=(0,17))
ax.axvspan(1,5,color='#ebeae3')
ax.plot([0,1,5],[ev.loc['2024-01-12','opening'],v.opening,v.closing],lw=1.8,color=ink,marker='o',ms=7)
for x,y in zip([0,1,5],[3.15,v.opening,v.closing]):
    ax.text(x,y+1.25,f'${y:.2f}',ha='center',weight='bold',bbox=dict(facecolor='#fcfbf7',edgecolor='none',pad=1.5))
ax.text(3.07,1.4,'No intervening quote',ha='center',color=slate,fontsize=9)
ax.set_xticks([0,1,4,5],['Jan 11','12','15','16'])
ax.set_yticks([])
ax.tick_params(axis='x',length=0,pad=7)
for spine in ax.spines.values(): spine.set_visible(False)
ax.spines['bottom'].set_visible(True)
ax.spines['bottom'].set_color(rule)
text(.05,.228,f'Jan 11    {v.before:+.2f} HDD',11,teal,weight='bold')
text(.263,.228,f'Jan 15    {v.yesterday:+.2f} HDD',11,rust,weight='bold')
text(.05,.186,'The anomaly changed sign between the two weather dates.',10,slate)
legs = pd.read_csv(OUT/'legs.csv').query('threshold==1.5')
for pos,lab,col in [(.515,'Day before end quote',rust),(.738,'Day before start quote',teal)]:
    text(pos,.58,'●  '+lab,10,col,weight='bold')
for i,(name,desc) in enumerate([('entry','Crossed up'),('stay','Stayed high'),('exit','Crossed down'),('other','Stayed below'),('all','Total slope')]):
    y=.505-i*.077
    z=legs if name=='all' else legs[legs.leg==name]
    vals=z.groupby('clock').beta.sum()*1e4
    text(.515,y,desc,11,weight='bold' if name in ['exit','all'] else 'normal')
    text(.67,y,f"{z[z.clock=='before'].n.sum():,}",10,slate,ha='right')
    for j,(key,col) in enumerate([('yesterday',rust),('before',teal)]):
        x=.862
        ypos=y+.015-.027*j
        fig.add_artist(Line2D([x,x+vals[key]*.011],[ypos,ypos],color=col,lw=5,solid_capstyle='butt',transform=fig.transFigure))
        text(.95,ypos-.006,f'{vals[key]:+.2f}',10,col,ha='right',weight='bold')
    if i==3: line(.515,.95,y-.034)
fig.add_artist(Line2D([.862,.862],[.17,.548],color=ink,lw=.65,transform=fig.transFigure))
line(.05,.95,.14)
text(.05,.091,'High means at least 1.5 times the median of the 20 quotes preceding the start quote. Both endpoints use the same threshold.',10,slate)
text(.05,.05,'Kyle Kaplan    /    FRED DHHNGSP, ERA5 via Open-Meteo    /    4,503 intervals    /    Contributions use full-sample means.',9,slate)
fig.savefig(OUT/'reversals.png',dpi=170)
