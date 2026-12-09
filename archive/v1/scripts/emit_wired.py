"""Emit a fully wired CEDAR .cdl (no junction tags) for the student-ID counter.
Layout: gates in columns flowing left->right; each net gets vertical trunks in the
channel left of every column it feeds; nets that skip columns or feed back run on
routing rows above (top) or below (bottom) the gates.
Usage: python3 emit_wired.py out.cdl
"""
import sys, os, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import G

# ---------- pins (dx,dy) at angle 0 ----------
PIN = {
 'AA_AND2': {'IN_0': (-3, 1), 'IN_1': (-3, -1), 'OUT': (3, 0)},
 'AE_OR2': {'IN_0': (-3, 1), 'IN_1': (-3, -1), 'OUT': (3, 0)},
 'AI_XOR2': {'IN_0': (-3, 1), 'IN_1': (-3, -1), 'OUT': (3, 0)},
 'AA_AND3': {'IN_0': (-3, 2), 'IN_1': (-3, 0), 'IN_2': (-3, -2), 'OUT': (3, 0)},
 'AE_SMALL_INVERTER': {'IN_0': (-2, 0), 'OUT_0': (2, 0)},
 'AA_MUX_2x1': {'IN_0': (-2, -1), 'IN_1': (-2, 1), 'SEL_0': (0, 2.5), 'OUT': (2, 0)},
 'AE_DFF_LOW': {'IN_0': (-3, 2), 'clock': (-3, -1), 'OUT_0': (3, 2)},
 'AA_TOGGLE': {'OUT_0': (2, 0)}, 'BB_CLOCK': {'CLK': (4, 0)}, 'FF_GND': {'OUT_0': (0, 1)},
 'GE_LED_DISPLAY_4BIT': {'IN_0': (-3, -1), 'IN_1': (-3, 0), 'IN_2': (-3, 1), 'IN_3': (-3, 2)},
}
OUTPIN = {'AE_SMALL_INVERTER': 'OUT_0', 'AE_DFF_LOW': 'OUT_0', 'AA_TOGGLE': 'OUT_0', 'BB_CLOCK': 'CLK', 'FF_GND': 'OUT_0'}
HEIGHT = {'AA_TOGGLE': 4, 'BB_CLOCK': 4, 'AE_SMALL_INVERTER': 3, 'AA_AND2': 4, 'AE_OR2': 4, 'AI_XOR2': 4,
          'AA_AND3': 6, 'AA_MUX_2x1': 7, 'AE_DFF_LOW': 7, 'GE_LED_DISPLAY_4BIT': 9, 'FF_GND': 3}
CENTER_OFF = {'AE_DFF_LOW': 0.5, 'GE_LED_DISPLAY_4BIT': 0.5, 'AA_MUX_2x1': 1, 'FF_GND': -0.5}
PARAMS = {
 'AE_DFF_LOW': ['<gparam>angle 0.0</gparam>', '<lparam>CURRENT_VALUE 0</lparam>', '<lparam>INPUT_BITS 1</lparam>', '<lparam>NO_HOLD true</lparam>', '<lparam>SYNC_CLEAR false</lparam>', '<lparam>SYNC_LOAD true</lparam>', '<lparam>SYNC_SET false</lparam>'],
 'AA_TOGGLE': ['<gparam>CLICK_BOX -0.76,-0.76,0.76,0.76</gparam>', '<gparam>angle 0.0</gparam>', '<lparam>OUTPUT_BITS 1</lparam>', '<lparam>OUTPUT_NUM 0</lparam>'],
 'BB_CLOCK': ['<gparam>angle 0.0</gparam>', '<lparam>HALF_CYCLE 10</lparam>'],
 'FF_GND': ['<gparam>angle 0.0</gparam>', '<lparam>OUTPUT_BITS 1</lparam>', '<lparam>OUTPUT_NUM 0</lparam>'],
 'GE_LED_DISPLAY_4BIT': ['<gparam>VALUE_BOX -1.9,-2.9,1.9,3.9</gparam>', '<gparam>angle 0.0</gparam>', '<lparam>CURRENT_VALUE 0</lparam>', '<lparam>INPUT_BITS 4</lparam>', '<lparam>NO_HOLD true</lparam>', '<lparam>SYNC_LOAD false</lparam>', '<lparam>UNKNOWN_OUTPUTS false</lparam>'],
 'AE_SMALL_INVERTER': ['<gparam>angle 0.0</gparam>', '<lparam>DEFAULT_DELAY 1</lparam>', '<lparam>INPUT_BITS 1</lparam>'],
 'AA_MUX_2x1': ['<gparam>angle 0.0</gparam>', '<lparam>INPUT_BITS 2</lparam>'],
}
def params(t):
    if t in PARAMS: return PARAMS[t]
    return ['<gparam>angle 0.0</gparam>', '<lparam>INPUT_BITS %s</lparam>' % t[-1]]

