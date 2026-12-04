import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tables as T
from minimize import minimize
def cost(exprs):
    ands=ors=lits=0; fan={}
    for e in exprs:
        terms=e.split(' + ')
        for t in terms:
            n=sum(ch.isalpha() and ch!="'" and not ch.isdigit() for ch in t.replace('D3','X').replace('D2','X').replace('D1','X').replace('D0','X'))
            lits+=n
            if n>1: ands+=1
        if len(terms)>1: ors+=1
    return ands,ors,lits
full=[minimize([v for v in range(16) if T.SEG[v][s]=='1'],[],4,['D3','D2','D1','D0'])[0] for s in range(7)]
used=sorted(set(T.ID)); dc=[v for v in range(16) if v not in used]
dcx=[minimize([v for v in used if T.SEG[v][s]=='1'],dc,4,['D3','D2','D1','D0'])[0] for s in range(7)]
idx=[minimize([i for i in range(8) if T.SEG[T.ID[i]][s]=='1'],[],3,'ABC')[0] for s in range(7)]
for n,e in [('full16',full),('dontcare',dcx),('index',idx)]: print(n,'AND terms,OR gates,literals =',cost(e))
