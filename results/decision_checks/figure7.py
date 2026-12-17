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
new(201)
price=read(w/'Fig7_data.csv')
tx(2,10,'Annual savings without ceilings relative to the NECP plan (%)',9.7,True)
tx(2,30,'Wholesale price',8.9)
ax=axes(26,46,W-32,126)
ax.set(xlim=(-.5,4.5),ylim=(0,60),yticks=range(0,61,10))
ax.set_xticks(range(5),years,fontsize=9)
ax.axhline(0,color=muted,lw=.7)
for j,(key,label,col) in enumerate([('low','−15%','#A7C9D9'),('base','Reference','#508BA6'),('high','+15%','#174865')]):
 x=107+104*j
 box(x,26,10,8,col);tx(x+15,30,label,9)
 data=[t for t in price if t['price_case']==key]
 assert [int(t['year']) for t in data]==list(years)
 values=[float(t['savings_pct']) for t in data]
 assert all(0<v<60 for v in values)
 ax.bar([i+.235*(j-1) for i in range(5)],values,width=.21,color=col)
tx(248,195,'Planning year',8.7,False,'center')

save(7)