# ---------- placement spec ----------
byout = {x['out']: x for x in G if x['out']}
disp = [x for x in G if x['type'] == 'GE_LED_DISPLAY_4BIT']
FF = {n: byout[n] for n in ('P0', 'P1', 'Q0', 'Q1', 'Q2')}
YA, YB = 0, -26           # band tops
COLS = [  # (band A list, band B list) top->bottom ; strings are net names of drivers
 (['RUN', 'UP', 'SPD', 'BLK', 'RST', 'LOAD', 'L2', 'L1', 'L0', 'CLK'], []),
 (['nP0', 'dP1', 'nRUN'], ['nUP', 'X0', 'UPC', 'nQ0', 'nQ1', 'nQ2', 'nRST']),
 (['P0', 'P1', 'BW'], ['EQ0', 'DNC']),
 (['TICK', 'BLANK'], ['C2']),
 (['FAST', 'ON'], []),
 (['CE'], []),
 ([], ['N0', 'T1', 'T2']),
 ([], ['N1', 'N2']),
 ([], ['M0', 'M1', 'M2']),
 ([], ['D0n', 'D1n', 'D2n']),
 ([], ['Q0', 'Q1', 'Q2']),
 ([], ['H3', 't2a', 't2b', 't1a', 'AB']),
 ([], ['H2', 'H1', 'H0']),
 ([], ['nH0', 'nH3', 'nH2', 'H21']),
 ([], ['sa', 'dd', 'se', 'sf']),
 ([], ['sd']),
 ([], ['SEG_a', 'SEG_b', 'SEG_c', 'SEG_d', 'SEG_e', 'SEG_f', 'SEG_g', 'GND']),
 ([], ['#LED', '#DISP_ID', '#DISP_POS']),
]
BLOCKS = [  # title, column range, band
 ('CONTROL', 0, 0, 'A'), ('PRESCALER /4 + RUN (PAUSE)', 1, 5, 'A'),
 ('UP/DOWN NEXT STATE', 1, 7, 'B'), ('LOAD / RESET', 8, 9, 'B'), ('STATE FF', 10, 10, 'B'),
 ('ID DIGIT DECODER', 11, 12, 'B'), ('7-SEG DECODER', 13, 15, 'B'), ('BLINK GATE', 16, 16, 'B'),
 ('DISPLAY', 17, 17, 'B')]

LED_FEED = {'b': 3, 'a': 0, 'f': -2, 'g': -8, 'e': -10, 'd': -16, 'c': -19}  # relative to Y0

# items: dict key -> {'type','col','y','pins':{pin:(x,y)}, 'gate':x}
items = []
for c, (la, lb) in enumerate(COLS):
    for band, lst, ytop in (('A', la, YA), ('B', lb, YB if la else YA)):
        y = ytop
        for name in lst:
            if name == '#LED':
                items.append(dict(kind='led', col=c, top=y)); y -= 27; continue
            if name.startswith('#DISP'):
                g = disp[0] if name == '#DISP_ID' else disp[1]
                h = HEIGHT[g['type']]; items.append(dict(kind='gate', g=g, col=c, cy=y - h / 2 + CENTER_OFF.get(g['type'], 0), band=band)); y -= h + 1; continue
            g = byout[name]; h = HEIGHT[g['type']]
            items.append(dict(kind='gate', g=g, col=c, cy=y - h / 2 + CENTER_OFF.get(g['type'], 0), band=band))
            y -= h + (2 if band == 'A' and c == 0 else 1)

