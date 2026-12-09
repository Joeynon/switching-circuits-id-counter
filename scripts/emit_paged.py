"""Emit a fully wired CEDAR .cdl (no junction tags) for the student-ID counter.
Layout: gates in columns flowing left->right; each net gets vertical trunks in the
channel left of every column it feeds; nets that skip columns or feed back run on
routing rows above (top) or below (bottom) the gates.
Paged version: PAGE=<key> ID_BASE=<n> python3 emit_paged.py frag.json   (see build_pages.py)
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
 'DA_FROM': {'IN_0': (-2, 0)}, 'DE_TO': {'IN_0': (-2, 0)},
}
OUTPIN = {'AE_SMALL_INVERTER': 'OUT_0', 'AE_DFF_LOW': 'OUT_0', 'AA_TOGGLE': 'OUT_0', 'BB_CLOCK': 'CLK', 'FF_GND': 'OUT_0', 'DA_FROM': 'IN_0'}
HEIGHT = {'AA_TOGGLE': 4, 'BB_CLOCK': 4, 'AE_SMALL_INVERTER': 3, 'AA_AND2': 4, 'AE_OR2': 4, 'AI_XOR2': 4,
          'AA_AND3': 6, 'AA_MUX_2x1': 7, 'AE_DFF_LOW': 7, 'GE_LED_DISPLAY_4BIT': 9, 'FF_GND': 3, 'DA_FROM': 2, 'DE_TO': 2}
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
DISPN = {x['name']: x for x in disp}
FF = {n: byout[n] for n in ('P0', 'P1', 'Q0', 'Q1', 'Q2')}
YA, YB = 0, -26           # band tops
_seg = [x for x in G if x['block'] == 'seg']
_prods = [x['out'] for x in _seg if x['type'].startswith('AA_AND')]
_ors = [x for x in _seg if x['type'] == 'AE_OR2']
_olvl = {}
for x in _ors:  # OR tree level (1 = fed only by product terms)
    _olvl[x['out']] = 1 + max(_olvl.get(n, 0) for n in x['ins'])
_half = (len(_prods) + 1) // 2
from pages import PAGES
PAGE = os.environ['PAGE']; SPEC = PAGES[PAGE](_prods, _olvl, _half)
COLS = SPEC['cols']; BLOCKS = SPEC['blocks']; PAGE_TITLE = SPEC['title']

# 8-digit marquee geometry (relative to its column x / top y)
MQ_S = 14                 # stage pitch
MQ_FEED = {'SCLK': 0, 'Y0': -5, 'Y1': -4, 'Y2': -3, 'Y3': -2}
MQ_ROW = lambda r: -10 - 9 * r          # DFF centre y of bit r
MQ_DISP = -47
MQ_W = 8 + 7 * MQ_S + 12

LED_FEED = {'b': 3, 'a': 0, 'f': -2, 'g': -8, 'e': -10, 'd': -16, 'c': -19}  # relative to Y0

# items: dict key -> {'type','col','y','pins':{pin:(x,y)}, 'gate':x}
items = []
for c, (la, lb) in enumerate(COLS):
    for band, lst, ytop in (('A', la, YA), ('B', lb, YB if la else YA)):
        y = ytop
        for name in lst:
            if name[:3] in ('TI:', 'TO:'):
                net = name[3:]; tin = name[:2] == 'TI'
                g = dict(type='DA_FROM' if tin else 'DE_TO', out=net if tin else None, ins=[] if tin else [net], block='tag', jid=net)
                th = SPEC.get('tagh', 2); items.append(dict(kind='gate', g=g, col=c, cy=y - th / 2, band=band)); y -= th + (1 if th == 2 else 2); continue
            if name in ('#MQ', '#MQ2'):
                items.append(dict(kind='mq', col=c, top=y, src='Y' if name == '#MQ' else 'R', pfx='M' if name == '#MQ' else 'S')); continue
            if name == '#LED':
                items.append(dict(kind='led', col=c, top=y)); y -= 27; continue
            if name.startswith('#DISP'):
                g = DISPN[{'#DISP_ID': 'ID', '#DISP_POS': 'POS'}.get(name, name[6:])]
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
    if it['kind'] == 'mq':
        for s in MQ_FEED: nets.setdefault(s if s == 'SCLK' else it['src'] + s[1:], {'sinks': []})['sinks'].append((it, 'feed_' + s))
        continue
    if it['kind'] == 'led':
        for s in LED_FEED: nets.setdefault('SEG_' + s, {'sinks': []})['sinks'].append((it, 'feed_' + s))
        continue
    g = it['g']
    if g['out'] and g['type'] != 'GE_LED_DISPLAY_4BIT':
        nets.setdefault(g['out'], {'sinks': []})['drv'] = (it, OUTPIN.get(g['type'], 'OUT'))
    for p, n in sinks_of(g): nets.setdefault(n, {'sinks': []})['sinks'].append((it, p))

def pin_rel(it, p):
    if it['kind'] == 'mq':
        return (-3, it['top'] + MQ_FEED[p[5:]])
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
YMAX = max(it['cy'] + 3 if it['kind'] == 'gate' else it['top'] + 1 for it in items)
YMIN = min(it['cy'] - 5 if it['kind'] == 'gate' else it['top'] + (MQ_DISP - 5 - (12 if SPEC.get('mqtags') else 0) if it['kind'] == 'mq' else -25) for it in items)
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
    ymax = max(it['cy'] + 3 if it['kind'] == 'gate' else it['top'] + 1 for it in items)
    ymin = min(it['cy'] - 5 if it['kind'] == 'gate' else it['top'] + (MQ_DISP - 5 - (12 if SPEC.get('mqtags') else 0) if it['kind'] == 'mq' else -25) for it in items)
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

def conflicts(W, dbg=False):
    hs = []
    for n, segs in W.items():
        for s in segs:
            if s[0] == 'h': hs.append((s[1], min(s[2], s[3]), max(s[2], s[3]), n))
    bad = 0
    hs.sort()
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if hs[j][0] != hs[i][0]: break
            if hs[j][3] != hs[i][3] and hs[j][1] < hs[i][2] and hs[i][1] < hs[j][2]:
                bad += 1
                if dbg: print('H', hs[i], hs[j], file=sys.stderr)
    vs = []
    for n, segs in W.items():
        for s in segs:
            if s[0] == 'v': vs.append((s[1], min(s[2], s[3]), max(s[2], s[3]), n))
    vs.sort()
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if vs[j][0] != vs[i][0]: break
            if vs[j][3] != vs[i][3] and vs[j][1] < vs[i][2] and vs[i][1] < vs[j][2]:
                bad += 1
                if dbg: print('V', vs[i], vs[j], file=sys.stderr)
    # a horizontal ending exactly on another net's vertical looks like a junction
    for (y, x1, x2, n) in hs:
        for (x, y1, y2, m) in vs:
            if m != n and y1 <= y <= y2 and (abs(x - x1) < 1e-9 or abs(x - x2) < 1e-9):
                bad += 1
                if dbg: print('T', (y, x1, x2, n), (x, y1, y2, m), file=sys.stderr)
    return bad

best = None
for seed in range(int(os.environ.get("SEEDS", 400))):
    cx, slotx = build(seed)
    W, rowy = route(cx, slotx)
    b = conflicts(W)
    if best is None or b < best[0]: best = (b, seed, cx, slotx, W, rowy)
    if b == 0: break
bad, seed, cx, slotx, W, rowy = best
# local repair: swap trunk slots inside a channel while that lowers the conflict count
if bad:
    keys_by_chan = {}
    for key in slotx: keys_by_chan.setdefault(key[0], []).append(key)
    improved = True
    while bad and improved:
        improved = False
        for k, keys in keys_by_chan.items():
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    a, b = keys[i], keys[j]
                    slotx[a], slotx[b] = slotx[b], slotx[a]
                    W2, r2 = route(cx, slotx); b2 = conflicts(W2)
                    if b2 < bad: bad, W, rowy = b2, W2, r2; improved = True
                    else: slotx[a], slotx[b] = slotx[b], slotx[a]
                    if not bad: break
                if not bad: break
            if not bad: break
if bad: conflicts(W, True)
print('conflicts', bad, 'seed', seed, 'width', cx[-1], file=sys.stderr)

# ---------- emit ----------
nid = [int(os.environ.get('ID_BASE', 1))]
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
    if it['kind'] != 'gate': continue
    g = it['g']; t = g['type']; X = cx[it['col']]; Y = it['cy']
    ins = [(p, wid[n]) for p, n in sinks_of(g)]
    outs = [(OUTPIN.get(t, 'OUT'), wid[g['out']])] if g['out'] and t != 'GE_LED_DISPLAY_4BIT' else []
    ex = None
    if t == 'DA_FROM': ins = [('IN_0', wid[g['out']])]; outs = []
    if t in ('DA_FROM', 'DE_TO'): ex = ['<gparam>angle 0.0</gparam>', '<lparam>JUNCTION_ID %s</lparam>' % g['jid']]
    if t == 'AA_TOGGLE' and g['out'] in ('RUN', 'UP'): ex = [q.replace('OUTPUT_NUM 0', 'OUTPUT_NUM 1') for q in PARAMS['AA_TOGGLE']]
    gid_of[id(it)] = addgate(t, (X, Y), ins, outs, ex)
# LED "8": 3 LEDs per segment; extra segments joined to the SEG nets
led = ([it for it in items if it['kind'] == 'led'] or [None])[0]
if led: X0 = cx[led['col']] + 2; Y0 = led['top'] - 3
def ledgate(X, Y, w, ang):
    return addgate('GA_LED', (X, Y), [('N_in0', w)], [], ['<gparam>LED_BOX -0.76,-0.76,0.76,0.76</gparam>', '<gparam>angle %.1f</gparam>' % ang])
if led:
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

# ---- marquee: 8 x 4-bit shift register, mirrored D-FFs so data flows right -> left ----
mq = ([it for it in items if it['kind'] == 'mq'] or [None])[0]
if mq:
    MX = cx[mq['col']]; MT = mq['top']; SRC = mq['src']; PFX = mq['pfx']
    xs = [MX + 8 + (7 - k) * MQ_S for k in range(8)]      # stage 0 (newest) is rightmost
    DFF180 = [q.replace('angle 0.0', 'angle 180.0') for q in PARAMS['AE_DFF_LOW']]
    mwid = {}
    for k in range(8):
        for r in range(4): mwid[(k, r)] = new()
    W['SCLK'].append(['h', MT + MQ_FEED['SCLK'], MX - 3, xs[0] + 4.5, []])
    for r in range(4):
        yb = MT + MQ_FEED['Y%d' % r]; xv = xs[0] + 6 + r; yp = MT + MQ_ROW(r) - 2
        W[SRC + '%d' % r] += [['h', yb, MX - 3, xv, []], ['v', xv, yp, yb, []]]
    MW = {}
    for k in range(8):
        x = xs[k]
        ysc = []
        for r in range(4):
            y = MT + MQ_ROW(r)
            din = wid[SRC + '%d' % r] if k == 0 else mwid[(k - 1, r)]
            gid = addgate('AE_DFF_LOW', (x, y), [('IN_0', din), ('clock', wid['SCLK'])], [('OUT_0', mwid[(k, r)])], DFF180)
            # data input (right side, y-2) and clock (right side, y+1)
            if k == 0: W[SRC + '%d' % r].append(['h', y - 2, x + 3, xs[0] + 6 + r, [('gid', gid, 'IN_0')]])
            else: MW[(k - 1, r)][0][4].append(('gid', gid, 'IN_0'))
            W['SCLK'].append(['h', y + 1, x + 3, x + 4.5, [('gid', gid, 'clock')]]); ysc.append(y + 1)
            MW[(k, r)] = [['h', y - 2, (xs[k + 1] + 3) if k < 7 else x - 4 - (3 - r), x - 3, [('gid', gid, 'OUT_0')]]]
        W['SCLK'].append(['v', x + 4.5, min(ysc), MT + MQ_FEED['SCLK'], []])
        dg = addgate('GE_LED_DISPLAY_4BIT', (x, MT + MQ_DISP), [('IN_%d' % r, mwid[(k, r)]) for r in range(4)], [], None)
        for r in range(4):
            xd = x - 4 - (3 - r); yp = MT + MQ_DISP - 1 + r
            MW[(k, r)] += [['v', xd, yp, MT + MQ_ROW(r) - 2, []], ['h', yp, xd, x - 3, [('gid', dg, 'IN_%d' % r)]]]
            if SPEC.get('mqtags'):
                yt = MT + MQ_DISP - 7 - 3 * (3 - r)
                tg = addgate('DE_TO', (xd + 2, yt), [('IN_0', mwid[(k, r)])], [], ['<gparam>angle 0.0</gparam>', '<lparam>JUNCTION_ID M%d%d</lparam>' % (k, r)])
                MW[(k, r)][-2][2] = yt; MW[(k, r)][-2][4].append(('gid', tg, 'IN_0'))
    for kr, segs in MW.items():
        W[PFX + '%d%d' % kr] = segs; wid[PFX + '%d%d' % kr] = mwid[kr]
    if PFX == 'M': label(xs[7] - 8, MT + 6, 'ID MARQUEE: 8 x 4-BIT SHIFT REGISTER (SHIFT CLOCK = CLK\' AND CE, NEWEST DIGIT ON THE RIGHT)', 1.6)
    for k in range(8): label(xs[k], MT + MQ_DISP + 5.2, 'NEWEST' if k == 0 else ('OLDEST' if k == 7 else 'D%d' % (k + 1)), 1.1)

def conn_xml(c):
    if c[0] == 'gid': return ['<connection>', '<GID>%d</GID>' % c[1], '<name>%s</name></connection>' % c[2]]
    it, p = c
    if it['kind'] in ('led', 'mq'): return []
    return ['<connection>', '<GID>%d</GID>' % gid_of[id(it)], '<name>%s</name></connection>' % p]

for n, segs in W.items():
    segs = [s for s in segs if not (s[0] == 'h' and abs(s[2] - s[3]) < 1e-9 and not s[4]) and not (s[0] == 'v' and abs(s[2] - s[3]) < 1e-9 and not s[4])]
    for s in segs:
        if s[0] == 'h': s[2], s[3] = min(s[2], s[3]), max(s[2], s[3])
        else: s[2], s[3] = min(s[2], s[3]), max(s[2], s[3])
    # merge collinear segments that touch or overlap (CEDAR needs an explicit intersection otherwise)
    merged = True
    while merged:
        merged = False
        for a in range(len(segs)):
            for b in range(a + 1, len(segs)):
                A, B = segs[a], segs[b]
                if A[0] == B[0] and abs(A[1] - B[1]) < 1e-9 and A[2] <= B[3] + 1e-9 and B[2] <= A[3] + 1e-9:
                    segs[a] = [A[0], A[1], min(A[2], B[2]), max(A[3], B[3]), A[4] + B[4]]
                    del segs[b]; merged = True; break
            if merged: break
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
        label(X, Y + 5.2, {'ID': 'ID DIGIT', 'POS': 'POSITION'}.get(g['name'], g['name']), 1.2)
    elif g['out'] and t not in ('FF_GND', 'DA_FROM'):
        dx, dy = PIN[t][OUTPIN.get(t, 'OUT')]
        label(X + dx + 1.6, Y + dy + 0.9, g['out'], 1)
if led: label(X0 + 4, Y0 - 22, '7-SEG LED', 1.2)
ytop = max(rowy.values()) + 3 if rowy else 6
for blk in BLOCKS:
    title, c1, c2, band = blk[:4]; dy = blk[4] if len(blk) > 4 else 0
    xm = (cx[c1] + cx[c2]) / 2
    y = (YA + 2.5) if (band == 'A' or not COLS[c1][0]) else (YB + 2.5)
    label(xm, y + dy, title, 1.6)

minx = -10; maxx = cx[-1] + (MQ_W if mq else 0) + 8
maxy = max([YMAX + 2] + ([max(rowy.values()) + 3] if rowy else [])) + 6
miny = min([YMIN - 2] + ([min(rowy.values()) - 3] if rowy else []))
label((minx + maxx) / 2, maxy - 2.5, PAGE_TITLE, 2.5)
import json
json.dump(dict(view=[minx, maxy, maxx, miny], gates=gates, wires=wires, nid=nid[0]), open(sys.argv[1], 'w'))
print(PAGE, len(gates), 'gates', len(wires), 'wires', file=sys.stderr)
