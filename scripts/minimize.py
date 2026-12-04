import itertools
def cubes(n):
    for c in itertools.product('01-', repeat=n): yield ''.join(c)
def covers(c, m, n):
    b=format(m,'0%db'%n); return all(x=='-' or x==y for x,y in zip(c,b))
def minimize(on, dc, n, names):
    allowed=set(on)|set(dc)
    imps=[c for c in cubes(n) if all(covers(c,m,n)<=0 or m in allowed for m in range(2**n)) and any(covers(c,m,n) for m in on)]
    # prime only
    def sub(a,b): return a!=b and all(y=='-' or x==y for x,y in zip(a,b))
    primes=[c for c in imps if not any(sub(c,d) for d in imps)]
    best=None
    for k in range(1,len(primes)+1):
        for combo in itertools.combinations(primes,k):
            if all(any(covers(c,m,n) for c in combo) for m in on):
                lit=sum(n-c.count('-') for c in combo)
                if best is None or lit<best[0]: best=(lit,combo)
        if best: break
    if not on: return '0',[]
    terms=[]
    for c in best[1]:
        t=''.join(names[i]+("'" if v=='0' else '') for i,v in enumerate(c) if v!='-')
        terms.append(t or '1')
    return ' + '.join(terms), best[1]