# ---------- nets ----------
def sinks_of(g):
    t = g['type']
    if t == 'AE_DFF_LOW': return [('IN_0', g['ins'][0]), ('clock', g['clk'])]
    if t == 'AA_MUX_2x1': return [('IN_0', g['ins'][0]), ('IN_1', g['ins'][1]), ('SEL_0', g['sel'])]
    return [('IN_%d' % i, n) for i, n in enumerate(g['ins'])]

NCOL = len(COLS)
# provisional: column x unknown; compute relative pin offsets first
nets = {}  # name -> {'drv':(item,pin), 'sinks':[(item,pin)]}
for it in items:
    if it['kind'] == 'led':
        for s in LED_FEED: nets.setdefault('SEG_' + s, {'sinks': []})['sinks'].append((it, 'feed_' + s))
        continue
    g = it['g']
    if g['out'] and g['type'] != 'GE_LED_DISPLAY_4BIT':
        nets.setdefault(g['out'], {'sinks': []})['drv'] = (it, OUTPIN.get(g['type'], 'OUT'))
    for p, n in sinks_of(g): nets.setdefault(n, {'sinks': []})['sinks'].append((it, p))

def pin_rel(it, p):
    if it['kind'] == 'led':
        return (-3, it['top'] - 3 + LED_FEED[p[5:]])  # absolute y; x relative to column center
    dx, dy = PIN[it['g']['type']][p]
    return (dx, it['cy'] + dy)

# ---------- decide net topology ----------
for n, d in nets.items():
    di, dp = d['drv']; cd = di['col']
    scols = sorted(set(si['col'] for si, _ in d['sinks']))
    d['scols'] = scols
    d['direct'] = scols == [cd + 1]
    ys = [pin_rel(di, dp)[1]] + [pin_rel(si, sp)[1] for si, sp in d['sinks']]
    if not d['direct']:
        d['ys'] = ys
YMAX = max(it['cy'] + 3 if it['kind'] == 'gate' else it['top'] for it in items)
YMIN = min(it['cy'] - 5 if it['kind'] == 'gate' else it['top'] - 25 for it in items)
for n, d in nets.items():
    if not d['direct']:
        ys = d['ys']; d['side'] = 'top' if sum(YMAX - y for y in ys) < sum(y - YMIN for y in ys) else 'bot'
# slots per channel (channel k is left of column k)
chan = {k: [] for k in range(NCOL + 1)}
for n, d in nets.items():
    cd = d['drv'][0]['col']
    for k in d['scols']: chan[k].append((n, 'trunk'))
    if not d['direct'] and (cd + 1) not in d['scols']: chan[cd + 1].append((n, 'riser'))

def build(order_seed=0, colx=None):
    rnd = random.Random(order_seed)
    slotx = {}
    # column x positions
    cx = []; x = 0
    for k in range(NCOL):
        slots = list(chan[k]); rnd.shuffle(slots)
        if k == 0: x = 0
        else:
            left = cx[-1] + (4 if k - 1 == 0 else 3) + 1.5
            for i, s in enumerate(slots): slotx[(k,) + s] = left + i
            x = left + len(slots) + 0.5 + 3
        cx.append(x)
    return cx, slotx

def absp(it, p, cx):
    dx, y = pin_rel(it, p)
    return (cx[it['col']] + dx, y)

