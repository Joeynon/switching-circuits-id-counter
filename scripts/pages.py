"""Page specs for the paged CEDAR circuit: each returns dict(cols, blocks, title)."""
SWA = ['RUN', 'UP', 'SPD', 'BLK', 'RST', 'LOAD', 'L2', 'L1', 'L0', 'CMP1', 'CLK']
SWB = ['INC', 'CMP2', 'NC', 'NV3', 'NV2', 'NV1', 'NV0', 'DO', 'G2', 'G1', 'G0']

def panel(prods, olvl, half):
    return dict(title='PAGE 1: CONTROL PANEL - SWITCHES AND CLOCK', tagh=4,
        cols=[(SWA, []), (['TO:' + n for n in SWA], []), ([], []), ([], []), (SWB, []), (['TO:' + n for n in SWB], [])],
        blocks=[('COUNTER CONTROLS', 0, 1, 'A'), ('FEATURE CONTROLS', 4, 5, 'A')])

def counter(prods, olvl, half):
    ti = ['TI:' + n for n in ('RUN', 'UP', 'SPD', 'RST', 'LOAD', 'L2', 'L1', 'L0', 'CLK')]
    return dict(title='PAGE 2: PRESCALER, UP/DOWN COUNTER, LOAD / RESET',
        cols=[(ti, []),
              (['nP0', 'dP1'], ['nUP', 'X0', 'UPC', 'nQ0', 'nQ1', 'nQ2', 'nRST']),
              (['P0', 'P1'], ['EQ0', 'DNC']),
              (['TICK'], ['C2']),
              (['FAST'], []),
              (['CE'], []),
              ([], ['N0', 'T1', 'T2']),
              ([], ['N1', 'N2']),
              ([], ['M0', 'M1', 'M2']),
              ([], ['D0n', 'D1n', 'D2n']),
              (['TO:T2', 'TO:nUP', 'TO:nRST'], ['Q0', 'Q1', 'Q2', 'GND']),
              (['TO:P1', 'TO:CE', 'TO:nQ0', 'TO:nQ1', 'TO:nQ2', 'TO:Q0', 'TO:Q1', 'TO:Q2'], ['#DISP_POS'])],
        blocks=[('PRESCALER /4 + RUN (PAUSE)', 1, 5, 'A'), ('UP/DOWN NEXT STATE', 1, 7, 'B'),
                ('LOAD / RESET', 8, 9, 'B'), ('STATE FF', 10, 10, 'B'), ('OUTPUTS', 11, 11, 'A')])

def digit(prods, olvl, half):
    ti = ['TI:' + n for n in ('Q0', 'Q1', 'Q2', 'nQ0', 'nQ1', 'nQ2', 'CMP1', 'INC', 'CMP2')]
    return dict(title='PAGE 3: ID DIGIT DECODER AND 1\'S / +1 / 2\'S COMPLEMENT',
        cols=[([], ti),
              ([], ['H3', 't2a', 't2b', 't1a', 'AB']),
              ([], ['H2', 'H1', 'H0', 'C1', 'IC']),
              ([], ['J0', 'J1', 'J2', 'J3']),
              ([], ['U0', 'K1']), ([], ['U1', 'K2']), ([], ['U2', 'K3']), ([], ['U3']),
              ([], ['TO:U0', 'TO:U1', 'TO:U2', 'TO:U3', 'TO:H0', 'TO:H1', 'TO:H2', 'TO:H3'])],
        blocks=[('ID DIGIT DECODER', 1, 2, 'B'), ("COMPLEMENT: 1'S / +1 / 2'S", 2, 7, 'B'), ('OUTPUT', 8, 8, 'B')])

def ncomp(prods, olvl, half):
    ti = ['TI:' + n for n in ('H0', 'H1', 'H2', 'H3', 'U0', 'U1', 'U2', 'U3', 'NC', 'NV0', 'NV1', 'NV2', 'NV3')]
    return dict(title="PAGE 4: N'S COMPLEMENT (Y = N - DIGIT), OUTPUT MUX AND ID DISPLAY",
        cols=[([], ti),
              ([], ['nH0', 'nH1', 'nH2', 'nH3']),
              ([], ['V0', 'cy1', 'x1', 'x2', 'x3', 'a1', 'a2']),
              ([], ['V1', 'b1']), ([], ['cy2']), ([], ['V2', 'b2']), ([], ['cy3']), ([], ['V3']),
              ([], ['Y0', 'Y1', 'Y2', 'Y3']),
              ([], ['#DISP_ID', 'TO:Y0', 'TO:Y1', 'TO:Y2', 'TO:Y3'])],
        blocks=[("N'S COMPLEMENT  V = N - H (MOD 16)", 2, 7, 'B'), ('MUX NC', 8, 8, 'B'), ('DISPLAY', 9, 9, 'B')])

