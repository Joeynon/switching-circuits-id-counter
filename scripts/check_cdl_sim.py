import re,sys,collections
def load(f):
    s=open(f).read(); G=[]
    for p,b in re.findall(r'<page (\d+)>(.*?)</page \1>',s,re.S):
        for g in re.findall(r'<gate>(.*?)</gate>',b,re.S):
            t=re.search(r'<type>(\w+)',g).group(1)
            pos=tuple(float(v) for v in re.search(r'<position>([^<]*)',g).group(1).split(','))
            pins={pin:int(w) for kind,pin,w in re.findall(r'<(input|output)>\s*<ID>(\w+)</ID>(\d+)',g)}
            j=re.search(r'JUNCTION_ID ([^<]*)',g); o=re.search(r'OUTPUT_NUM (\d)',g)
            G.append(dict(t=t,page=int(p),pos=pos,pins=pins,jid=j and j.group(1),init=o and int(o.group(1))))
    # union junction nets
    par={}
    def f_(x):
        while par.get(x,x)!=x: x=par[x]
        return x
    byj=collections.defaultdict(list)
    for g in G:
        if g['jid']: byj[g['jid']].append(g['pins']['IN_0'])
    for ws in byj.values():
        for w in ws[1:]: par[f_(w)]=f_(ws[0])
    for g in G: g['pins']={k:f_(v) for k,v in g['pins'].items()}
    return G
class Sim:
    def __init__(s,G,sw):
        s.G=G; s.v=collections.defaultdict(int); s.tog=[g for g in G if g['t']=='AA_TOGGLE']
        s.ff=[g for g in G if g['t']=='AE_DFF_LOW']; s.comb=[g for g in G if g['t'] in('AE_SMALL_INVERTER','AI_XOR2','AA_AND3','AA_AND2','AE_OR2','AA_MUX_2x1','FF_GND')]
        s.clk=[g for g in G if g['t']=='BB_CLOCK'][0]
        # toggles ordered by page0 position: assign by label order (y desc, x)
        s.state={id(g):0 for g in s.ff}; s.sw=sw
    def settle(s):
        for g in s.tog: s.v[g['pins']['OUT_0']]=s.sw.get(g['name'],0)
        for g in s.ff: s.v[g['pins']['OUT_0']]=s.state[id(g)]
        for it in range(200):
            ch=False
            for g in s.comb:
                p=g['pins']; t=g['t']; V=s.v
                if t=='AE_SMALL_INVERTER': o=1-V[p['IN_0']]; out=p['OUT_0']
                elif t=='FF_GND': o=0; out=p['OUT_0']
                else:
                    out=p['OUT']
                    if t=='AI_XOR2': o=V[p['IN_0']]^V[p['IN_1']]
                    elif t=='AA_AND2': o=V[p['IN_0']]&V[p['IN_1']]
                    elif t=='AA_AND3': o=V[p['IN_0']]&V[p['IN_1']]&V[p['IN_2']]
                    elif t=='AE_OR2': o=V[p['IN_0']]|V[p['IN_1']]
                    else: o=V[p['IN_1']] if V[p['SEL_0']] else V[p['IN_0']]
                if V[out]!=o: V[out]=o; ch=True
            if not ch: return
        raise Exception('no settle')
    def half(s,c):
        prev={id(g):s.v[g['pins']['clock']] for g in s.ff}
        s.v[s.clk['pins']['CLK']]=c
        s.settle()
        for _ in range(5):
            edge=[g for g in s.ff if s.v[g['pins']['clock']] and not prev[id(g)]]
            prev={id(g):s.v[g['pins']['clock']] for g in s.ff}
            if not edge: break
            new={id(g):s.v[g['pins']['IN_0']] for g in edge}
            s.state.update(new); s.settle()
    def disps(s):
        D=[g for g in s.G if g['t']=='GE_LED_DISPLAY_4BIT']
        D.sort(key=lambda g:(g['page'],-g['pos'][1]//20,g['pos'][0]))
        return [(g['page'],'%X'%sum(s.v[g['pins']['IN_%d'%i]]<<i for i in range(4))) for g in D]
def name_toggles(G,f):
    # toggle names from labels: nearest AA_LABEL to the left on page 0
    s=open(f).read(); labs=[]
    pg0=re.search(r'<page 0>(.*?)</page 0>',s,re.S).group(1)
    for g in re.findall(r'<gate>(.*?)</gate>',pg0,re.S):
        if 'AA_LABEL' in g:
            pos=tuple(float(v) for v in re.search(r'<position>([^<]*)',g).group(1).split(','))
            labs.append((pos,re.search(r'LABEL_TEXT ([^<]*)',g).group(1).strip()))
    for g in G:
        if g['t']=='AA_TOGGLE':
            x,y=g['pos']; g['name']=min(labs,key=lambda l:abs(l[0][1]-y)*10+abs(l[0][0]-(x-4.5)))[1]
def run(f,sw,cycles):
    G=load(f); name_toggles(G,f); S=Sim(G,sw)
    for c in range(cycles): S.half(1); S.half(0)
    return S.disps()
if __name__=='__main__':
    base=dict(RUN=1,UP=1)
    for sw in [dict(base,SPD=1),dict(base,SPD=1,G0=1,G2=1),dict(base,UP=0,SPD=1,DO=1),dict(base,CMP2=1),dict(base,NC=1,NV3=1,NV0=1,SPD=1,G1=1)]:
        for f in sys.argv[1:]:
            d=run(f,sw,37)
            print(f[-12:],sw,' '.join(''.join(v for p,v in d if p==k) for k in range(10)))
