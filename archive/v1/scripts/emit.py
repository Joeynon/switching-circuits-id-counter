import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from design import G
PIN={ # (type) -> {pin:(dx,dy)} ; measured from course .cdl files (angle 0)
 'AA_AND2':{'IN_0':(-3,1),'IN_1':(-3,-1),'OUT':(3,0)},
 'AE_OR2':{'IN_0':(-3,1),'IN_1':(-3,-1),'OUT':(3,0)},
 'AI_XOR2':{'IN_0':(-3,1),'IN_1':(-3,-1),'OUT':(3,0)},
 'AA_AND3':{'IN_0':(-3,2),'IN_1':(-3,0),'IN_2':(-3,-2),'OUT':(3,0)},
 'AE_SMALL_INVERTER':{'IN_0':(-2,0),'OUT_0':(2,0)},
 'AA_MUX_2x1':{'IN_0':(-2,-1),'IN_1':(-2,1),'SEL_0':(0,2.5),'OUT':(2,0)},
 'AE_DFF_LOW':{'IN_0':(-3,2),'clock':(-3,-1),'OUT_0':(3,2)},
 'AA_TOGGLE':{'OUT_0':(2,0)},'BB_CLOCK':{'CLK':(4,0)},'FF_GND':{'OUT_0':(0,1)},
 'GA_LED':{'N_in0':(-1,0)},
 'GE_LED_DISPLAY_4BIT':{'IN_0':(-3,-1),'IN_1':(-3,0),'IN_2':(-3,1),'IN_3':(-3,2)},
}
OUTPIN={'AE_SMALL_INVERTER':'OUT_0','AE_DFF_LOW':'OUT_0','AA_TOGGLE':'OUT_0','BB_CLOCK':'CLK','FF_GND':'OUT_0'}
PARAMS={
 'AE_DFF_LOW':['<gparam>angle 0.0</gparam>','<lparam>CURRENT_VALUE 0</lparam>','<lparam>INPUT_BITS 1</lparam>','<lparam>NO_HOLD true</lparam>','<lparam>SYNC_CLEAR false</lparam>','<lparam>SYNC_LOAD true</lparam>','<lparam>SYNC_SET false</lparam>'],
 'AA_TOGGLE':['<gparam>CLICK_BOX -0.76,-0.76,0.76,0.76</gparam>','<gparam>angle 0.0</gparam>','<lparam>OUTPUT_BITS 1</lparam>','<lparam>OUTPUT_NUM 0</lparam>'],
 'BB_CLOCK':['<gparam>angle 0.0</gparam>','<lparam>HALF_CYCLE 10</lparam>'],
 'FF_GND':['<gparam>angle 0.0</gparam>','<lparam>OUTPUT_BITS 1</lparam>','<lparam>OUTPUT_NUM 0</lparam>'],
 'GE_LED_DISPLAY_4BIT':['<gparam>VALUE_BOX -1.9,-2.9,1.9,3.9</gparam>','<gparam>angle 0.0</gparam>','<lparam>CURRENT_VALUE 0</lparam>','<lparam>INPUT_BITS 4</lparam>','<lparam>NO_HOLD true</lparam>','<lparam>SYNC_LOAD false</lparam>','<lparam>UNKNOWN_OUTPUTS false</lparam>'],
 'AE_SMALL_INVERTER':['<gparam>angle 0.0</gparam>','<lparam>DEFAULT_DELAY 1</lparam>','<lparam>INPUT_BITS 1</lparam>'],
 'AA_MUX_2x1':['<gparam>angle 0.0</gparam>','<lparam>INPUT_BITS 2</lparam>'],
}
def params(t):
    if t in PARAMS: return PARAMS[t]
    n=t[-1]; return ['<gparam>angle 0.0</gparam>','<lparam>INPUT_BITS %s</lparam>'%n]
nid=[1]
def new():
    nid[0]+=1; return nid[0]
gates=[]; wires=[]
def fmt(v): return ('%g'%v)
def addgate(typ,pos,ins,outs,extra=None):
    gid=new()
    s=['<gate>','<ID>%d</ID>'%gid,'<type>%s</type>'%typ,'<position>%s,%s</position>'%(fmt(pos[0]),fmt(pos[1]))]
    for p,w in ins: s+=['<input>','<ID>%s</ID>%d </input>'%(p,w)]
    for p,w in outs: s+=['<output>','<ID>%s</ID>%d </output>'%(p,w)]
    s+= (extra or params(typ)); s[-1]+='</gate>'
    gates.append('\n'.join(s)); return gid
