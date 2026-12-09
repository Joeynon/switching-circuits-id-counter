"""Student-ID counter 0136F050: netlist, simulator, CEDAR .cdl emitter."""
import sys, itertools
ID=[0x0,0x1,0x3,0x6,0xF,0x0,0x5,0x0]
SEG={0:'1111110',1:'0110000',3:'1111001',5:'1011011',6:'1011111',0xF:'1000111'}

# ---------- netlist ----------
G=[]  # (block, type, out_net, [in_nets], extra)
def g(block,typ,out,*ins,**kw): G.append(dict(block=block,type=typ,out=out,ins=list(ins),**kw))
SW=['RUN','UP','RST','LOAD','L2','L1','L0','BLK','SPD']
for s in SW: g('switch','AA_TOGGLE',s)
g('switch','BB_CLOCK','CLK')
# prescaler (divide by 4)
g('prescale','AE_SMALL_INVERTER','nP0','P0')
g('prescale','AI_XOR2','dP1','P1','P0')
g('prescale','AE_DFF_LOW','P0','nP0',clk='CLK')
g('prescale','AE_DFF_LOW','P1','dP1',clk='CLK')
g('prescale','AA_AND2','TICK','P1','P0')
g('prescale','AE_OR2','FAST','SPD','TICK')
g('prescale','AA_AND2','CE','RUN','FAST')
# up/down counter next state
g('updown','AE_SMALL_INVERTER','nUP','UP')
g('updown','AE_SMALL_INVERTER','nQ0','Q0')
g('updown','AE_SMALL_INVERTER','nQ1','Q1')
g('updown','AE_SMALL_INVERTER','nQ2','Q2')
g('updown','AI_XOR2','N0','Q0','CE')
g('updown','AI_XOR2','X0','UP','Q0')
g('updown','AE_SMALL_INVERTER','EQ0','X0')
g('updown','AA_AND2','T1','CE','EQ0')
g('updown','AI_XOR2','N1','Q1','T1')
g('updown','AA_AND3','UPC','UP','Q1','Q0')
g('updown','AA_AND3','DNC','nUP','nQ1','nQ0')
g('updown','AE_OR2','C2','UPC','DNC')
g('updown','AA_AND2','T2','CE','C2')
g('updown','AI_XOR2','N2','Q2','T2')
# load mux + sync reset + state FFs
g('loadrst','AE_SMALL_INVERTER','nRST','RST')
for i in range(3):
    g('loadrst','AA_MUX_2x1','M%d'%i,'N%d'%i,'L%d'%i,sel='LOAD')
    g('loadrst','AA_AND2','D%dn'%i,'nRST','M%d'%i)
    g('loadrst','AE_DFF_LOW','Q%d'%i,'D%dn'%i,clk='CLK')
# ID digit logic (A=Q2,B=Q1,C=Q0)
g('digit','AA_AND3','H3','Q2','nQ1','nQ0')          # D3 = A B' C'
g('digit','AA_AND3','t2a','nQ2','Q1','Q0')
g('digit','AA_AND2','t2b','Q2','nQ0')
g('digit','AE_OR2','H2','t2a','t2b')                # D2 = A'BC + AC'
g('digit','AA_AND2','t1a','nQ2','Q1')
g('digit','AE_OR2','H1','t1a','H3')                 # D1 = A'B + AB'C'  (shares D3)
g('digit','AE_OR2','AB','Q2','Q1')
g('digit','AI_XOR2','H0','Q0','AB')                 # D0 = C xor (A+B)
g('display','GE_LED_DISPLAY_4BIT',None,'H0','H1','H2','H3',name='ID')
g('display','GE_LED_DISPLAY_4BIT',None,'Q0','Q1','Q2','GND',name='POS')
g('display','FF_GND','GND')
# 7-seg decoder (unused hex codes as don't care) + blink blanking
g('seg','AE_SMALL_INVERTER','nH0','H0')
g('seg','AE_SMALL_INVERTER','nH2','H2')
g('seg','AE_SMALL_INVERTER','nH3','H3')
g('seg','AE_OR2','H21','H2','H1')
g('seg','AE_OR2','sa','H21','nH0')                  # a = D2+D1+D0'
g('seg','AA_AND2','dd','nH3','H21')
g('seg','AE_OR2','sd','dd','nH0')                   # d = D3'(D2+D1)+D0'
g('seg','AE_OR2','se','H3','nH0')                   # e = D3+D0'
g('seg','AE_OR2','sf','H2','nH0')                   # f = D2+D0'
# b = D2', c = D3', g = D2+D1 (=H21)
g('blink','AE_SMALL_INVERTER','nRUN','RUN')
g('blink','AE_OR2','BW','BLK','nRUN')
g('blink','AA_AND2','BLANK','P1','BW')
g('blink','AE_SMALL_INVERTER','ON','BLANK')
for s,src in zip('abcdefg',['sa','nH2','nH3','sd','se','sf','H21']):
    g('blink','AA_AND2','SEG_'+s,src,'ON')

