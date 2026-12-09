"""Student-ID counter 0136F050: netlist, simulator, CEDAR .cdl emitter."""
import sys, itertools
ID=[0x0,0x1,0x3,0x6,0xF,0x0,0x5,0x0]
SEG={0:'1111110',1:'0110000',3:'1111001',5:'1011011',6:'1011111',0xF:'1000111'}

# ---------- netlist ----------
G=[]  # (block, type, out_net, [in_nets], extra)
def g(block,typ,out,*ins,**kw): G.append(dict(block=block,type=typ,out=out,ins=list(ins),**kw))
SW=['RUN','UP','RST','LOAD','L2','L1','L0','BLK','SPD','CMP1','INC','CMP2','NC','NV3','NV2','NV1','NV0','DO','G2','G1','G0']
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
g('display','GE_LED_DISPLAY_4BIT',None,'Y0','Y1','Y2','Y3',name='ID')
g('display','GE_LED_DISPLAY_4BIT',None,'Q0','Q1','Q2','GND',name='POS')
g('display','FF_GND','GND')
# complement unit: J = H xor C1 (1's complement), Y = X + IC (+1); 2's = both
g('comp','AE_OR2','C1','CMP1','CMP2')
g('comp','AE_OR2','IC','INC','CMP2')
for i in range(4): g('comp','AI_XOR2','J%d'%i,'H%d'%i,'C1')
g('comp','AI_XOR2','U0','J0','IC')
g('comp','AA_AND2','K1','J0','IC')
g('comp','AI_XOR2','U1','J1','K1')
g('comp','AA_AND2','K2','J1','K1')
g('comp','AI_XOR2','U2','J2','K2')
g('comp','AA_AND2','K3','J2','K2')
g('comp','AI_XOR2','U3','J3','K3')
# N's complement: V = (N - H) mod 16 = N + ~H + 1 ; Y = NC ? V : U
for i in range(4): g('ncomp','AE_SMALL_INVERTER','nH%d'%i,'H%d'%i)
g('ncomp','AI_XOR2','V0','NV0','H0')
g('ncomp','AE_OR2','cy1','NV0','nH0')
for i in (1,2,3):
    g('ncomp','AI_XOR2','x%d'%i,'NV%d'%i,'nH%d'%i)
    g('ncomp','AI_XOR2','V%d'%i,'x%d'%i,'cy%d'%i)
    if i<3:
        g('ncomp','AA_AND2','a%d'%i,'NV%d'%i,'nH%d'%i)
        g('ncomp','AA_AND2','b%d'%i,'cy%d'%i,'x%d'%i)
        g('ncomp','AE_OR2','cy%d'%(i+1),'a%d'%i,'b%d'%i)
for i in range(4): g('ncomp','AA_MUX_2x1','Y%d'%i,'U%d'%i,'V%d'%i,sel='NC')
# lap counter: counts completed rounds (position wraps 7->0 going up or 0->7 going down)
g('lap','AI_XOR2','xq','Q2','UP')
g('lap','AE_SMALL_INVERTER','nxq','xq')
g('lap','AA_AND2','LW','T2','nxq')
g('lap','AA_AND2','LT1','LW','LP0')
g('lap','AA_AND2','LT2','LT1','LP1')
g('lap','AA_AND2','LT3','LT2','LP2')
for i,t in enumerate(['LW','LT1','LT2','LT3']):
    g('lap','AI_XOR2','LN%d'%i,'LP%d'%i,t)
    g('lap','AA_AND2','LD%d'%i,'nRST','LN%d'%i)
    g('lap','AE_DFF_LOW','LP%d'%i,'LD%d'%i,clk='CLK')
g('lap','GE_LED_DISPLAY_4BIT',None,'LP0','LP1','LP2','LP3',name='LAP')
# full hex 7-seg decoder (all 16 digits needed once complements are possible)
SEGHEX={0:'1111110',1:'0110000',2:'1101101',3:'1111001',4:'0110011',5:'1011011',6:'1011111',7:'1110000',
        8:'1111111',9:'1111011',10:'1110111',11:'0011111',12:'1001110',13:'0111101',14:'1001111',15:'1000111'}