def route(cx, slotx):
    rows_top = [n for n, d in nets.items() if not d['direct'] and d['side'] == 'top']
    rows_bot = [n for n, d in nets.items() if not d['direct'] and d['side'] == 'bot']
    ymax = max(it['cy'] + 3 if it['kind'] == 'gate' else it['top'] for it in items)
    ymin = min(it['cy'] - 5 if it['kind'] == 'gate' else it['top'] - 25 for it in items)
    rowy = {}
    for i, n in enumerate(sorted(rows_top, key=lambda n: -nets[n]['drv'][0]['col'])): rowy[n] = ymax + 2 + i
    for i, n in enumerate(sorted(rows_bot, key=lambda n: nets[n]['drv'][0]['col'])): rowy[n] = ymin - 2 - i
    W = {}
    for n, d in nets.items():
        segs = []  # ('h',y,x1,x2,[conns]) / ('v',x,y1,y2,[conns])
        di, dp = d['drv']; xd, yd = absp(di, dp, cx); cd = di['col']
        dconn = (di, dp)
        if di['g']['type'] == 'FF_GND':
            # pin on top: go up 1 then right
            segs.append(['v', xd, yd, yd + 1, [dconn]]); yd = yd + 1; dconn = None
        trunks = {k: slotx[(k, n, 'trunk')] for k in d['scols']}
        for k in d['scols']:
            ys = []
            for si, sp in d['sinks']:
                if si['col'] != k: continue
                px, py = absp(si, sp, cx)
                conn = (si, sp)
                if sp == 'SEL_0':
                    hy = py + 1.2
                    segs.append(['h', hy, trunks[k], px, []]); segs.append(['v', px, py, hy, [conn]]); ys.append(hy)
                else:
                    segs.append(['h', py, trunks[k], px, [conn]]); ys.append(py)
            if d['direct']: ys.append(yd)
            else: ys.append(rowy[n])
            segs.append(['v', trunks[k], min(ys), max(ys), []])
        if d['direct']:
            segs.append(['h', yd, xd, trunks[cd + 1], [dconn] if dconn else []])
        else:
            rx = trunks.get(cd + 1, slotx.get((cd + 1, n, 'riser')))
            segs.append(['h', yd, xd, rx, [dconn] if dconn else []])
            if rx not in trunks.values():
                segs.append(['v', rx, min(yd, rowy[n]), max(yd, rowy[n]), []])
            else:
                # extend that trunk to cover driver y
                for s in segs:
                    if s[0] == 'v' and s[1] == rx: s[2] = min(s[2], yd); s[3] = max(s[3], yd)
            xs = [rx] + list(trunks.values())
            segs.append(['h', rowy[n], min(xs), max(xs), []])
        W[n] = segs
    return W, rowy

def conflicts(W):
    hs = []
    for n, segs in W.items():
        for s in segs:
            if s[0] == 'h': hs.append((s[1], min(s[2], s[3]), max(s[2], s[3]), n))
    bad = 0
    hs.sort()
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if hs[j][0] != hs[i][0]: break
            if hs[j][3] != hs[i][3] and hs[j][1] < hs[i][2] and hs[i][1] < hs[j][2]: bad += 1
    vs = []
    for n, segs in W.items():
        for s in segs:
            if s[0] == 'v': vs.append((s[1], min(s[2], s[3]), max(s[2], s[3]), n))
    vs.sort()
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if vs[j][0] != vs[i][0]: break
            if vs[j][3] != vs[i][3] and vs[j][1] < vs[i][2] and vs[i][1] < vs[j][2]: bad += 1
    # a horizontal ending exactly on another net's vertical looks like a junction
    for (y, x1, x2, n) in hs:
        for (x, y1, y2, m) in vs:
            if m != n and y1 <= y <= y2 and (abs(x - x1) < 1e-9 or abs(x - x2) < 1e-9): bad += 1
    return bad

best = None
for seed in range(400):
    cx, slotx = build(seed)
    W, rowy = route(cx, slotx)
    b = conflicts(W)
    if best is None or b < best[0]: best = (b, seed, cx, slotx, W, rowy)
    if b == 0: break
bad, seed, cx, slotx, W, rowy = best
print('conflicts', bad, 'seed', seed, 'width', cx[-1], file=sys.stderr)

