"""Build the multi-page CEDAR circuit: python3 build_pages.py out.cdl"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages import ORDER
out = sys.argv[1]; base = 1; frags = []
for p in ORDER:
    f = '/tmp/_frag_%s.json' % p
    env = dict(os.environ, PAGE=p, ID_BASE=str(base))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'emit_paged.py'), f], env=env, check=True)
    d = json.load(open(f)); frags.append(d); base = d['nid'] + 1
fmt = lambda v: '%g' % round(v, 3)
res = ['<circuit>', '<CurrentPage>0</CurrentPage>']
for i in range(10):
    res.append('<page %d>' % i)
    if i < len(frags):
        d = frags[i]; v = d['view']
        res.append('<PageViewport>%s,%s,%s,%s</PageViewport>' % tuple(fmt(x) for x in v))
        res += d['gates'] + d['wires']
    else:
        res.append('<PageViewport>0,47.2715,560.754,-231.496</PageViewport>')
    res[-1] += '</page %d>' % i
res[-1] += '</circuit>'
open(out, 'w').write('\n'.join(res) + '\n')
print('wrote', out, [len(f['gates']) for f in frags])
