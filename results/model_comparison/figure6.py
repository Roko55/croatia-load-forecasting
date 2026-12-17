"""Draw Fig. 6 from base_models.csv with Matplotlib."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

def draw(source, target):
    with Path(source).open(encoding="utf-8-sig") as file:
        data=sorted(csv.DictReader(file),key=lambda d:float(d['shape_MAE_MW']))
    assert len(data)==12
    cal,=[float(t['shape_MAE_MW']) for t in data if t['model']=='Calendar baseline']
    W,H=167*72/25.4,238
    ink='#20272B'
    style={'font.family':['Arial','DejaVu Sans'],'svg.fonttype':'none','pdf.fonttype':42}
    with plt.rc_context(style):
        fig=plt.figure(figsize=(W/72,H/72))
        ax=fig.add_axes([0,0,1,1])
        ax.set(xlim=(0,W),ylim=(H,0))
        ax.axis('off')
        def text(x,y,label,bold=False,size=9,align='left'):
            ax.text(x,y,label,ha=align,va='center',fontsize=size,
                    color=ink,weight='bold' if bold else 'normal')
        text(2,10,'Demand model',True)
        text(96,10,'Shape MAE (%)',True)
        text(280,10,'Extra cost (%)',True)
        text(96,25,'Calendar model = 100%')
        text(280,25,'Above the reference plan')
        ax.plot([2,W-2],[36,36],lw=.65,color='#9FB5BF')
        for i,row in enumerate(data):
            y=46+i*16.1
            name=row['model'].replace('Calendar baseline','Calendar model')
            text(2,y,name)
            for x,k,unit,width,limit,color in [(96,'shape_MAE_MW',cal/100,136,210,'#245A79'),(280,'excess_pct',1,142,.0175,'#AE5128')]:
                value=float(row[k])/unit
                assert 0<value<limit
                length=width*value/limit
                ax.add_patch(Rectangle((x,y-3.5),length,7,fc=color,ec='none'))
                text(x+length+4,y,f'{value:.1f}%' if k=='shape_MAE_MW' else f'{value:.4f}%',size=8.7)
            if i<11:
                ax.plot([2,W-2],[y+8.05]*2,color='#DEE7EC',lw=.45)
        for ext in ['png','svg','pdf']:
            fig.savefig(Path(target)/('Fig6.'+ext),dpi=600)
        plt.close(fig)
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    draw(root/'base_models.csv',root)
