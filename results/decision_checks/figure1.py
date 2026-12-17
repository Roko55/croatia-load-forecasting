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
def block(x,y,ww,h,title,body,shade=pale,color=blue):
 box(x,y,ww,h,shade);box(x,y,ww,1.3,color)
 tx(x+ww/2,y+14,title,9.3,True,'center',color)
 tx(x+ww/2,y+(h+18)/2+1,body,8.5,False,'center')

# Figure 1 uses the same labels and coordinates in Word, SVG and draw.io.
import xml.etree.ElementTree as ET
new(274)
D=ET.Element('mxfile',host='app.diagrams.net')
R=ET.SubElement(ET.SubElement(ET.SubElement(D,'diagram',name='Study design',id='study'),'mxGraphModel',grid='0',page='0'),'root')
ET.SubElement(R,'mxCell',id='0');ET.SubElement(R,'mxCell',id='1',parent='0')
scale=155*72/25.4/W
V=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='155mm',height=f'{155*H/W:.4f}mm',viewBox=f'0 0 {W} {H}')
bounds={}
def node(key,x,y,width,h,title,desc,accent=False):
 fill='#E5F0F6' if accent else '#FFFFFF'
 stroke='#245A79' if accent else '#93A8B3'
 lw=1.15 if accent else .72
 bounds[key]=(x,y,width,h)
 g=ET.SubElement(V,'g',id='n:'+key)
 ET.SubElement(g,'rect',x=str(x),y=str(y),width=str(width),height=str(h),fill=fill,stroke=stroke,**{'stroke-width':str(lw)})
 a.add_patch(Rectangle((x,y),width,h,fc=fill,ec=stroke,lw=lw))
 lines=desc.split('|')
 text=[(title,10.6,True)]+[(s,9.95,False) for s in lines]
 html=[]
 for i,(label,pt,bold) in enumerate(text):
  yy=y+h/2-6.35*len(lines)+i*12.7
  tx(x+width/2,yy,label,pt,bold,'center')
  t=ET.SubElement(g,'text',x=str(x+width/2),y=str(yy+.345*pt),fill=ink,**{'font-family':'Arial','font-size':str(pt),'font-weight':'bold' if bold else 'normal','text-anchor':'middle'})
  t.text=label
  html.append(f'<span style="font-size:{pt*2}px;font-weight:{700 if bold else 400}">{label}</span>')
 cell=ET.SubElement(R,'mxCell',id=key,parent='1',vertex='1',value='<br>'.join(html),style=f'rounded=0;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=20;fontColor={ink};fillColor={fill};strokeColor={stroke};strokeWidth={lw*2};')
 ET.SubElement(cell,'mxGeometry',x=str(x*2),y=str(y*2),width=str(width*2),height=str(h*2),**{'as':'geometry'})
def link(start,end):
 x,y,b,h=bounds[start];u,v,d,_=bounds[end]
 X=x+b/2 if b<=d else u+d/2
 Y=y+h
 g=ET.SubElement(V,'g',id=f'e:{start}-{end}')
 a.plot([X,X],[Y,v-4],lw=1,color=muted)
 a.fill([X-2.8,X+2.8,X],[v-5,v-5,v-.4],fc=muted,ec='none')
 ET.SubElement(g,'line',x1=str(X),x2=str(X),y1=str(Y),y2=str(v-4),stroke=muted,**{'stroke-width':'1'})
 ET.SubElement(g,'polygon',points=f'{X-2.8},{v-5} {X+2.8},{v-5} {X},{v-.4}',fill=muted)
 edge=ET.SubElement(R,'mxCell',id=f'{start}-{end}',parent='1',edge='1',source=start,target=end,style=f'endArrow=block;endFill=1;strokeWidth=2;strokeColor={muted};exitX={(X-x)/b};exitY=1;entryX={(X-u)/d};entryY=0;')
 ET.SubElement(edge,'mxGeometry',relative='1',**{'as':'geometry'})
b=(W-20)/2
node('score',2,2,W-4,38,'Compare 12 demand models against measured demand, 2023–2025','Measure hourly errors before and after matching annual electricity use.')
node('shape',2,51,W-4,39,'Plan investments for 2030–2050 in H2RES','Use 2023 hourly patterns with the same annual totals and sector schedules for every model.')
node('necp',2,101,b,49,'With NECP solar and wind ceilings','All 12 models select the same assets.|Test one shared plan.')
node('open',W/2+8,101,b,49,'Without solar and wind ceilings','Test 12 model plans and a reference plan|chosen using the test demand.')
node('operate',2,161,W-4,49,'Fix each plan’s investments and compare costs','Operate all plans with the same hourly test demand and prices.|Does a smaller forecast error lead to a cheaper plan?',True)
node('checks',2,221,W-4,50,'Test sensitivity','Change schedules or prices and repeat operation with investments fixed.|Change the historical year and repeat planning and operation without ceilings.')
for src,dst in [('score','shape'),('shape','necp'),('shape','open'),('necp','operate'),('open','operate'),('operate','checks')]:link(src,dst)
fig.canvas.draw()
for t in a.texts:
 assert t.get_window_extent().width*72/fig.dpi < (b if abs(t.get_position()[0]-W/2)>1 else W-4)-10,t.get_text()
save(1)
ET.ElementTree(V).write(out/'Fig1.svg',encoding='utf-8',xml_declaration=True)
ET.ElementTree(D).write(out/'Fig1.drawio',encoding='utf-8',xml_declaration=True)
