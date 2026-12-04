import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
plt.rcParams['font.family']='WenQuanYi Zen Hei'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','figures')+os.sep
import design as D
INK='#222'; ACC='#1f5fa8'; RED='#c0392b'

# ---------- Fig A: block diagram ----------
fig,ax=plt.subplots(figsize=(12,5.6)); ax.set_xlim(0,122); ax.set_ylim(0,54); ax.axis('off')
def box(x,y,w,h,t,sub='',c='#eef3fa'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4',fc=c,ec=INK,lw=1.2))
    ax.text(x+w/2,y+h/2+(1.8 if sub else 0),t,ha='center',va='center',fontsize=11,weight='bold')
    if sub: ax.text(x+w/2,y+h/2-2.4,sub,ha='center',va='center',fontsize=8.5,color='#444')
def line(pts,t='',tp=None,c=INK):
    for p,q in zip(pts[:-2],pts[1:-1]): ax.plot([p[0],q[0]],[p[1],q[1]],color=c,lw=1.2)
    ax.add_patch(FancyArrowPatch(pts[-2],pts[-1],arrowstyle='-|>',mutation_scale=13,lw=1.2,color=c))
    if t: ax.text(tp[0],tp[1],t,ha='center',va='center',fontsize=8,color=c,bbox=dict(fc='white',ec='none',pad=0.5))
box(1,28,15,20,'控制開關','RUN  UP  RST\nLOAD  L2 L1 L0\nBLK  SPD',c='#fdf3e1')
box(1,5,15,10,'時脈 CLK','BB_CLOCK',c='#fdf3e1')
box(26,5,17,10,'① 除頻器 ÷4','2 個 D-FF：P1 P0')
box(26,32,20,14,'② 正/倒數\n次態邏輯','XOR 型 T 邏輯')
box(54,32,17,14,'③ 載入 MUX\n＋同步重置','')
box(79,32,16,14,'位置暫存器','3 個 D-FF\nQ2 Q1 Q0')
box(79,5,16,12,'④ 學號\n數字邏輯','Q → H3..H0')
box(103,34,18,12,'位置顯示器','十六進位 0–7',c='#e8f5e6')
box(103,20,18,10,'學號顯示器','十六進位（含 F）',c='#e8f5e6')
box(103,2,18,13,'⑤ 七段解碼\n⑥ 閃爍遮沒','→ 7 顆 LED',c='#e8f5e6')
line([(16.4,10),(25.6,10)],'CLK',(21,12))
line([(34.5,15.4),(34.5,31.6)],'CE = RUN·(SPD+TICK)',(34.5,23.5))
line([(16.4,42),(25.6,42)],'UP RUN SPD',(21,44.8))
line([(16.4,30),(50,30),(50,35),(53.6,35)],'RST LOAD L2..L0',(23.5,32.2))
line([(46.4,39),(53.6,39)],'N',(50,41))
line([(71.4,39),(78.6,39)],'D',(75,41))
line([(95.4,40),(102.6,40)],'Q',(99,42))
line([(87,31.6),(87,17.4)],'Q2 Q1 Q0',(87,24))
line([(95.4,13),(99,13),(99,25),(102.6,25)],'H3..H0',(99,19.5))
line([(95.4,8),(102.6,8)])
line([(43.4,8),(60,8),(60,1.5),(100,1.5),(102.6,5)],'P1（閃爍節拍）',(72,1.5),c=RED)
line([(87,46.4),(87,51),(36,51),(36,46.6)],'Q2 Q1 Q0 回授',(61,51),c=ACC)
fig.savefig(OUT+'fig_block.png',dpi=170,bbox_inches='tight'); plt.close(fig)

# ---------- Fig B: state diagram ----------
import math
ID='0136F050'
fig,ax=plt.subplots(figsize=(7.4,7.4)); ax.set_xlim(-1.75,1.75); ax.set_ylim(-1.75,1.75); ax.axis('off'); ax.set_aspect('equal')
R=1.15; pts=[]
for i in range(8):
    a=math.pi/2-2*math.pi*i/8; pts.append((R*math.cos(a),R*math.sin(a)))
for i,(x,y) in enumerate(pts):
    ax.add_patch(Circle((x,y),0.25,fc='#eef3fa',ec=INK,lw=1.4))
    ax.text(x,y+0.06,'S%d'%i,ha='center',va='center',fontsize=12,weight='bold')
    ax.text(x,y-0.1,'%s  顯示 %s'%(format(i,'03b'),ID[i]),ha='center',va='center',fontsize=7.5)
for i in range(8):
    j=(i+1)%8
    (x1,y1),(x2,y2)=pts[i],pts[j]
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=14,lw=1.4,color=ACC,connectionstyle='arc3,rad=-0.28',shrinkA=19,shrinkB=19))
    ax.add_patch(FancyArrowPatch((x2,y2),(x1,y1),arrowstyle='-|>',mutation_scale=14,lw=1.2,color=RED,connectionstyle='arc3,rad=-0.28',shrinkA=19,shrinkB=19,linestyle='--'))
