import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import design as D
COMB=D.COMB; FFS=D.FFS
def run(H, up, steps_cycles=40, ffdelay=1):
    inp=dict(RUN=1,UP=up,RST=0,LOAD=0,L2=0,L1=0,L0=0,BLK=0,SPD=1)
    st={x['out']:0 for x in FFS}
    v=D.settle(st,inp)  # settled start
    v['CLK']=0
    seq=[]; pend=[]
    T=2*H*steps_cycles
    for t in range(1,T):
        clk=1 if (t//H)%2==1 else 0
        rising = clk==1 and v['CLK']==0
        new=dict(v); new['CLK']=clk
        for x in COMB:
            try: new[x['out']]=D.evalgate(x,v)
            except KeyError: pass
        if rising:
            for x in FFS: pend.append((t+ffdelay-1,x['out'],v[x['ins'][0]]))
            seq.append('%X'%(v['H3']*8+v['H2']*4+v['H1']*2+v['H0']))
        for p in [p for p in pend if p[0]<=t]:
            new[p[1]]=p[2]; pend.remove(p)
        v=new
    return ''.join(seq)
exp={1:'0136F050'*5,0:'0050F631'*5}
for H in [10,8,6,5,4,3,2,1]:
    r=[]
    for up in (1,0):
        s=run(H,up)
        e=exp[up]
        # sequence sampled at edges = digit before edge; drop first, find cycle
        ok = s[1:33]==(e*2)[1:33] if up else s[1:33]==(e*2)[1:33]
        r.append(('OK' if ok else 'FAIL '+s[:20]))
    print(H, r)