def tag(kind,net,pos,wid):
    t='DE_TO' if kind=='to' else 'DA_FROM'
    return addgate(t,pos,[('IN_0',wid)],[],['<gparam>angle 0.0</gparam>','<lparam>JUNCTION_ID %s</lparam>'%net])
def hseg(segid,x1,y,x2,conns,inter=None):
    s=['<hsegment>','<ID>%d</ID>'%segid,'<points>%s,%s,%s,%s</points>'%(fmt(min(x1,x2)),fmt(y),fmt(max(x1,x2)),fmt(y))]
    for gid,pn in conns: s+=['<connection>','<GID>%d</GID>'%gid,'<name>%s</name></connection>'%pn]
    if inter: s.append('<intersection>%s %d</intersection>'%inter)
    s[-1]+='</hsegment>'; return s
# ---------- layout ----------
# Row 1 (top): control/display panel | prescaler | up/down logic
# Row 2 (bottom): load/reset/flip-flops | ID digit decoder | 7-seg decoder | blink
BLOCK={ # block: (x columns, y start, row step)
 'switch':([5],-10,5),
 'prescale':([90],-12,6),
 'updown':([122,152],-12,6),
 'loadrst':([12,40,68],-74,8),
 'digit':([106],-74,7),
 'seg':([138],-74,5),
 'blink':([170,204],-74,6),
}
TITLES=[(30,-3,'CONTROL + DISPLAY'),(90,-3,'1 PRESCALER /4'),(137,-3,'2 UP/DOWN NEXT STATE'),
        (40,-65,'3 LOAD / RESET / STATE FF'),(106,-65,'4 ID DIGIT'),(138,-65,'5 7-SEG DECODE'),(187,-65,'6 BLINK / BLANK')]
SUBLABELS=[(37,-8,'ID DIGIT'),(37,-21,'POSITION'),(62,-35,'7-SEG (LED)')]
def label(x,y,text,h=2):
    addgate('AA_LABEL',(x,y),[],[],['<gparam>LABEL_TEXT %s</gparam>'%text,'<gparam>TEXT_HEIGHT %g</gparam>'%h,'<gparam>angle 0.0</gparam>'])
for (x,y,t) in TITLES: label(x,y,t,2)
for (x,y,t) in SUBLABELS: label(x,y,t,1.5)
order={}
for x in G:
    order.setdefault(x['block'],[]).append(x)
pos={}
for blk,lst in order.items():
    if blk=='display':
        for x in lst:
            if x['type']=='FF_GND': pos[id(x)]=(22,-36)
            elif x.get('name')=='ID': pos[id(x)]=(37,-14)
            else: pos[id(x)]=(37,-27)
        continue
    xs,y0,step=BLOCK[blk]
    seq=list(lst)
    if blk=='loadrst': seq=[seq[0],None,None]+seq[1:]
    for i,x in enumerate(seq):
        if x is None: continue
        c=i%len(xs); r=i//len(xs)
        pos[id(x)]=(xs[c],y0-r*step)