# ---------- emit ----------
nid = [1]
def new(): nid[0] += 1; return nid[0]
fmt = lambda v: ('%g' % round(v, 3))
gates = []; wires = []
def addgate(typ, pos, ins, outs, extra=None):
    gid = new()
    s = ['<gate>', '<ID>%d</ID>' % gid, '<type>%s</type>' % typ, '<position>%s,%s</position>' % (fmt(pos[0]), fmt(pos[1]))]
    for p, w in ins: s += ['<input>', '<ID>%s</ID>%d </input>' % (p, w)]
    for p, w in outs: s += ['<output>', '<ID>%s</ID>%d </output>' % (p, w)]
    s += (extra or params(typ)); s[-1] += '</gate>'
    gates.append('\n'.join(s)); return gid
def label(x, y, text, h=1.5):
    addgate('AA_LABEL', (x, y), [], [], ['<gparam>LABEL_TEXT %s</gparam>' % text, '<gparam>TEXT_HEIGHT %g</gparam>' % h, '<gparam>angle 0.0</gparam>'])

wid = {n: new() for n in nets}
# gates
gid_of = {}
for it in items:
    if it['kind'] == 'led': continue
    g = it['g']; t = g['type']; X = cx[it['col']]; Y = it['cy']
    ins = [(p, wid[n]) for p, n in sinks_of(g)]
    outs = [(OUTPIN.get(t, 'OUT'), wid[g['out']])] if g['out'] and t != 'GE_LED_DISPLAY_4BIT' else []
    ex = None
    if t == 'AA_TOGGLE' and g['out'] in ('RUN', 'UP'): ex = [q.replace('OUTPUT_NUM 0', 'OUTPUT_NUM 1') for q in PARAMS['AA_TOGGLE']]
    gid_of[id(it)] = addgate(t, (X, Y), ins, outs, ex)
# LED "8": 3 LEDs per segment; extra segments joined to the SEG nets
led = [it for it in items if it['kind'] == 'led'][0]
X0 = cx[led['col']] + 2; Y0 = led['top'] - 3
def ledgate(X, Y, w, ang):
    return addgate('GA_LED', (X, Y), [('N_in0', w)], [], ['<gparam>LED_BOX -0.76,-0.76,0.76,0.76</gparam>', '<gparam>angle %.1f</gparam>' % ang])
for s in 'abcdefg':
    n = 'SEG_' + s; w = wid[n]; fx = X0 - 5; fy = Y0 + LED_FEED[s]
    if s in 'agd':
        Y = fy; gl = [ledgate(X0 + dx, Y, w, 0) for dx in (2, 4, 6)]
        W[n].append(['h', Y, fx, X0 + 5, [('gid', g_, 'N_in0') for g_ in gl]])
    else:
        top = Y0 - (2 if s in 'fb' else 10); ys = [top, top - 2, top - 4]
        if s in 'fe': px = X0 - 1; gl = [ledgate(X0, y, w, 0) for y in ys]
        else: px = X0 + 9; gl = [ledgate(X0 + 8, y, w, 180) for y in ys]
        W[n].append(['h', fy, fx, px, []])
        W[n].append(['v', px, min(ys + [fy]), max(ys + [fy]), [('gid', g_, 'N_in0') for g_ in gl]])

def conn_xml(c):
    if c[0] == 'gid': return ['<connection>', '<GID>%d</GID>' % c[1], '<name>%s</name></connection>' % c[2]]
    it, p = c
    if it['kind'] == 'led': return []
    return ['<connection>', '<GID>%d</GID>' % gid_of[id(it)], '<name>%s</name></connection>' % p]