SOP={ # minimized with Quine-McCluskey (sympy SOPform); literal 'n' = complemented
 'a':['Y1.Y2','Y1.nY3','Y3.nY0','nY0.nY2','Y0.Y2.nY3','Y3.nY1.nY2'],
 'b':['nY0.nY2','nY2.nY3','Y0.Y1.nY3','Y0.Y3.nY1','nY0.nY1.nY3'],
 'c':['Y0.nY1','Y0.nY3','Y2.nY3','Y3.nY2','nY1.nY3'],
 'd':['Y3.nY1','Y0.Y1.nY2','Y0.Y2.nY1','Y1.Y2.nY0','nY0.nY2.nY3'],
 'e':['Y1.Y3','Y2.Y3','Y1.nY0','nY0.nY2'],
 'f':['Y1.Y3','Y2.nY0','Y3.nY2','nY0.nY1','Y2.nY1.nY3'],
 'g':['Y0.Y3','Y1.nY0','Y1.nY2','Y3.nY2','Y2.nY1.nY3'],
}
for i in range(4): g('seg','AE_SMALL_INVERTER','nY%d'%i,'Y%d'%i)
_pt={}
for s in 'abcdefg':
    for t in SOP[s]:
        if t in _pt: continue
        lits=t.split('.'); nm='p_'+''.join(l.replace('Y','') for l in lits)
        _pt[t]=nm; g('seg','AA_AND%d'%len(lits),nm,*lits)
SEGSRC={}
for s in 'abcdefg':
    terms=[_pt[t] for t in SOP[s]]; k=0
    while len(terms)>1:   # balanced OR2 tree
        nxt=[]
        for j in range(0,len(terms)-1,2):
            k+=1; nm='o%s%d'%(s,k); g('seg','AE_OR2',nm,terms[j],terms[j+1]); nxt.append(nm)
        if len(terms)%2: nxt.append(terms[-1])
        terms=nxt
    SEGSRC[s]=terms[0]
g('blink','AE_SMALL_INVERTER','nRUN','RUN')
g('blink','AE_OR2','BW','BLK','nRUN')
g('blink','AA_AND2','BLANK','P1','BW')
g('blink','AE_SMALL_INVERTER','ON','BLANK')
for s in 'abcdefg':
    g('blink','AA_AND2','SEG_'+s,SEGSRC[s],'ON')


# 8-digit marquee: 8 stages x 4-bit shift register, newest digit enters on the right.
# Shift clock SCLK = CLK' . CE : CE only changes right after a rising CLK edge (while CLK=1),
# so gating with CLK' gives a clean pulse; the register captures at the falling edge.
g('marquee','AE_SMALL_INVERTER','nCLK','CLK')
g('marquee','AA_AND2','SCLK','nCLK','CE')
for k in range(8):
    for r in range(4):
        g('marquee','AE_DFF_LOW','M%d%d'%(k,r),('Y%d'%r) if k==0 else 'M%d%d'%(k-1,r),clk='SCLK')
    g('marquee','GE_LED_DISPLAY_4BIT',None,*['M%d%d'%(k,r) for r in range(4)],name='MQ%d'%k)

# wall reset display (撞牆歸零): a masked copy of the scroll display. u = progress inside the current round
for i in range(3): g('wall','AI_XOR2','u%d'%i,'Q%d'%i,'nUP')
g('wall','AE_SMALL_INVERTER','nDO','DO')
g('wall','AE_OR2','m2','u2','u1')
g('wall','AE_OR2','m1','m2','u0')
g('wall','AA_AND2','a10','u1','u0')
g('wall','AE_OR2','m3','u2','a10')
g('wall','AE_OR2','o10','u1','u0')
g('wall','AA_AND2','m5','u2','o10')
g('wall','AA_AND2','m6','u2','u1')
g('wall','AA_AND2','m7','m6','u0')
MK={1:'m1',2:'m2',3:'m3',4:'u2',5:'m5',6:'m6',7:'m7'}
for k in range(1,8):
    g('wall','AE_OR2','e%d'%k,MK[k],'nDO')
    for r in range(4): g('wall','AA_AND2','W%d%d'%(k,r),'M%d%d'%(k,r),'e%d'%k)
for k in range(8):
    g('wall','GE_LED_DISPLAY_4BIT',None,*[('M%d%d'%(k,r) if k==0 else 'W%d%d'%(k,r)) for r in range(4)],name='WALL%d'%k)
# second marquee row: row-1 stage d (d = G2G1G0) is copied into a second 8x4 shift register
for r in range(4):
    for j in range(4): g('mux2','AA_MUX_2x1','X%d_1%d'%(r,j),'M%d%d'%(2*j,r),'M%d%d'%(2*j+1,r),sel='G0')
    for j in range(2): g('mux2','AA_MUX_2x1','X%d_2%d'%(r,j),'X%d_1%d'%(r,2*j),'X%d_1%d'%(r,2*j+1),sel='G1')
    g('mux2','AA_MUX_2x1','R%d'%r,'X%d_20'%r,'X%d_21'%r,sel='G2')
