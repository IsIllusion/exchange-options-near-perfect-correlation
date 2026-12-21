"""Draw print-resolution monochrome figures from the saved numerical results."""
import csv
from math import exp
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from verify import ROOT, OUT, at_money
FIG=ROOT/'figures'
FIG.mkdir(exist_ok=True)
plt.rcParams.update({
    'font.family':'DejaVu Serif', 'font.size':9, 'mathtext.fontset':'stix',
    'text.color':'black', 'axes.labelcolor':'black', 'xtick.color':'black',
    'ytick.color':'black', 'axes.edgecolor':'black', 'axes.linewidth':.65,
    'axes.spines.top':False, 'axes.spines.right':False, 'axes.axisbelow':True,
    'legend.frameon':False, 'legend.fontsize':8, 'lines.color':'black',
    'axes.prop_cycle':matplotlib.cycler(color=['black']),
    'figure.facecolor':'white', 'axes.facecolor':'white'})
def load(name):
    with (OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def vals(rows,key):
    return np.array([float(r[key]) for r in rows])
def canvas(names, h=2.55):
    fig,axes=plt.subplots(1,len(names),figsize=(7.14,h),layout='constrained')
    for ax,lab in zip(axes,names):
        ax.set_title(lab,loc='left',fontsize=9.6,fontweight='bold',pad=9)
        ax.tick_params(length=2.8)
        ax.grid(axis='y',color='0.84',lw=.5)
    return fig,axes
def save(fig,name):
    fig.savefig(FIG/(name+'.png'),dpi=350,facecolor='white',pad_inches=.02)
    plt.close(fig)
fig,(ax,bx)=canvas(['A   The limiting price curve','B   Grid alignment at the boundary'],2.66)
z=np.linspace(0,1.6,321)
ax.plot(z,[at_money(.5,u) for u in z],lw=1.45,color='black',label='Limit')
pts=[r for r in load('local') if int(r['n'])==64]
ax.scatter(vals(pts,'z'),vals(pts,'ratio'),s=17,edgecolors='black',facecolor='white',
           lw=1.25,zorder=5,label='64 steps')
ax.axhline(1,ls='--',lw=1,color='0.35')
ax.set(xlabel='Standardised strike  $z$',ylabel='Tree / Gaussian price',xlim=(-.03,1.63),
       ylim=(.65,1.38),xticks=[0,.4,.8,1.2,1.6])
ax.annotate('0.525',(.525,1),(.18,1.14),arrowprops=dict(arrowstyle='-',color='black',lw=.7))
ax.legend(loc='lower right',ncol=1,handlelength=1.5)
phase=load('phase')
for shift,fill,line,marker in zip([0,.25,.5,.75],['black','white','black','white'],['-','--','-.',':'],['o','s','D','^']):
    a=[r for r in phase if float(r['phase'])==shift]
    bx.plot(np.log2(vals(a,'n')),vals(a,'ratio'),ls=line,marker=marker,color='black',
            lw=1.15,ms=4.1,mfc=fill,mew=.9,label=f'{shift:g}')
bx.axhline(exp(1/3),ls='--',lw=1,color='0.35')
bx.set(xlabel='Steps  $n$',ylabel='Tree / Gaussian price',
       xticks=[12,16,18],xticklabels=['4,096','65,536','262,144'],xlim=(11.65,18.7),ylim=(1.30,1.412))
bx.text(12,1.398,'Limit  1.3956',fontsize=8)
bx.legend(ncol=2,loc='lower right',handlelength=2.2,columnspacing=1.1)
save(fig,'local')
fig,(ax,bx)=canvas(['A   Three rates of decay for $q$','B   Same covariance, different trees'],2.73)
allrows=load('tails')
for key,name,line,mark,fill in zip(['inside','edge','outside'],
   [r'$q=n^{-1/4}$',r'$q=(8n)^{-1/3}$',r'$q=n^{-2/5}$'],['--','-.','-'],['o','s','D'],['white','white','black']):
    a=[r for r in allrows if r['case']==key]
    x=np.log2(vals(a,'n'))
    y=vals(a,'log_ratio')
    ax.plot(x,y,label=name,lw=1.3,color='black',ls=line,ms=4.3,marker=mark,mfc=fill)
    if key=='outside':
        bx.plot(x,y,label='Coupled signs',lw=1.3,color='black',marker=mark,ms=4)
        bx.plot(x,vals(a,'log_rot_ratio'),label='Rotated factors',color='black',marker='o',mfc='white',ms=4.4,lw=1.3,ls='--')
ax.axhline(1/3,color='0.35',lw=.9,ls=':')
for a in ax,bx:
    a.axhline(0,color='0.35',lw=.7,ls='--')
    a.set(xlabel=r'$\log_2 n$',ylabel='Log price ratio',xticks=x,xlim=(7.5,18.5),ylim=(-.065,.54))
    a.legend(loc='upper left',handlelength=2.7)
bx.text(13.2,.095,r'$q=n^{-2/5}$',color='black')
save(fig,'wing')

fig,(ax,bx)=canvas(['A   At the money','B   Fixed log strike of 0.01'],2.68)
rows=load('fx_prices')
for a,label in [(ax,'ATM'),(bx,'100_log_bp')]:
    for src,fill,mark,line in zip(['ECB_HKD','H10_HKD','ECB_GBP'],['black','white','white'],['o','s','^'],['-','--',':']):
        part=[r for r in rows if r['sample']==src and int(r['n'])==256 and r['label']==label]
        a.plot(vals(part,'year'),vals(part,'ratio'),color='black',lw=1.15,ms=3.7,mfc=fill,ls=line,
               label=src.replace('_',' · ').replace('H10','H.10'),marker=mark)
    a.set(xlabel='Calibration year',xticks=[2010,2013,2016,2019,2022,2025],
          xlim=(2009.5,2025.5),ylabel='Tree / Gaussian price')
    a.xaxis.set_major_formatter(ScalarFormatter(useOffset=False))
ax.set_ylim(.18,1.08)
ax.legend(ncol=1,loc='lower right',handlelength=2.5)
bx.set_yscale('log')
bx.set_yticks([1,10,100,1000,10000],['1','10','100','1,000','10,000'])
bx.set_ylim(.65,35000)
bx.annotate('2015',(2015,11550),(2017,8500),fontsize=8,
            arrowprops=dict(arrowstyle='-',color='black',lw=.7))
save(fig,'fx')
