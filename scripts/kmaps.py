"""畫出學號計數器各布林函數的卡諾圖（K-map），並標出圈選。
每一張圖的圈選 = 電路實際用的乘積項；同時用 minimize.py（窮舉找最少文字數）檢查文字數一樣多。
執行：python3 kmaps.py  →  輸出到 docs/kmap/
"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib import font_manager
from minimize import minimize

font_manager.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
plt.rcParams['font.family'] = ['DejaVu Sans', 'WenQuanYi Zen Hei']
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'kmap')
os.makedirs(OUT, exist_ok=True)
GRAY = {1: [0, 1], 2: [0, 1, 3, 2]}
COLORS = ['#D2453A', '#18608D', '#2E8B57', '#E08A00', '#8E44AD', '#00838F', '#C2185B', '#5D4037']
INK = '#1F2A33'

def lits(c): return len(c) - c.count('-')

def term_txt(c, names):
    sep = '' if all(len(x) == 1 or x[0] == 'Y' for x in names) else '·'
    t = sep.join(names[i] + ("'" if v == '0' else '') for i, v in enumerate(c) if v != '-')
    return t or '1'

def parse(t, names):
    """'Y1.nY3' 或 "A'B" 風格 → cube 字串。"""
    c = ['-'] * len(names)
    for l in t.split('.'):
        neg = l.startswith('n'); v = l[1:] if neg else l
        c[names.index(v)] = '0' if neg else '1'
    return ''.join(c)

def covers(c, m, n):
    b = format(m, '0%db' % n); return all(x == '-' or x == y for x, y in zip(c, b))

class KMap:
    def __init__(self, name, names, on, terms=None, dc=(), note='', impl=None):
        self.name, self.names, self.n = name, names, len(names)
        self.on, self.dc = sorted(on), sorted(dc)
        e, best = minimize(self.on, list(self.dc), self.n, names)
        self.best_lits = sum(lits(c) for c in best)
        self.terms = list(terms) if terms is not None else list(best)
        # 檢查：圈選剛好蓋住所有 1、沒有蓋到 0，且文字數 = 最少
        got = {m for m in range(2 ** self.n) if any(covers(c, m, self.n) for c in self.terms)}
        assert set(self.on) <= got <= set(self.on) | set(self.dc), (name, 'cover mismatch')
        self.lits = sum(lits(c) for c in self.terms)
        assert self.lits == self.best_lits, (name, self.lits, self.best_lits, e)
        self.note, self.impl = note, impl
        self.expr = ' + '.join(term_txt(c, names) for c in self.terms) if self.on else '0'

    def layout(self):
        n = self.n; rv = n // 2; cv = n - rv
        return rv, cv

    def cell_of(self, m):
        rv, cv = self.layout(); n = self.n
        bits = format(m, '0%db' % n)
        r = GRAY[rv].index(int(bits[:rv], 2)); c = GRAY[cv].index(int(bits[rv:], 2))
        return r, c

    def draw(self, ax, x0=0, y0=0, title=True):
        rv, cv = self.layout(); R, C = 2 ** rv, 2 ** cv
        j = '' if all(len(x) == 1 for x in self.names) else ' '
        rn = j.join(self.names[:rv]); cn = j.join(self.names[rv:])
        # 格子（y 往下）
        for r in range(R):
            for c in range(C):
                ax.add_patch(Rectangle((x0 + c, y0 - r - 1), 1, 1, fill=True, fc='white', ec='#8A96A0', lw=1.2, zorder=1))
        for m in range(2 ** self.n):
            r, c = self.cell_of(m)
            v = '1' if m in self.on else ('X' if m in self.dc else '0')
            ax.text(x0 + c + 0.5, y0 - r - 0.5, v, ha='center', va='center', fontsize=17 if v != '0' else 14,
                    color=INK if v != '0' else '#B8C0C6', fontweight='bold' if v == '1' else 'normal', zorder=5)
            ax.text(x0 + c + 0.93, y0 - r - 0.93, str(m), ha='right', va='bottom', fontsize=7, color='#9AA4AC', zorder=5)
        # 軸標
        fmt = lambda k, w: format(k, '0%db' % w)
        for c in range(C): ax.text(x0 + c + 0.5, y0 + 0.22, fmt(GRAY[cv][c], cv), ha='center', va='bottom', fontsize=11, color=INK)
        for r in range(R): ax.text(x0 - 0.15, y0 - r - 0.5, fmt(GRAY[rv][r], rv), ha='right', va='center', fontsize=11, color=INK)
        ax.plot([x0 - 0.75, x0], [y0 + 0.75, y0], color='#8A96A0', lw=1)
        ax.text(x0 - 0.05, y0 + 0.72, cn, ha='left', va='bottom', fontsize=10.5, color='#18608D', fontweight='bold')
        ax.text(x0 - 0.8, y0 + 0.05, rn, ha='right', va='bottom', fontsize=10.5, color='#18608D', fontweight='bold')
        if title:
            ax.text(x0 + C / 2, y0 + 1.25, self.name, ha='center', va='bottom', fontsize=17, fontweight='bold', color='#18608D')
        # 圈選
        clip = Rectangle((x0 - 0.1, y0 - R - 0.1), C + 0.2, R + 0.2, transform=ax.transData)
        for k, cube in enumerate(self.terms):
            col = COLORS[k % len(COLORS)]
            ins = 0.07 + 0.055 * (k % 4)
            rows = sorted({self.cell_of(m)[0] for m in range(2 ** self.n) if covers(cube, m, self.n)})
            cols = sorted({self.cell_of(m)[1] for m in range(2 ** self.n) if covers(cube, m, self.n)})
            for rr in runs(rows, R):
                for cc in runs(cols, C):
                    (ra, rb, rw0, rw1), (ca, cb, cw0, cw1) = rr, cc
                    xa = x0 + ca + ins - (0.6 if cw0 else 0); xb = x0 + cb + 1 - ins + (0.6 if cw1 else 0)
                    ya = y0 - rb - 1 + ins - (0.6 if rw1 else 0); yb = y0 - ra - ins + (0.6 if rw0 else 0)
                    p = FancyBboxPatch((xa, ya), xb - xa, yb - ya, boxstyle='round,pad=0,rounding_size=0.32',
                                       fill=True, fc=col + '1A', ec=col, lw=2.6, zorder=3)
                    ax.add_patch(p); clip.set_transform(ax.transData); p.set_clip_path(clip)
        return R, C

    def legend(self, ax, x, y, size=13.5, per=3, lh=0.55):
        """在 (x,y) 寫出 F = 彩色各項。"""
        parts = [(self.name + ' = ', INK)]
        if not self.terms: parts.append(('0', INK))
        for k, c in enumerate(self.terms):
            if k: parts.append((' + ', INK))
            parts.append((term_txt(c, self.names), COLORS[k % len(COLORS)]))
        t = None; nterm = 0; line = 0
        for s, col in parts:
            if s == ' + ':
                nterm += 1
                if nterm % per == 0:
                    line += 1; t = None; s = '+ '
                    ax.text(x + 0.3, y - line * lh, s, fontsize=size, color=INK, ha='left', va='top', fontweight='bold')
                    t = ax.texts[-1]; continue
            if t is None:
                t = ax.text(x, y, s, fontsize=size, color=col, ha='left', va='top', fontweight='bold')
            else:
                t = ax.annotate(s, xycoords=t, xy=(1, 0), va='bottom', ha='left', fontsize=size, color=col, fontweight='bold')
        return line + 1

def runs(pos, N):
    """把位置分成連續段；回傳 (起, 迄, 左/上是否繞邊, 右/下是否繞邊)。"""
    s = set(pos)
    if len(s) == N: return [(0, N - 1, False, False)]
    segs = []; cur = []
    for p in range(N):
        if p in s: cur.append(p)
        elif cur: segs.append(cur); cur = []
    if cur: segs.append(cur)
    if len(segs) == 2 and segs[0][0] == 0 and segs[-1][-1] == N - 1:
        return [(segs[0][0], segs[0][-1], True, False), (segs[1][0], segs[1][-1], False, True)]
    return [(g[0], g[-1], False, False) for g in segs]

def F(n, f): return [m for m in range(2 ** n) if f(*[(m >> (n - 1 - i)) & 1 for i in range(n)])]

def sheet(maps, cols, fname, suptitle=None, foot=None, cell=0.62, legend_h=None, impl_lines=0, per=3):
    rv, cv = maps[0].layout(); R, C = 2 ** rv, 2 ** cv
    nl = max((len(k.terms) - 1) // per + 1 for k in maps)
    nlines = max([k.note.count('\n') + 1 for k in maps if k.note] + [0])
    legend_h = 0.6 * nl + 0.5 * nlines + 0.3
    j = '' if all(len(x) == 1 for x in maps[0].names) else ' '
    pad = max(1.2, 0.2 * len(j.join(maps[0].names[:rv])) + 1.0)
    bw, bh = C + 1.0 + pad, R + 2.4 + legend_h + 0.45 * impl_lines
    rows = (len(maps) + cols - 1) // cols
    W, H = cols * bw + 0.4, rows * bh + (1.0 if suptitle else 0.2) + (0.9 if foot else 0.2)
    fig = plt.figure(figsize=(W * cell, H * cell), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(-H, 0); ax.axis('off')
    top = -(1.0 if suptitle else 0.2)
    if suptitle: ax.text(W / 2, -0.25, suptitle, ha='center', va='top', fontsize=19, fontweight='bold', color=INK)
    for i, km in enumerate(maps):
        r, c = divmod(i, cols)
        x0 = 0.4 + c * bw + pad; y0 = top - r * bh - 2.0
        km.draw(ax, x0, y0)
        nl = km.legend(ax, x0 - 1.0, y0 - R - 0.35, size=12.5, per=per)
        yy = y0 - R - 0.35 - 0.55 * nl - 0.1
        if km.impl:
            ax.text(x0 - 1.0, yy, '電路實作：' + km.impl, fontsize=11.5, color='#2E8B57', ha='left', va='top', fontweight='bold'); yy -= 0.5
        if km.note:
            ax.text(x0 - 1.0, yy, km.note, fontsize=10.5, color='#6B7B88', ha='left', va='top', linespacing=1.4)
    if foot: ax.text(W / 2, -H + 0.25, foot, ha='center', va='bottom', fontsize=11.5, color='#6B7B88')
    path = os.path.join(OUT, fname); fig.savefig(path, facecolor='white'); plt.close(fig)
    print('wrote', path)

# ================= 1. 次態邏輯 =================
NS = ['UP', 'Q2', 'Q1', 'Q0']
nxt = lambda u, a, b, c: (a * 4 + b * 2 + c + (1 if u else -1)) % 8
D0 = KMap('Q0⁺', NS, F(4, lambda u, a, b, c: nxt(u, a, b, c) & 1), note='每個時脈都翻轉')
D1 = KMap('Q1⁺', NS, F(4, lambda u, a, b, c: nxt(u, a, b, c) >> 1 & 1), note='棋盤狀，只能圈 2 格\n4 項 12 個文字')
D2 = KMap('Q2⁺', NS, F(4, lambda u, a, b, c: nxt(u, a, b, c) >> 2 & 1), note='5 項 17 個文字\n直接做要很多閘')
T1 = KMap('T1', NS, F(4, lambda u, a, b, c: int(u == c)), impl="X0 = UP⊕Q0，EQ0 = X0'", note='兩個 4 格圈：正數看 Q0=1，倒數看 Q0=0')
T2 = KMap('T2', NS, F(4, lambda u, a, b, c: int((u and b and c) or (not u and not b and not c))),
          impl='UPC + DNC', note='正數低兩位全 1 才進位\n倒數低兩位全 0 才借位')
T0 = KMap('T0', NS, list(range(16)), note='Q0 每一拍都要翻')
sheet([D0, D1, D2], 3, 'kmap_next_D.png', '次態 K-map（D 型直接寫）：CE = 1、不按 RST / LOAD 時', per=2,
      foot='圈法：每一圈都是 2ⁿ 格的長方形，可以從左邊繞到右邊、上面繞到下面；格子右下角小數字是最小項編號', impl_lines=0, legend_h=1.9)
sheet([T0, T1, T2], 3, 'kmap_next_T.png', '改看「要不要翻轉」T = Q ⊕ Q⁺：圈變大、項變少', per=2,
      foot='D = Q ⊕ (CE·T)：用一個 XOR 把翻轉條件變回 D 輸入，次態邏輯從 30 個文字降到 10 個', impl_lines=1, legend_h=1.9)

# ================= 2. 位置 → 學號數字 =================
ID = [0x0, 0x1, 0x3, 0x6, 0xF, 0x0, 0x5, 0x0]
ABC = ['A', 'B', 'C']
H3 = KMap('H3', ABC, F(3, lambda a, b, c: ID[a * 4 + b * 2 + c] >> 3 & 1), impl="A·B'·C'")
H2 = KMap('H2', ABC, F(3, lambda a, b, c: ID[a * 4 + b * 2 + c] >> 2 & 1), impl="2 個 AND + OR")
H1 = KMap('H1', ABC, F(3, lambda a, b, c: ID[a * 4 + b * 2 + c] >> 1 & 1), impl="AB'C' 直接借用 H3")
H0 = KMap('H0', ABC, F(3, lambda a, b, c: ID[a * 4 + b * 2 + c] & 1), impl='C ⊕ (A+B)，只要 2 個閘',
          note="A+B=0 那排是 C，A+B=1 那排是 C'")
sheet([H3, H2, H1, H0], 4, 'kmap_id.png', '位置 Q2Q1Q0 = ABC → 學號數字 H3H2H1H0（0,1,3,6,F,0,5,0）', per=2,
      foot='4 個輸出合計 8 個閘；如果每個輸出各自用 SOP 做，要 11 個閘', impl_lines=1, legend_h=1.0, cell=0.66)

# ================= 3. 七段解碼 =================
SEGHEX = {0: '1111110', 1: '0110000', 2: '1101101', 3: '1111001', 4: '0110011', 5: '1011011', 6: '1011111', 7: '1110000',
          8: '1111111', 9: '1111011', 10: '1110111', 11: '0011111', 12: '1001110', 13: '0111101', 14: '1001111', 15: '1000111'}
SOP = {  # 與 v2/design.py 完全相同（電路裡真的接的乘積項）
 'a': ['Y1.Y2', 'Y1.nY3', 'Y3.nY0', 'nY0.nY2', 'Y0.Y2.nY3', 'Y3.nY1.nY2'],
 'b': ['nY0.nY2', 'nY2.nY3', 'Y0.Y1.nY3', 'Y0.Y3.nY1', 'nY0.nY1.nY3'],
 'c': ['Y0.nY1', 'Y0.nY3', 'Y2.nY3', 'Y3.nY2', 'nY1.nY3'],
 'd': ['Y3.nY1', 'Y0.Y1.nY2', 'Y0.Y2.nY1', 'Y1.Y2.nY0', 'nY0.nY2.nY3'],
 'e': ['Y1.Y3', 'Y2.Y3', 'Y1.nY0', 'nY0.nY2'],
 'f': ['Y1.Y3', 'Y2.nY0', 'Y3.nY2', 'nY0.nY1', 'Y2.nY1.nY3'],
 'g': ['Y0.Y3', 'Y1.nY0', 'Y1.nY2', 'Y3.nY2', 'Y2.nY1.nY3'],
}
YN = ['Y3', 'Y2', 'Y1', 'Y0']
SEGS = []
for i, s in enumerate('abcdefg'):
    on = [d for d in range(16) if SEGHEX[d][i] == '1']
    SEGS.append(KMap('段 ' + s, YN, on, terms=[parse(t, YN) for t in SOP[s]]))
for km, s in zip(SEGS, 'abcdefg'): km.name = s
sheet(SEGS[:4], 4, 'kmap_seg_abcd.png', '16 進位七段解碼 K-map（1）：a、b、c、d　輸入 Y3Y2Y1Y0 = 0～F', cell=0.6, legend_h=1.0,
      foot='每段都沒有 don\'t care（補數功能會讓 0～F 全部出現），圈法與電路裡的乘積項一模一樣')
sheet(SEGS[4:], 3, 'kmap_seg_efg.png', '16 進位七段解碼 K-map（2）：e、f、g', cell=0.6, legend_h=1.0,
      foot='相同的乘積項（例如 Y3Y1、Y3Y2\'、Y2\'Y0\'）在不同段共用同一個 AND 閘：35 項只做 28 個 AND')
for km, s in zip(SEGS, 'abcdefg'):
    sheet([km], 1, 'kmap_seg_%s.png' % s, cell=0.62, legend_h=1.0)

# ================= 4. 控制訊號 =================
CE = KMap('CE', ['RUN', 'SPD', 'P1', 'P0'], F(4, lambda r, s, p1, p0: int(r and (s or (p1 and p0)))),
          impl='RUN · (SPD + TICK)，TICK = P1·P0', note='RUN=0 那兩排全 0 → 暫停')
BL = KMap('BLANK', ['P1', 'BLK', 'RUN'], F(3, lambda p1, b, r: int(p1 and (b or not r))),
          impl="P1 · (BLK + RUN')", note='P1=1 的後半拍才遮暗 → 閃爍')
sheet([CE, BL], 2, 'kmap_ctrl.png', '控制訊號 K-map：計數致能 CE 與閃爍遮沒 BLANK', impl_lines=1, legend_h=1.6, cell=0.66, per=2,
      foot='圈完再提出公因式（分配律）：RUN·SPD + RUN·P1·P0 = RUN·(SPD + P1·P0)，少一個閘')

U = ['u2', 'u1', 'u0']
MKS = []
impl = {1: 'u2+u1+u0', 2: 'u2+u1', 3: 'u2 + u1·u0', 4: 'u2 直接用', 5: 'u2·(u1+u0)', 6: 'u2·u1', 7: 'u2·u1·u0'}
for k in range(1, 8):
    MKS.append(KMap('m%d' % k, U, F(3, lambda a, b, c, k=k: int(a * 4 + b * 2 + c >= k)), impl=impl[k]))
sheet(MKS, 4, 'kmap_wall.png', '撞牆歸零的遮罩 m_k = 1 ⇔ 本圈進度 u ≥ k（u = Q ⊕ UP\'）', impl_lines=1, legend_h=1.0, cell=0.6,
      foot='每個遮罩都是 3 變數 K-map；m1 = u2+u1+u0 可以寫成 m2 + u0，共用 m2 的 OR 閘')

if __name__ == '__main__':
    print('\n=== 檢查結果（圈選文字數 = minimize.py 最少文字數）===')
    for km in [D0, D1, D2, T0, T1, T2, H3, H2, H1, H0] + SEGS + [CE, BL] + MKS:
        print('%-6s %-60s %2d 個文字（最少 %d）' % (km.name, km.expr, km.lits, km.best_lits))