for k in range(8):
    for r in range(4):
        g('row2','AE_DFF_LOW','S%d%d'%(k,r),('R%d'%r) if k==0 else 'S%d%d'%(k-1,r),clk='SCLK')
    g('row2','GE_LED_DISPLAY_4BIT',None,*['S%d%d'%(k,r) for r in range(4)],name='ROW2_%d'%k)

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
FFS=[x for x in G if x['type']=='AE_DFF_LOW' and x['clk']=='CLK']
MFFS=[x for x in G if x['type']=='AE_DFF_LOW' and x['clk']=='SCLK']
ZERO={n:0 for n in SW}; ZERO.update({x['out']:0 for x in FFS+MFFS})
def _topo():
    known=set(SW)|set(ZERO)|{'CLK'}; order=[]; rest=list(COMB)
    while rest:
        nxt=[]
        for x in rest:
            ins=x['ins']+([x['sel']] if 'sel' in x else [])
            if all(n in known for n in ins): order.append(x); known.add(x['out'])
            else: nxt.append(x)
        if len(nxt)==len(rest): order+=nxt; break
        rest=nxt
    return order
COMB=_topo()
def settle(state,inp):
    v=dict(ZERO); v.update(state); v.update(inp); v['CLK']=0
    for x in COMB: v[x['out']]=evalgate(x,v)
    return v
def step(state,inp):
    # rising edge: main FFs; falling edge (if SCLK pulses): marquee shifts in the settled Y
    v=settle(state,inp)
    n={x['out']:v[x['ins'][0]] for x in FFS}
    v2=settle({**state,**n},inp)
    for x in MFFS:
        n[x['out']]=v2[x['ins'][0]] if v2['SCLK'] else v2[x['out']]
    return n, v