for x in G:
    X,Y=pos[id(x)]
    typ=x['type']; pins=PIN[typ]
    # reserve wire ids
    inpins=[p for p in pins if p.startswith('IN') or p=='clock' or p=='SEL_0']
    plan=[]
    if typ=='GE_LED_DISPLAY_4BIT':
        plan=[('IN_%d'%i,n) for i,n in enumerate(x['ins'])]
    elif typ=='AE_DFF_LOW':
        plan=[('IN_0',x['ins'][0]),('clock',x['clk'])]
    elif typ=='AA_MUX_2x1':
        plan=[('IN_0',x['ins'][0]),('IN_1',x['ins'][1]),('SEL_0',x['sel'])]
    else:
        plan=[('IN_%d'%i,n) for i,n in enumerate(x['ins'])]
    ins=[(p,new(),n) for p,n in plan]
    outs=[]
    if x['out'] and typ!='GE_LED_DISPLAY_4BIT':
        op=OUTPIN.get(typ,'OUT'); outs=[(op,new(),x['out'])]
    ex=None
    if typ=='AA_TOGGLE' and x['out'] in ('RUN','UP'): ex=[q.replace('OUTPUT_NUM 0','OUTPUT_NUM 1') for q in PARAMS['AA_TOGGLE']]
    gid=addgate(typ,(X,Y),[(p,w) for p,w,_ in ins],[(p,w) for p,w,_ in outs],ex)
    for k,(p,w,net) in enumerate(ins):
        dx,dy=pins[p]; px,py=X+dx,Y+dy
        if p=='SEL_0':
            # L-shaped: up 1.5 then left to FROM tag
            ty=py+1.5; fx=px-8
            tid=tag('from',net,(fx-2,ty),w)
            s=['<wire>','<ID>%d</ID>'%w,'<shape>','<vsegment>','<ID>1</ID>','<points>%s,%s,%s,%s</points>'%(fmt(px),fmt(py),fmt(px),fmt(ty)),
               '<connection>','<GID>%d</GID>'%gid,'<name>SEL_0</name></connection>','<intersection>%s 2</intersection></vsegment>'%fmt(ty)]
            s+=hseg(2,fx,ty,px,[(tid,'IN_0')],(fmt(px),1)); s[-1]+='</shape></wire>'
            wires.append('\n'.join(s)); continue
        L=(3+4*(k%2)) if typ=='GE_LED_DISPLAY_4BIT' else 3
        tid=tag('from',net,(px-L-2,py),w)
        s=['<wire>','<ID>%d</ID>'%w,'<shape>']+hseg(1,px-L,py,px,[(gid,p),(tid,'IN_0')]); s[-1]+='</shape></wire>'
        wires.append('\n'.join(s))
    for p,w,net in outs:
        dx,dy=pins[p]; px,py=X+dx,Y+dy
        if typ=='FF_GND':
            tid=tag('to',net,(px+5,py+2),w)
            s=['<wire>','<ID>%d</ID>'%w,'<shape>','<vsegment>','<ID>1</ID>','<points>%s,%s,%s,%s</points>'%(fmt(px),fmt(py),fmt(px),fmt(py+2)),
               '<connection>','<GID>%d</GID>'%gid,'<name>OUT_0</name></connection>','<intersection>%s 2</intersection></vsegment>'%fmt(py+2)]
            s+=hseg(2,px,py+2,px+3,[(tid,'IN_0')],(fmt(px),1)); s[-1]+='</shape></wire>'
            wires.append('\n'.join(s)); continue
        tid=tag('to',net,(px+5,py),w)
        s=['<wire>','<ID>%d</ID>'%w,'<shape>']+hseg(1,px,py,px+3,[(gid,p),(tid,'IN_0')]); s[-1]+='</shape></wire>'
        wires.append('\n'.join(s))
# 7-segment "8" built from 21 LEDs (3 per segment); CEDAR has no 7-seg part
X0,Y0=60,-12
def ledgate(X,Y,w,ang):
    return addgate('GA_LED',(X,Y),[('N_in0',w)],[],['<gparam>LED_BOX -0.76,-0.76,0.76,0.76</gparam>','<gparam>angle %.1f</gparam>'%ang])
TX=X0-5  # FROM-tag pin x
for sname in 'abcdefg':
    w=new(); s2=['<wire>','<ID>%d</ID>'%w,'<shape>']
    if sname in 'agd':
        Y=Y0-{'a':0,'g':8,'d':16}[sname]
        gids=[ledgate(X0+dx,Y,w,0) for dx in (2,4,6)]
        tid=tag('from','SEG_'+sname,(TX-2,Y),w)
        s2+=hseg(1,TX,Y,X0+5,[(tid,'IN_0')]+[(g_,'N_in0') for g_ in gids])
    else:
        top=Y0-(2 if sname in 'fb' else 10); ys=[top,top-2,top-4]
        if sname in 'fe':
            px=X0-1; gids=[ledgate(X0,y,w,0) for y in ys]; fy=top
        else:
            px=X0+9; gids=[ledgate(X0+8,y,w,180) for y in ys]; fy=Y0+3 if sname=='b' else Y0-19
        tid=tag('from','SEG_'+sname,(TX-2,fy),w)
        s2+=hseg(1,TX,fy,px,[(tid,'IN_0')],(fmt(px),2))
        y_lo,y_hi=min(ys+[fy]),max(ys+[fy])
        s2+=['<vsegment>','<ID>2</ID>','<points>%s,%s,%s,%s</points>'%(fmt(px),fmt(y_lo),fmt(px),fmt(y_hi))]
        for g_ in gids: s2+=['<connection>','<GID>%d</GID>'%g_,'<name>N_in0</name></connection>']
        s2.append('<intersection>%s 1</intersection></vsegment>'%fmt(fy))
    s2[-1]+='</shape></wire>'
    wires.append('\n'.join(s2))
out=['<circuit>','<CurrentPage>0</CurrentPage>','<page 0>','<PageViewport>-10,2,225,-127</PageViewport>']+gates+wires
out[-1]+='</page 0>'
for p in range(1,10): out+=['<page %d>'%p,'<PageViewport>0,47.2715,560.754,-231.496</PageViewport></page %d>'%p]
out[-1]+='</circuit>'
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
print(len(gates),'gates/tags',len(wires),'wires')