ax.text(0,0.28,'藍實線：UP=1 正數',ha='center',color=ACC,fontsize=10.5)
ax.text(0,0.08,'紅虛線：UP=0 倒數',ha='center',color=RED,fontsize=10.5)
ax.text(0,-0.18,'CE=0（暫停）：停在原狀態',ha='center',fontsize=9.5)
ax.text(0,-0.38,'RST=1：任何狀態 → S0',ha='center',fontsize=9.5)
ax.text(0,-0.58,'LOAD=1：任何狀態 → S(L2L1L0)',ha='center',fontsize=9.5)
fig.savefig(OUT+'fig_state.png',dpi=170,bbox_inches='tight'); plt.close(fig)

# ---------- Fig C: timing diagram from the gate-level simulation ----------
base=dict(RUN=1,UP=1,RST=0,LOAD=0,L2=0,L1=0,L0=0,BLK=0,SPD=0)
s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0)
rows={k:[] for k in ['RUN','UP','P1','P0','TICK','CE','Q2','Q1','Q0','DIG','BLANK']}
N=56
for c in range(N):
    inp=dict(base)
    if 24<=c<36: inp['RUN']=0
    if c>=36: inp['UP']=0
    s,v=D.step(s,inp)
    for k in ['RUN','UP','P1','P0','TICK','CE','Q2','Q1','Q0','BLANK']: rows[k].append(v[k])
    rows['DIG'].append('%X'%(v['H3']*8+v['H2']*4+v['H1']*2+v['H0']))
names=['CLK','RUN','UP','P1','P0','TICK','CE','Q2','Q1','Q0','學號數字','BLANK']
fig,ax=plt.subplots(figsize=(13,6.2)); ax.axis('off')
H=len(names); 
for r,n in enumerate(names):
    y=(H-1-r)*1.0
    ax.text(-0.8,y+0.3,n,ha='right',va='center',fontsize=10.5,weight='bold' if n in('學號數字','CE') else None)
    if n=='CLK':
        xs=[];ys=[]
        for c in range(N): xs+=[c,c,c+.5,c+.5]; ys+=[0,1,1,0]
        ax.plot(xs,[y+0.6*t for t in ys],color=INK,lw=0.8); continue
    if n=='學號數字':
        prev=None;start=0
        vals=rows['DIG']+[None]
        for c,d in enumerate(vals):
            if d!=prev:
                if prev is not None:
                    ax.add_patch(FancyBboxPatch((start+0.05,y),c-start-0.1,0.6,boxstyle='square,pad=0',fc='#eef3fa',ec=ACC,lw=1))
                    ax.text((start+c)/2,y+0.3,prev,ha='center',va='center',fontsize=10,weight='bold',color=ACC)
                start=c; prev=d
        continue
    key=n; data=rows[key]
    xs=[0];ys=[data[0]]
    for c in range(1,N):
        xs+=[c,c]; ys+=[data[c-1],data[c]]
    xs.append(N); ys.append(data[-1])
    ax.plot(xs,[y+0.6*t for t in ys],color=RED if n=='BLANK' else INK,lw=1.3)
for x,t in [(24,'RUN→0 暫停'),(36,'RUN→1、UP→0 倒數')]:
    ax.axvline(x,color='#999',ls=':',lw=1); ax.text(x+0.2,H-0.15,t,fontsize=9.5,color='#555')
ax.set_xlim(-6,N+0.5); ax.set_ylim(-0.5,H+0.3)
ax.text(N/2,-0.45,'時脈週期（每格 1 個 CLK；由邏輯閘級模擬程式依 .cdl 同一份接線表產生）',ha='center',fontsize=9,color='#555')
fig.savefig(OUT+'fig_timing.png',dpi=160,bbox_inches='tight'); plt.close(fig)
print(rows['DIG'])