def levels():
    lvl={n:0 for n in list(ZERO)+['GND','CLK']}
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
    base=dict(RUN=1,UP=1,RST=0,LOAD=0,L2=0,L1=0,L0=0,BLK=0,SPD=0,CMP1=0,INC=0,CMP2=0)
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
        inp=dict(RUN=run,UP=up,RST=rst,LOAD=load,L2=L>>2,L1=L>>1&1,L0=L&1,BLK=0,SPD=spd,CMP1=0,INC=0,CMP2=0)
        n,v=step(st,inp)
        ce=run and (spd or p==3)
        exp=0 if rst else L if load else ((q+(1 if up else -1))%8 if ce else q)
        got=n['Q0']+2*n['Q1']+4*n['Q2']
        if got!=exp or (n['P0']+2*n['P1'])!=(p+1)%4: ok=False; print('FAIL',st,inp,got,exp)
        # digit + segments
        d=v['H3']*8+v['H2']*4+v['H1']*2+v['H0']
        if d!=ID[q]: ok=False; print('digit fail',q)
        for blk in (0,1):
          for c1,inc,c2 in itertools.product(range(2),repeat=3):
            v2=settle(st,dict(inp,BLK=blk,CMP1=c1,INC=inc,CMP2=c2))
            y=ID[q]
            if c1 or c2: y^=0xF
            if inc or c2: y=(y+1)&0xF
            if v2['Y3']*8+v2['Y2']*4+v2['Y1']*2+v2['Y0']!=y: ok=False; print('comp fail',q,c1,inc,c2)
            blank=p>>1 and (blk or not run)
            segs=''.join(str(v2['SEG_'+c]) for c in 'abcdefg')
            exps='0000000' if blank else SEGHEX[y]
            if segs!=exps: ok=False; print('seg fail',q,p,blk,run,c1,inc,c2,segs,exps)
    # 4) the four display sequences for the report
    for nm,md in (('ID',{}),("1's",dict(CMP1=1)),('+1',dict(INC=1)),("2's",dict(CMP2=1))):
        s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0); seq=''
        for c in range(8):
            s,v=step(s,dict(base,SPD=1,**md)); seq+='%X'%(v['Y3']*8+v['Y2']*4+v['Y1']*2+v['Y0'])
        print(nm.ljust(4),seq)
    # 5) marquee: after 8 digits (fast mode) the 8 displays read the ID left->right (M7..M0)
    for nm,md,f in (('ID',{},lambda d:d),("1's",dict(CMP1=1),lambda d:d^15),('+1',dict(INC=1),lambda d:(d+1)&15),("2's",dict(CMP2=1),lambda d:((d^15)+1)&15)):
        s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0)
        for c in range(19): s,v=step(s,dict(base,SPD=1,**md))
        q=s['Q0']+2*s['Q1']+4*s['Q2']
        got=''.join('%X'%sum(s['M%d%d'%(k,r)]<<r for r in range(4)) for k in range(7,-1,-1))
        exp=''.join('%X'%f(ID[(q-7+i)%8]) for i in range(8))
        print('marquee fast',nm.ljust(3),got,'(current position',q,')'); ok&=got==exp
    s=dict(P0=0,P1=0,Q0=0,Q1=0,Q2=0)
    for c in range(32): s,v=step(s,base)
    got=''.join('%X'%sum(s['M%d%d'%(k,r)]<<r for r in range(4)) for k in range(7,-1,-1))
    print('marquee normal speed',got); ok&=got=='0136F050'
    s2=dict(s)
    for c in range(12): s2,v=step(s2,dict(base,RUN=0))
    ok&=all(s2[k]==s[k] for k in s if k[0]=='M'); print('marquee holds while paused')
    # 6) N's complement: Y = (N - H) mod 16 ; N=15 -> 1's, N=0 -> 2's, N=9 -> 9's, N=10 -> 10's
    for N in range(16):
        for q in range(8):
            st=dict(Q0=q&1,Q1=q>>1&1,Q2=q>>2)
            v=settle(st,dict(base,NC=1,NV0=N&1,NV1=N>>1&1,NV2=N>>2&1,NV3=N>>3&1))
            y=v['Y3']*8+v['Y2']*4+v['Y1']*2+v['Y0']
            if y!=(N-ID[q])%16: ok=False; print('ncomp fail',N,q,y)
    print("N's complement: PASS" if ok else "N's complement: FAIL")
    # 7) lap counter
    for up in (1,0):
        s=dict(ZERO); laps=[]
        for c in range(40):
            s,v=step(s,dict(base,UP=up,SPD=1)); laps.append(s['LP0']+2*s['LP1']+4*s['LP2']+8*s['LP3'])
        exp=[(c+1)//8 if up else (c+1+7)//8 for c in range(40)]
        if laps!=exp: ok=False; print('lap fail',up,laps)
    s,v=step(s,dict(base,SPD=1,RST=1)); ok&=(s['LP0']+s['LP1']+s['LP2']+s['LP3']==0)
    print('lap counter ok so far:',ok)
    # 8) wall mask + second row
    for up in (1,0):
      for do in (0,1):
        s=dict(ZERO); ys=[]
        for c in range(21):
            s,v=step(s,dict(base,UP=up,SPD=1)); ys.append(v['Y0'])  # placeholder
        s=dict(ZERO)
        for c in range(21): s,v=step(s,dict(base,UP=up,SPD=1,DO=do))
        v=settle(s,dict(base,UP=up,SPD=1,DO=do)); q=s['Q0']+2*s['Q1']+4*s['Q2']; u=q if up else 7-q
        for k in range(8):
            Mk=sum(s['M%d%d'%(k,r)]<<r for r in range(4))
            Wk=sum((v['M%d%d'%(k,r)] if k==0 else v['W%d%d'%(k,r)])<<r for r in range(4))
            if Wk!=(Mk if (k<=u or not do) else 0): ok=False; print('wall fail',up,do,k,Mk,Wk)
    # second row: S_k holds the digit (d+1+k) shifts back
    for d in range(8):
        s=dict(ZERO); ys=[]
        for c in range(30):
            s,v=step(s,dict(base,SPD=1,G2=d>>2,G1=d>>1&1,G0=d&1))
            ys.append(v['Y3']*8+v['Y2']*4+v['Y1']*2+v['Y0'])
        n=len(ys)
        for k in range(8):
            got=sum(s['S%d%d'%(k,r)]<<r for r in range(4)); exp=ys[n-1-d-k]
            if got!=exp: ok=False; print('row2 fail',d,k,got,exp)
    print('wall + row2 checked')
    print('exhaustive check (8 states x 4 prescale x all inputs):','PASS' if ok else 'FAIL')
    lv=levels()
    for n in ['D0n','D1n','D2n','dP1','H0','H1','H2','H3','Y0','Y1','Y2','Y3']+['SEG_'+c for c in 'abcdefg']: print(n,'level',lv[n])
    from collections import Counter
    for b in ['prescale','updown','loadrst','digit','comp','seg','blink','marquee']:
        print(b, dict(Counter(x['type'] for x in G if x['block']==b)))
