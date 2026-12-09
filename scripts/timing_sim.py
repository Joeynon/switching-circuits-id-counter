"""Unit-delay timing simulation of the v2 netlist (every gate = 1 time unit, FF = 1).
Checks the counting sequence (rising CLK) and the marquee (captured on SCLK rising = CLK falling while CE=1)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
def run(H, up, mode, cycles=40):
    inp=dict(RUN=1,UP=up,RST=0,LOAD=0,L2=0,L1=0,L0=0,BLK=0,SPD=1,CMP1=0,INC=0,CMP2=0); inp.update(mode)
    st={x['out']:0 for x in D.FFS+D.MFFS}
    v=D.settle(st,inp); v['CLK']=0
    seq=[]; pend=[]; ps=v['SCLK']
    for t in range(1,2*H*cycles):
        clk=1 if (t//H)%2==1 else 0
        new=dict(v); new['CLK']=clk
        for x in D.COMB: new[x['out']]=D.evalgate(x,v)
        if clk and not v['CLK']:
            for x in D.FFS: pend.append((t,x['out'],v[x['ins'][0]]))
            seq.append('%X'%sum(v['Y%d'%r]<<r for r in range(4)))
        if v['SCLK'] and not ps:
            for x in D.MFFS: pend.append((t,x['out'],v[x['ins'][0]]))
        ps=v['SCLK']
        for p in [p for p in pend if p[0]<=t]: new[p[1]]=p[2]; pend.remove(p)
        v=new
    mq=''.join('%X'%sum(v['M%d%d'%(k,r)]<<r for r in range(4)) for k in range(7,-1,-1))
    return ''.join(seq), mq
ID=[0,1,3,6,15,0,5,0]
F={'ID':lambda d:d,"1's":lambda d:d^15,'+1':lambda d:(d+1)&15,"2's":lambda d:((d^15)+1)&15}
MODE={'ID':{},"1's":dict(CMP1=1),'+1':dict(INC=1),"2's":dict(CMP2=1)}
print('HALF_CYCLE  count(up/down)  marquee(ID,1s,+1,2s)')
for H in [12,10,8,7,6,5,4,3]:
    res=[]
    for up in (1,0):
        s,_=run(H,up,{})
        e=''.join('%X'%ID[(i if up else -i)%8] for i in range(40))
        res.append('OK' if s[1:33]==e[1:33] else 'FAIL')
    for m in MODE:
        s,mq=run(H,1,MODE[m])
        # marquee should hold the last 8 displayed values; newest = value shown before the last rising edge
        last=s[-8:]
        res.append('OK' if mq==last else 'FAIL(%s vs %s)'%(mq,last))
    print(H, res)