# ---------- simulator ----------
def evalgate(x,v):
    t=x['type']; i=[v[n] for n in x['ins']]
    if t.startswith('AA_AND'): return int(all(i))
    if t.startswith('AE_OR'): return int(any(i))
    if t=='AI_XOR2': return i[0]^i[1]
    if t=='AE_SMALL_INVERTER': return 1-i[0]
    if t=='AA_MUX_2x1': return i[1] if v[x['sel']] else i[0]
    if t=='FF_GND': return 0
    raise Exception(t)
COMB=[x for x in G if x['type'] not in ('AA_TOGGLE','BB_CLOCK','AE_DFF_LOW','GE_LED_DISPLAY_4BIT')]
FFS=[x for x in G if x['type']=='AE_DFF_LOW']
def settle(state,inp):
    v=dict(state); v.update(inp); v['CLK']=0
    for _ in range(len(COMB)+2):
        for x in COMB:
            try: v[x['out']]=evalgate(x,v)
            except KeyError: pass
    return v
def step(state,inp):
    v=settle(state,inp)
    return {x['out']:v[x['ins'][0]] for x in FFS}, v

def levels():
    lvl={n:0 for n in SW+['P0','P1','Q0','Q1','Q2','GND']}
    changed=True
    while changed:
        changed=False
        for x in COMB:
            ins=x['ins']+([x['sel']] if 'sel' in x else [])
            if ins and all(n in lvl for n in ins):
                L=max(lvl[n] for n in ins)+1
                if lvl.get(x['out'])!=L: lvl[x['out']]=L; changed=True
    return lvl

if __name__=='__main__':
    ok=True
    base=dict(RUN=1,UP=1,RST=0,LOAD=0,L2=0,L1=0,L0=0,BLK=0,SPD=0)
    s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0)
    # 1) up count, normal speed: 0136F050 repeated, each digit 4 clocks
    seq=[]
    for c in range(64):
        s,v=step(s,base); seq.append('%X'%(v['H3']*8+v['H2']*4+v['H1']*2+v['H0']))
    print('up  :',''.join(seq[::4])); ok&=''.join(seq[::4])=='0136F050'*2
    # 2) down (fast mode to skip prescaler)
    s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0); seq=[]
    for c in range(16):
        s,v=step(s,dict(base,UP=0,SPD=1)); seq.append('%X'%(v['H3']*8+v['H2']*4+v['H1']*2+v['H0']))
    print('down:',''.join(seq)); ok&=''.join(seq)=='0050F6310050F631'
    # 3) exhaustive next-state check vs spec
    for q,p,run,up,rst,load,L,spd in itertools.product(range(8),range(4),*[range(2)]*4,range(8),range(2)):
        st=dict(Q0=q&1,Q1=q>>1&1,Q2=q>>2,P0=p&1,P1=p>>1)
        inp=dict(RUN=run,UP=up,RST=rst,LOAD=load,L2=L>>2,L1=L>>1&1,L0=L&1,BLK=0,SPD=spd)
        n,v=step(st,inp)
        ce=run and (spd or p==3)
        exp=0 if rst else L if load else ((q+(1 if up else -1))%8 if ce else q)
        got=n['Q0']+2*n['Q1']+4*n['Q2']
        if got!=exp or (n['P0']+2*n['P1'])!=(p+1)%4: ok=False; print('FAIL',st,inp,got,exp)
        # digit + segments
        d=v['H3']*8+v['H2']*4+v['H1']*2+v['H0']
        if d!=ID[q]: ok=False; print('digit fail',q)
        for blk in (0,1):
            v2=settle(st,dict(inp,BLK=blk))
            blank=p>>1 and (blk or not run)
            segs=''.join(str(v2['SEG_'+c]) for c in 'abcdefg')
            exps='0000000' if blank else SEG[ID[q]]
            if segs!=exps: ok=False; print('seg fail',q,p,blk,run,segs,exps)
    print('exhaustive check (8 states x 4 prescale x all inputs):','PASS' if ok else 'FAIL')
    lv=levels()
    for n in ['D0n','D1n','D2n','dP1','H0','H1','H2','H3']+['SEG_'+c for c in 'abcdefg']: print(n,'level',lv[n])
    from collections import Counter
    for b in ['prescale','updown','loadrst','digit','seg','blink']:
        print(b, dict(Counter(x['type'] for x in G if x['block']==b)))
