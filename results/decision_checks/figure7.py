from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import csv,shutil,statistics as st
w=Path(__file__).parent.resolve()

out=w;W=167*72/25.4
ink='#20272B';muted='#414B51';blue='#245A79';rust='#AE5128';pale='#E9F2F6';line='#C7D6DC'
plt.rcParams.update({'font.family':'Arial','font.size':8.6,'text.color':ink,'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':ink,'pdf.fonttype':42,'svg.fonttype':'none'})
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
years=[2030,2035,2040,2045,2050]
new(209)
price=read(w/'Fig7_data.csv')
tx(2,9,'Annual savings without ceilings relative to the NECP plan (%)',9.7,True)
tx(2,30,'a   Import and export prices',9.25,True)
tx(286,30,'b   Export price only',9.25,True)
tx(286,47,'−50% for exports, import price unchanged',8.4)
for j,(lab,col) in enumerate([('−15%','#A7C9D9'),('Reference','#508BA6'),('+15%','#174865')]):
 x=4+j*84
 box(x,43,9,7,col);tx(x+13,47,lab,8.7)
for left,width,keys in [(27,235,['low','base','high']),(310,162,['half'])]:
 ax=axes(left,60,width,111)
 ax.set(xlim=(-.5,4.5),ylim=(-20,60),yticks=range(-20,61,20))
 ax.set_xticks(range(5),years,fontsize=8.5)
 ax.axhline(0,color=muted,lw=.8)
 for j,key in enumerate(keys):
  data=[t for t in price if t['price_case']==key]
  assert [int(t['year']) for t in data]==list(years)
  val=[float(t['savings_pct']) for t in data]
  if key=='half':
   ax.bar(range(5),val,width=.55,color=rust)
   ax.text(2,30,'Higher costs in all five years',ha='center',color=rust,fontsize=8.6)
  else:ax.bar([i+.26*(j-1) for i in range(5)],val,width=.235,color=['#A7C9D9','#508BA6','#174865'][j])
 tx(left+width/2,201,'Planning year',8.6,False,'center')
save(7)