def lap(prods, olvl, half):
    ti = ['TI:' + n for n in ('Q2', 'UP', 'T2', 'nRST', 'CLK')]
    return dict(title='PAGE 5: ROUND (LAP) COUNTER - COUNTS COMPLETED ROUNDS 0..F',
        cols=[([], ti), ([], ['xq']), ([], ['nxq']), ([], ['LW']), ([], ['LT1', 'LN0']),
              ([], ['LT2', 'LN1', 'LD0']), ([], ['LT3', 'LN2', 'LD1', 'LP0']), ([], ['LN3', 'LD2', 'LP1']),
              ([], ['LD3', 'LP2']), ([], ['LP3']), ([], ['#DISP:LAP'])],
        blocks=[('WRAP DETECT', 1, 3, 'B'), ('4-BIT TOGGLE COUNTER', 4, 9, 'B'), ('DISPLAY', 10, 10, 'B')])

def seg(prods, olvl, half):
    ti = ['TI:' + n for n in ('Y0', 'Y1', 'Y2', 'Y3', 'BLK', 'RUN', 'P1')]
    return dict(title='PAGE 6: HEX 7-SEGMENT DECODER AND BLINK',
        cols=[([], ti),
              ([], ['nY0', 'nY1', 'nY2', 'nY3', 'nRUN']),
              (['BW'], prods[:half]),
              (['BLANK'], prods[half:]),
              (['ON'], [n for n, l in olvl.items() if l == 1]),
              ([], [n for n, l in olvl.items() if l == 2]),
              ([], [n for n, l in olvl.items() if l == 3]),
              ([], ['SEG_a', 'SEG_b', 'SEG_c', 'SEG_d', 'SEG_e', 'SEG_f', 'SEG_g']),
              ([], ['#LED'])],
        blocks=[('HEX 7-SEG DECODER', 2, 6, 'B', 3), ('BLINK ENABLE', 2, 4, 'A'), ('BLINK GATE', 7, 7, 'B')])

def mq(prods, olvl, half):
    ti = ['TI:' + n for n in ('CLK', 'CE', 'Y0', 'Y1', 'Y2', 'Y3')]
    return dict(title='PAGE 7: 8-DIGIT SCROLLING DISPLAY', mqtags=True,
        cols=[([], ti), ([], ['nCLK']), ([], ['SCLK']), ([], ['#MQ']), (['TO:SCLK'], [])], blocks=[])

def wall(prods, olvl, half):
    ti = ['TI:' + n for n in ('Q0', 'Q1', 'Q2', 'nUP', 'DO')]
    cols = [([], ti), ([], ['u0', 'u1', 'u2', 'nDO']), ([], ['m2', 'a10', 'o10', 'm6']), ([], ['m1', 'm3', 'm5', 'm7'])]
    for k in range(7, 0, -1):
        prev = ['#DISP:WALL%d' % (k + 1)] if k < 7 else []
        cols.append((prev + ['TI:M%d%d' % (k, r) for r in range(4)], ['e%d' % k]))
        cols.append(([], ['W%d%d' % (k, r) for r in range(4)]))
    cols.append((['#DISP:WALL1'] + ['TI:M0%d' % r for r in range(4)], []))
    cols.append(([], ['#DISP:WALL0']))
    return dict(title='PAGE 8: "HIT THE WALL" DISPLAY - DO=1 BLANKS DIGITS FROM THE PREVIOUS ROUND',
        cols=cols, blocks=[('PROGRESS u = POSITION IN THE ROUND, MASKS m1..m7', 1, 3, 'B'), ('MASKED COPY OF THE SCROLL DISPLAY (STAGE 7 ... 0)', 4, len(cols) - 1, 'B', 4)])

def mux(prods, olvl, half):
    cols = [([], ['TI:G0', 'TI:G1', 'TI:G2'])]
    for r in range(4):
        cols.append((['TO:R%d' % (r - 1)] if r else [], ['TI:M%d%d' % (k, r) for k in range(8)]))
        cols.append(([], ['X%d_1%d' % (r, j) for j in range(4)]))
        cols.append(([], ['X%d_2%d' % (r, j) for j in range(2)]))
        cols.append(([], ['R%d' % r]))
    cols.append(([], ['TO:R3']))
    return dict(title='PAGE 9: ROW-2 OFFSET SELECT - 8:1 MUX PICKS DIGIT d = G2G1G0 FROM ROW 1',
        cols=cols, blocks=[])

def row2(prods, olvl, half):
    ti = ['TI:' + n for n in ('SCLK', 'R0', 'R1', 'R2', 'R3')]
    return dict(title='PAGE 10: SECOND SCROLLING ROW (DELAYED BY d + 1 DIGITS)',
        cols=[([], ti), ([], ['#MQ2'])], blocks=[])

ORDER = ['panel', 'counter', 'digit', 'ncomp', 'lap', 'seg', 'mq', 'wall', 'mux', 'row2']
PAGES = dict(panel=panel, counter=counter, digit=digit, ncomp=ncomp, lap=lap, seg=seg, mq=mq, wall=wall, mux=mux, row2=row2)