for n, segs in W.items():
    segs = [s for s in segs if not (s[0] == 'h' and abs(s[2] - s[3]) < 1e-9 and not s[4]) and not (s[0] == 'v' and abs(s[2] - s[3]) < 1e-9 and not s[4])]
    for s in segs:
        if s[0] == 'h': s[2], s[3] = min(s[2], s[3]), max(s[2], s[3])
        else: s[2], s[3] = min(s[2], s[3]), max(s[2], s[3])
    out = ['<wire>', '<ID>%d</ID>' % wid[n], '<shape>']
    for i, s in enumerate(segs):
        sid = i + 1
        inter = []
        for j, t in enumerate(segs):
            if t[0] == s[0]: continue
            h, v = (s, t) if s[0] == 'h' else (t, s)
            if h[2] - 1e-9 <= v[1] <= h[3] + 1e-9 and v[2] - 1e-9 <= h[1] <= v[3] + 1e-9:
                inter.append((v[1] if s[0] == 'h' else h[1], j + 1))
        if s[0] == 'h':
            out += ['<hsegment>', '<ID>%d</ID>' % sid, '<points>%s,%s,%s,%s</points>' % (fmt(s[2]), fmt(s[1]), fmt(s[3]), fmt(s[1]))]
        else:
            out += ['<vsegment>', '<ID>%d</ID>' % sid, '<points>%s,%s,%s,%s</points>' % (fmt(s[1]), fmt(s[2]), fmt(s[1]), fmt(s[3]))]
        for c in s[4]:
            if c: out += conn_xml(c)
        for v, j in inter: out.append('<intersection>%s %d</intersection>' % (fmt(v), j))
        out[-1] += '</hsegment>' if s[0] == 'h' else '</vsegment>'
    out[-1] += '</shape></wire>'
    wires.append('\n'.join(out))

# labels: switch names, net names at driver outputs, block titles
for it in items:
    if it['kind'] != 'gate': continue
    g = it['g']; t = g['type']; X = cx[it['col']]; Y = it['cy']
    if t == 'AA_TOGGLE': label(X - 4.5, Y, g['out'], 1.5)
    elif t == 'BB_CLOCK': label(X - 4.5, Y, 'CLK', 1.5)
    elif t == 'GE_LED_DISPLAY_4BIT':
        label(X, Y + 5.2, 'ID DIGIT' if g is disp[0] else 'POSITION', 1.2)
    elif g['out'] and t != 'FF_GND':
        dx, dy = PIN[t][OUTPIN.get(t, 'OUT')]
        label(X + dx + 1.6, Y + dy + 0.9, g['out'], 1)
label(X0 + 4, Y0 - 22, '7-SEG LED', 1.2)
ytop = max(rowy.values()) + 3 if rowy else 6
for title, c1, c2, band in BLOCKS:
    xm = (cx[c1] + cx[c2]) / 2
    y = (YA + 2.5) if (band == 'A' or not COLS[c1][0]) else (YB + 2.5)
    label(xm, y, title, 1.6)

minx = -10; maxx = cx[-1] + 20
maxy = max(rowy.values()) + 3 if rowy else 5; miny = min(rowy.values()) - 3 if rowy else -80
VIEW = os.environ.get('VIEW')
if VIEW:
    c1, c2 = map(int, VIEW.split(','))
    minx = cx[c1] - (12 if c1 else 8); maxx = cx[c2] + 8
    if os.environ.get('VY'):
        maxy, miny = map(float, os.environ['VY'].split(','))
res = ['<circuit>', '<CurrentPage>0</CurrentPage>', '<page 0>', '<PageViewport>%s,%s,%s,%s</PageViewport>' % (fmt(minx), fmt(maxy), fmt(maxx), fmt(miny))] + gates + wires
res[-1] += '</page 0>'
for p in range(1, 10): res += ['<page %d>' % p, '<PageViewport>0,47.2715,560.754,-231.496</PageViewport></page %d>' % p]
res[-1] += '</circuit>'
open(sys.argv[1], 'w').write('\n'.join(res) + '\n')
print(len(gates), 'gates', len(wires), 'wires', 'rows top/bot', sum(1 for n in nets if not nets[n]['direct'] and nets[n]['side'] == 'top'), sum(1 for n in nets if not nets[n]['direct'] and nets[n]['side'] == 'bot'), file=sys.stderr)
