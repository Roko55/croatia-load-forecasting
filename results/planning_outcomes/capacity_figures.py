from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import csv,statistics as st
w=Path(__file__).parent.resolve()
r=w
out=w/'figures';out.mkdir(exist_ok=True);W=167*72/25.4
ink='#20272B';muted='#414B51';blue='#245A79';rust='#AE5128';pale='#E9F2F6';line='#C7D6DC'
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':8.6,'text.color':ink,'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':ink,'pdf.fonttype':42,'svg.fonttype':'none'})
def read(file):
 with file.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def new(h):
 global a,fig,H
 H=h;fig=plt.figure(figsize=(W/72,h/72))
 a=fig.add_axes([0,0,1,1]);a.set(xlim=(0,W),ylim=(h,0));a.axis('off')
def tx(x,y,t,z=9,b=False,align='left',c=ink):a.text(x,y,t,fontsize=z,ha=align,va='center',color=c,weight='bold' if b else 'normal',linespacing=1.27)
def box(x,y,w,h,c):a.add_patch(Rectangle((x,y),w,h,fc=c,ec='none'))
def arrow(x,u,y):a.annotate('',(u,y),(x,y),arrowprops=dict(arrowstyle='-|>',lw=1,color=muted,shrinkA=0,shrinkB=0))
def save(n):
 for ext in ['png','svg','pdf']:fig.savefig(out/f'Fig{n}.{ext}',dpi=600)
 plt.close(fig)
def axes(x,y,ww,h):
 ax=fig.add_axes([x/W,1-(y+h)/H,ww/W,h/H]);ax.spines[:].set_visible(False);ax.grid(axis='y',color=line,lw=.55);ax.set_axisbelow(True);ax.tick_params(length=0,pad=4,labelsize=8.5)
 return ax
cal='Calendar baseline';years=list(range(2030,2051,5))
d={(t['Workflow'],int(t['Year'])):float(t['Physical exports (TWh)']) for t in read(r/'planning_trade.csv') if t['Scenario']=='necp'}
models=sorted(set(m for m,y in d))
assert len(d)==60 and len(models)==12
new(160)
cap={(z['case'],int(z['year']),z['model']):z for z in read(r/'capacity.csv')}
assert len(cap)==120

for x,label,c in [(4,'With NECP ceilings',blue),(129,'Without ceilings (median of 12 models)',rust)]:
 box(x,8,10,7,c);tx(x+15,11.5,label,9.3)
fields=['solar_installed_MW','wind_installed_MW','battery_in_service_MW_AC']
for j,(title,step) in enumerate(zip(['Solar (GW)','Wind (GW)','New batteries in use (MW)'],[4,2,100])):
 x=20+j*158
 tx(x,35,title,9.3,True)
 ax=axes(x+4,47,125,82)
 for case,dx,c in [('necp',-.17,blue),('uncapped',.17,rust)]:
  v=[st.median(float(cap[case,y,m][fields[j]]) for m in models)/(1000 if j<2 else 1) for y in years]
  ax.bar([i+dx for i in range(5)],v,.31,color=c)
 ax.set_xticks(range(5),years,fontsize=8)
 ax.set_xlim(-.52,4.52);ax.set_yticks(range(0,(5 if j==1 else 4)*step,step));ax.set_ylim(0,[12,8,300][j])
tx(W/2,155,'Planning year',8.6,False,'center')
save(4)
new(228)
detail=[]
pct={}
for j,title in enumerate(['Solar','Wind']):
 v={m:float(cap['uncapped',2050,m][fields[j]]) for m in models}
 base=v[cal]
 pct[title]={m:100*(q/base-1) for m,q in v.items()}
 for m in models:detail.append(dict(technology=title,model=m,capacity_MW=v[m],difference_pct=pct[title][m]))
ranked=sorted((m for m in models if m!=cal),key=lambda m:-pct['Solar'][m])
tx(3,10,'Capacity in 2050 relative to the calendar model (%)',10,True)
for j,title in enumerate(['Solar','Wind']):
 x=100+190*j
 tx(x+84,31,title,9.5,True,'center')
 ax=axes(x,41,166,161)
 ax.set(xlim=(-3.42,1.24),ylim=(10.5,-.5),yticks=range(11),yticklabels=ranked if j==0 else ['']*11)
 ax.set_xticks([-3,-2,-1,0,1],['−3','−2','−1','0','+1'])
 ax.tick_params(axis='y',pad=8,labelsize=9)
 ax.grid(False)
 for y in range(11):ax.axhline(y,color='#DCE5E9',lw=.55,zorder=0)
 ax.axvline(0,color=ink,lw=.85,zorder=1)
 for y,m in enumerate(ranked):
  q=pct[title][m]
  ax.plot([0,q],[y,y],color=blue,lw=1.6,zorder=2)
  ax.scatter(q,y,s=23,facecolors=blue,edgecolors='white',linewidths=.5,zorder=3)
with (out/'Fig5_data.csv').open('w',newline='') as f:
 wr=csv.DictWriter(f,detail[0]);wr.writeheader();wr.writerows(detail)
save(5)
