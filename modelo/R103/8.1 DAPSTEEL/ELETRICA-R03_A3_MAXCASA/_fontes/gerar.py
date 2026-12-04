# -*- coding: utf-8 -*-
"""ELI-R03 · gera pranchas A3 (SVG/PDF) no padrão MAXCASA do caderno IL-R07, DXF/DWG mestre, planilha e HTML.
Uso: python3 gerar.py <pasta_saida>        (Python 3.9 do sistema; usa PIL/fitz/openpyxl já instalados)
"""
import sys, os, json, math, hashlib, tempfile, shutil, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dxfmini
import dados as D
import cabos as CB
import il_r07_design as IL

MAIN = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
COMPAT = os.path.join(MAIN, '7.1 AutoCAD', '2026-12-01_COMPAT-PB-R00', 'MaxHaus81_MainFloor_COMPAT-PB_R00.dxf')
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, '..'))
REV = 'ELI-R03'
DATA = '02/12/2026'

# ------------------------------------------------------------------ arquitetura (COMPAT-PB R00 + Quarto 2)
SRC = dxfmini.load(COMPAT)
WALLS, WINS, STAIR, CLARAB, DOORS = [], [], [], [], []
for e in SRC:
    L, t = e['layer'], e['type']
    if L in ('A-PAR-EXIST', 'A-PAR-COMPL') and t == 'LWPOLYLINE':
        WALLS.append(e['p'])
    elif L == 'A-PAR-NOVA' and t == 'LWPOLYLINE':
        xs = [p[0] for p in e['p']]
        if min(xs) >= 2200:            # parede sul do banheiro fica; NE-06 (cozinha|closet) não é executada
            WALLS.append(e['p'])
    elif L == 'A-ESQ' and t == 'LWPOLYLINE':
        WINS.append(e['p'])
    elif L == 'A-ESCADA' and t in ('LINE', 'LWPOLYLINE'):
        STAIR.append(e['p'])
    elif L == 'T-CLARAB' and t == 'LWPOLYLINE':
        CLARAB.append(e['p'])
    elif L in ('A-PORTA', 'A-PORTA-NOVA') and t in ('ARC', 'LWPOLYLINE'):
        DOORS.append(e)
WALLS.append([(2140, 910), (2240, 910), (2240, 2184), (2140, 2184)])        # drywall acústica nova (Quarto 2)
WALLS.append([(2140, 2184), (2240, 2184), (2240, 2284), (2140, 2284)])

# Os volumes do quarto vêm da mesma referência que define as luminárias.
# Usar a lista BOX já resolvida após a inversão de 02/12.
QUARTO_FURN = [
    (*b[:4], nome, 's')
    for prefixo, nome in (
        ('TV quarto', 'TV do quarto'),
        ('cama Mochi', 'cama'),
        ('cabeceira estofada Mochi', 'cabeceira'),
    )
    for b in IL.BOX if b[6].startswith(prefixo)
]
FURN = [  # (x0,x1,y0,y1, rótulo, estilo)
    (5655, 6997, 3184, 3266, 'TV', 's'), (4969, 7699, 3185, 3585, 'rack', 's'), (3770, 7740, 3156, 3185, '', 's'),
    (4882, 7532, 4267, 6067, 'sofá', 's'), (5234, 7064, 9062, 9312, 'estante', 's'),
    *QUARTO_FURN, (7499, 7749, 140, 3035, 'móvel', 's'),
    (2750, 4800, 140, 690, 'mesa office', 's'),
    (100, 700, 2300, 5065, 'bancada', 's'), (1890, 2140, 2300, 4830, 'nichos', 'd'), (100, 380, 2300, 5065, '', 'd'),
    (120, 2120, 130, 1030, 'sofá-cama', 's'), (120, 2120, 1030, 1530, '', 'd'), (100, 900, 5150, 5867, 'armário técnico', 's'),
    (2246, 2646, 3204, 4844, 'bancada', 's'), (3031, 3421, 4194, 4844, '', 's'), (2246, 2496, 2284, 3184, 'AT-B', 'd'),
]
TORRE = (100, 700, 1700, 2300)
MESA = (6140, 7866, 600)
ROOMS = [('SALA DE ESTAR', 6000, 8950), ('SALA DE TV', 6300, 4500), ('HALL', 2350, 6250), ('BANHEIRO', 2950, 2900),
         ('QUARTO', 6100, 1700), ('OFFICE', 3200, 1450), ('QUARTO 2', 1250, 3200), ('ESCRITÓRIO', 1250, 2980)]

# ------------------------------------------------------------------ luminárias do caderno IL-R07 consolidado
CIRC = dict(IL.CIRC)
GRUPOS_ELI = {'L2': 'L2D', 'K1': 'K1D', 'K2': 'K2D'}
CIRC.update({dest: CIRC[orig] for orig, dest in GRUPOS_ELI.items()})
# R01 (decisão 01/12): tudo com dimmer, exceto o Quarto 2
for _k in ('Q3',): CIRC[_k] = dict(CIRC[_k], dim=True)
for _k in ('B1', 'B2'): CIRC[_k] = dict(CIRC[_k], dim=False)   # R03: banheiro sem dimmer
for _k in ('K1D', 'K2D'): CIRC[_k] = dict(CIRC[_k], dim=False)
CIRC['Q3'] = dict(CIRC['Q3'], nome='Quarto · arandelas da cabeceira (dimmer + chave na peça)')
def rgb(c): return '#%02x%02x%02x' % tuple(c)
CC = {k: rgb(v['rgb']) for k, v in CIRC.items()}
BOXIT = IL.BOXIT_GROUPS
# A/B medidos pelos eixos dos corpos em planta, na origem COMPAT-PB.
BOXIT_PASSO = CB.PASSO_BOXIT_MM
BOXIT_MEIA_LARGURA, BOXIT_MEIA_PROF = 90, 48
# As caixas dos spots embutidos ficam no plano do forro, 20 mm acima do eixo óptico.
SPOTS_3D = [(sid, GRUPOS_ELI.get(c, c), x, y, z + (0 if sid.startswith('AQ') else 20))
            for sid, c, (x, y, z), *_ in IL.SPOTS
            if sid.startswith(('K', 'B1', 'AQ'))]
SPOTS = [spot[:4] for spot in SPOTS_3D]
ZET = IL.ZETTELZ
FITAS = [(fid, c, a[0] + 23 * i, a[1], b[0] + 23 * i, b[1])
         for i, (fid, c, a, b, _) in enumerate(IL.FITAS)]
LIG = {'L1D': ['S-H1'], 'L2D': ['S-H1'], 'H1D': ['S-H1'], 'T1D': ['S-H1'], 'Q1D': ['S-Q4'], 'Q2D': ['S-Q1', 'S-Q2'],
       'K1D': ['S1'], 'K2D': ['S1', 'S2'], 'B1': ['S-B'], 'B2': ['S-B2'], 'Q3': ['S-Q2']}
PT = {p['id']: p for p in D.PONTOS}
DIM = {'L1D': '611039', 'L2D': 'interruptor', 'H1D': '611037', 'T1D': '611039', 'Q1D': '611037', 'Q2D': '611037',
       'K1D': 'interruptor', 'K2D': 'paralelo', 'Q3': '611037', 'B1': 'interruptor', 'B2': 'interruptor'}
QC = {'L1D': 'C01', 'L2D': 'C01', 'H1D': 'C01', 'T1D': 'C01', 'Q1D': 'C02', 'Q2D': 'C02', 'Q3': 'C02', 'B1': 'C02',
      'B2': 'C02', 'K1D': 'C03', 'K2D': 'C03'}

# ------------------------------------------------------------------ SVG
def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
CIRC_CORES = {'C01': '#d4a000', 'C02': '#c0392b', 'C03': '#8e5a1f', 'C04': '#2e7d32', 'C05': '#00838f', 'C06': '#1f5fbf',
              'C07': '#8e24aa', 'C08': '#00897b', 'C09': '#6d4c41', 'C10': '#37474f', 'C11': '#ef6c00', 'C12': '#0d47a1',
              'C13': '#1565c0', 'C14': '#1e88e5', '': '#555'}

class Sheet:
    def __init__(s, code, title, sub, scale=50, origin=(23, 209), escala=None, off=(6, 13)):
        s.code, s.title, s.sub, s.S = code, title, sub, scale
        s.titulo = title.replace(' — ', ' · ').upper()
        s.escala = escala or '1:%d' % scale
        s.off = off
        s.X0, s.Y0 = origin
        s.o = []
    def X(s, x): return s.X0 + x / s.S
    def Y(s, y): return s.Y0 - y / s.S
    def add(s, t): s.o.append(t)
    def line(s, a, b, st='#000', w=0.25, dash=None, op=1):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        s.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"%s opacity="%.2f"/>' % (
            s.X(a[0]), s.Y(a[1]), s.X(b[0]), s.Y(b[1]), st, w, d, op))
    def poly(s, pts, st='#000', w=0.25, fill='none', close=True, dash=None, op=1):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        tag = 'polygon' if close else 'polyline'
        s.add('<%s points="%s" stroke="%s" stroke-width="%.2f" fill="%s"%s opacity="%.2f"/>' % (
            tag, ' '.join('%.2f,%.2f' % (s.X(x), s.Y(y)) for x, y in pts), st, w, fill, d, op))
    def rect(s, x0, x1, y0, y1, **k): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)
    def circ(s, x, y, r, st='#000', w=0.25, fill='none', dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        s.add('<circle cx="%.2f" cy="%.2f" r="%.2f" stroke="%s" stroke-width="%.2f" fill="%s"%s/>' % (s.X(x), s.Y(y), r, st, w, fill, d))
    def text(s, x, y, t, h=1.8, fill='#000', anchor='start', bold=False, model=True, rot=0):
        X, Y = (s.X(x), s.Y(y)) if model else (x, y)
        r = ' transform="rotate(%d %.2f %.2f)"' % (rot, X, Y) if rot else ''
        s.add('<text x="%.2f" y="%.2f" font-size="%.2f" fill="%s" text-anchor="%s" font-family="Helvetica, Arial, sans-serif"%s%s>%s</text>' % (
            X, Y, h, fill, anchor, ' font-weight="bold"' if bold else '', r, esc(t)))
    def ptext(s, X, Y, t, **k): s.text(X, Y, t, model=False, **k)
    def prect(s, X0, Y0, W, H, st='#000', w=0.25, fill='none'):
        s.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" stroke="%s" stroke-width="%.2f" fill="%s"/>' % (X0, Y0, W, H, st, w, fill))
    def pline(s, X0, Y0, X1, Y1, st='#000', w=0.25):
        s.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (X0, Y0, X1, Y1, st, w))
    def svg(s):
        dx, dy = s.off
        head = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">',
                '<rect x="0" y="0" width="420" height="297" fill="white"/>',
                '<g transform="translate(%.2f %.2f)">' % (dx, dy)]
        return '\n'.join(head + s.o + ['</g>'] + moldura(s) + ['</svg>'])

# ------------------------------------------------------------------ padrão MAXCASA (igual ao IL-R07 A3 MAXCASA)
OBRA = 'MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor'
END = 'Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP'
CLIENTE = 'Giovany Belo do Nascimento'
PROJ = 'Projeto elétrico integrado · ELI-R03'
REVS = [('R03', '02/12', 'Boxit IL-R07 consolidado, rotas e metragens atualizadas.'),
        ('R02', '01/12', 'Sem comando no canto P02/P03: S-Q1 na caixa existente, S-B por dentro, T1D no S-H1.'),
        ('R01', '01/12', 'Sem Crestron; dimmer em todas as luzes, exceto Quarto 2. Padrão MAXCASA.'),
        ('R00', '01/12', 'Primeira emissão: existentes, comandos, tomadas, rede e ar.')]
NF = 14
FONT = 'Helvetica, Arial, sans-serif'
K = 1.39   # altura de texto CAD (maiúscula) -> font-size SVG

def _t(x, y_cad, txt, h, anchor='start', bold=False, fill='#000', top=False):
    """texto em coordenadas do selo do CADCraft (y para cima, origem no canto inferior da folha)."""
    y = 297 - y_cad + (h if top else 0)
    return '<text x="%.2f" y="%.2f" font-size="%.2f" fill="%s" text-anchor="%s" font-family="%s"%s>%s</text>' % (
        x, y, h * K, fill, anchor, FONT, ' font-weight="bold"' if bold else '', esc(txt))

def _l(x0, y0, x1, y1, w=0.13, st='#000'):
    return '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"/>' % (x0, 297 - y0, x1, 297 - y1, st, w)

def _wrap(txt, n):
    out, cur = [], ''
    for w in txt.split():
        if len(cur) + len(w) + 1 > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur] if cur else out

def moldura(s):
    o = []
    o.append('<rect x="10" y="5" width="405" height="287" fill="none" stroke="#000" stroke-width="0.13"/>')
    o.append('<rect x="20" y="10" width="390" height="277" fill="none" stroke="#000" stroke-width="0.5"/>')
    o.append(_t(25, 282, s.titulo, 4.2, bold=True, top=True))
    o.append(_t(25, 276.5, s.sub, 1.8, fill='#808080', top=True))
    # selo
    x0, x1, y0, yt = 290, 410, 10, 76
    o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="white" stroke="#000" stroke-width="0.5"/>' % (x0, 297 - yt, x1 - x0, yt - y0))
    o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="11" fill="#121212"/>' % (x0, 297 - yt, x1 - x0))
    o.append(_t(x0 + 4, yt - 5.5 - 3.0, 'MAXCASA', 6.0, bold=True, fill='#ffffff'))
    o.append(_t(x1 - 3, yt - 5.5 - 0.95, 'ESTUDO · NÃO EXECUTIVO', 1.9, anchor='end', bold=True, fill='#fac83c'))
    y = yt - 11
    for k, v in [('OBRA', OBRA), ('ENDEREÇO', END), ('CLIENTE', CLIENTE), ('PROJETO', PROJ), ('CONTEÚDO', s.titulo)]:
        o.append(_l(x0, y, x1, y))
        o.append(_t(x0 + 2, y - 1.4, k, 1.35, fill='#787878', top=True))
        for i, ln in enumerate(_wrap(v, 62 if k == 'CONTEÚDO' else 70)[:2]):
            o.append(_t(x0 + 2, y - 3.4 - i * 2.4, ln, 1.75, bold=(k == 'CONTEÚDO'), top=True))
        y -= 7.4 if k != 'CONTEÚDO' else 8.6
    o.append(_l(x0, y, x1, y))
    cols = [(x0, 'PRANCHA', '%s  (%d/%d)' % (s.code, int(s.code[-2:]) + 1, NF)), (x0 + 36, 'ESCALA', s.escala),
            (x0 + 66, 'DATA', DATA), (x0 + 92, 'REVISÃO', 'R03')]
    for i, (xx, k, v) in enumerate(cols):
        if i: o.append(_l(xx, y, xx, y0))
        o.append(_t(xx + 2, y - 1.4, k, 1.35, fill='#787878', top=True))
        o.append(_t(xx + 2, y - 4.2, v, 2.2 if i == 0 else 1.9, bold=True, top=True))
    o.append(_t(x0 + 2, y0 + 2.2, 'Cotas em mm · conferir em obra · pontos EB ±10 cm, PE ±150 mm · sem ART', 1.3, fill='#808080'))
    yr = yt + 1.5
    for r, d, tx in reversed(REVS):
        o.append(_t(x0 + 1, yr, r, 1.4, bold=True)); o.append(_t(x0 + 9, yr, d, 1.4, fill='#555'))
        o.append(_t(x0 + 19, yr, tx, 1.3, fill='#555')); yr += 3.2
    o.append(_t(x0 + 1, yr + 0.4, 'REVISÕES', 1.4, bold=True))
    o.append(_l(x0, yr - 0.6, x1, yr - 0.6))
    return o

def arch(s, light=True, labels=True, win=None, show_bt=True):
    wc = '#c9c9c9' if light else '#9a9a9a'
    for w in WALLS:
        s.poly(w, st='#7a7a7a', w=0.18, fill=wc)
    for w in WINS:
        s.poly(w, st='#7a7a7a', w=0.15, fill='#ffffff')
        xs = [p[0] for p in w]; ys = [p[1] for p in w]
        if max(xs) - min(xs) > max(ys) - min(ys):
            ym = (min(ys) + max(ys)) / 2; s.line((min(xs), ym), (max(xs), ym), st='#7a7a7a', w=0.12)
        else:
            xm = (min(xs) + max(xs)) / 2; s.line((xm, min(ys)), (xm, max(ys)), st='#7a7a7a', w=0.12)
    for p in STAIR:
        if len(p) == 2: s.line(p[0], p[1], st='#b5b5b5', w=0.12)
        else: s.poly(p, st='#b5b5b5', w=0.12, close=len(p) > 3)
    for p in CLARAB:
        s.poly(p, st='#7fb3d5', w=0.18, dash='1,0.8')
    for e in DOORS:
        if e['type'] == 'ARC':
            cx, cy = e['c']; r = e['r']; a0, a1 = e['a']
            if a1 < a0: a1 += 360
            pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 16)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 16))) for i in range(17)]
            s.poly(pts, st='#9a9a9a', w=0.12, close=False)
        else:
            s.poly(e['p'], st='#9a9a9a', w=0.15)
    # porta camarão do Quarto 2 (Kitchen Q4-R12): y 5065, 3 folhas de 0,68, pacote a oeste dobrando para o hall
    s.rect(220, 2140, 5050, 5080, st='#7a7a7a', w=0.15, fill='#f2f2f2')
    s.rect(100, 220, 5065, 5745, st='#7a7a7a', w=0.15, fill='#e6e6e6')
    s.line((220, 5080), (900, 5745), st='#9a9a9a', w=0.12, dash='0.8,0.6')
    if show_bt:
        nota_bt(s)
    for (x0, x1, y0, y1, lab, st) in FURN:
        s.rect(x0, x1, y0, y1, st='#b0b0b0', w=0.12, dash='0.8,0.6' if st == 'd' else None)
    x0, x1, y0, y1 = TORRE
    s.rect(x0, x1, y0, y1, st='#8a8a8a', w=0.15, fill='#ececec')
    s.text((x0 + x1) / 2, (y0 + y1) / 2 - 40, 'AT-A', h=1.6, fill='#777', anchor='middle')
    s.circ(MESA[0], MESA[1], MESA[2] / s.S, st='#b0b0b0', w=0.12)
    if labels:
        for n, x, y in ROOMS:
            s.text(x, y, n, h=2.3 if n != 'ESCRITÓRIO' else 1.8, fill='#a8a8a8', anchor='middle', bold=True)
    for lab, x, y, rot in [('J01', 7950, 8470, 90), ('J02', 7950, 6500, 90), ('J03', 7950, 4020, 90), ('J04', 7950, 1580, 90),
                           ('J05', 2950, -230, 0), ('J06', 1110, -230, 0), ('P01', 550, 6830, 90), ('P02', 3560, 3830, 90), ('P03', 4450, 2900, 0)]:
        s.text(x, y, lab, h=1.7, fill='#888', anchor='middle', rot=-rot if rot else 0)
    # norte (126° horário a partir do topo)
    if s.S == 50:
        cx, cy = 40, 30
        a = math.radians(126)
        s.add('<g><circle cx="%.1f" cy="%.1f" r="6" fill="none" stroke="#555" stroke-width="0.3"/>' % (cx, cy) +
              '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#555" stroke-width="0.5"/>' % (cx, cy, cx + 6 * math.sin(a), cy - 6 * math.cos(a)) +
              '<text x="%.1f" y="%.1f" font-size="2.4" font-family="Helvetica" text-anchor="middle">N 126°</text></g>' % (cx, cy + 10))
        if getattr(s, 'legend', True):
            yy = legend_status(s, 16, 230)
            legend_sym(s, 118, 230)
        s.ptext(16, 268, 'Escala 1:50 em A3 · coordenadas em mm na origem COMPAT-PB R00 (x: oeste → leste; y: sul → norte)', h=1.7, fill='#555')

# ------------------------------------------------------------------ símbolos
def nota_bt(s):
    """BT-3, BT-4 e BT-5 ficam atrás do pacote da porta camarão: DESATIVAR com tampa cega (decisão do usuário 02/12)."""
    red = '#c0262d'
    for pid in ('BT-3', 'BT-4', 'BT-5'):
        p = D.PONTOS_ID[pid]; x, y = p['x'], p['y']
        s.line((x - 70, y - 70), (x + 70, y + 70), st=red, w=0.35); s.line((x - 70, y + 70), (x + 70, y - 70), st=red, w=0.35)
    s.rect(80, 240, 5040, 5770, st=red, w=0.3, dash='1.0,0.6')
    s.line((240, 5400), (1300, 5600), st=red, w=0.2)
    s.text(1320, 5640, 'BT-3 · BT-4 · BT-5: DESATIVAR', h=1.5, fill=red, bold=True)
    s.text(1320, 5520, 'atrás do pacote da porta camarão (Q4-R12)', h=1.3, fill=red)
    s.text(1320, 5410, 'validar alimentação em obra · tampa cega', h=1.3, fill=red)

def sym(s, p, color=None, label=True, lab=None, size=1.0, ring=None):
    cat, x, y = p['cat'], p['x'], p['y']
    c = color or D.STATUS[p['status']]['cor']
    k = size
    X, Y = s.X(x), s.Y(y)
    dash = ' stroke-dasharray="0.6,0.4"' if p['status'] in ('OPCIONAL',) else ''
    if cat == 'LUZ':
        s.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="white" stroke="%s" stroke-width="0.3"%s/>' % (X, Y, 1.5 * k, c, dash))
        s.add('<path d="M%.2f %.2fh%.2fM%.2f %.2fv%.2f" stroke="%s" stroke-width="0.25"/>' % (X - 2.1 * k, Y, 4.2 * k, X, Y - 2.1 * k, 4.2 * k, c))
    elif cat == 'CMD':
        s.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s" stroke="#000" stroke-width="0.15"%s/>' % (X, Y, 1.25 * k, c, dash))
        s.add('<text x="%.2f" y="%.2f" font-size="%.2f" fill="white" text-anchor="middle" font-family="Helvetica" font-weight="bold">S</text>' % (X, Y + 0.6 * k, 1.6 * k))
    elif cat == 'TOM':
        s.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="white" stroke="%s" stroke-width="0.3"%s/>' % (X, Y, 1.2 * k, c, dash))
        s.add('<path d="M%.2f %.2fA%.2f %.2f 0 0 0 %.2f %.2fZ" fill="%s"/>' % (X - 1.2 * k, Y, 1.2 * k, 1.2 * k, X + 1.2 * k, Y, c))
    elif cat == 'TUE':
        s.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="#000" stroke-width="0.15"%s/>' % (X - 1.1 * k, Y - 1.1 * k, 2.2 * k, 2.2 * k, c, dash))
    elif cat == 'REDE':
        s.add('<path d="M%.2f %.2fL%.2f %.2fL%.2f %.2fZ" fill="%s" stroke="#000" stroke-width="0.15"%s/>' % (
            X, Y - 1.4 * k, X + 1.3 * k, Y + 1.0 * k, X - 1.3 * k, Y + 1.0 * k, c, dash))
    elif cat == 'MOT':
        pts = ' '.join('%.2f,%.2f' % (X + 1.4 * k * math.cos(math.radians(60 * i)), Y + 1.4 * k * math.sin(math.radians(60 * i))) for i in range(6))
        s.add('<polygon points="%s" fill="white" stroke="%s" stroke-width="0.35"%s/>' % (pts, c, dash))
        s.add('<text x="%.2f" y="%.2f" font-size="%.2f" fill="%s" text-anchor="middle" font-family="Helvetica" font-weight="bold">M</text>' % (X, Y + 0.55 * k, 1.5 * k, c))
    elif cat == 'QD':
        s.add('<rect x="%.2f" y="%.2f" width="5.5" height="3" fill="#111" stroke="#000"/>' % (X - 2.75, Y - 1.5))
        s.add('<text x="%.2f" y="%.2f" font-size="1.7" fill="white" text-anchor="middle" font-family="Helvetica" font-weight="bold">QD</text>' % (X, Y + 0.6))
    if p['status'] in ('DESATIVAR', 'ANULADO'):
        s.add('<path d="M%.2f %.2fL%.2f %.2fM%.2f %.2fL%.2f %.2f" stroke="%s" stroke-width="0.35"/>' % (
            X - 1.8, Y - 1.8, X + 1.8, Y + 1.8, X - 1.8, Y + 1.8, X + 1.8, Y - 1.8, D.STATUS[p['status']]['cor']))
    if label:
        t = lab if lab is not None else p['id']
        dx, dy, an = 2.2, 0.7, 'start'
        if x > 7500: dx, an = -2.4, 'end'
        if y < 320 and 300 < x < 7500: dx, dy, an = 0, -2.4, 'middle'
        if y > 9200: dx, dy, an = 0, 3.6, 'middle'
        if 2050 < x < 2200 and y < 5100: dx, an = -2.3, 'end'
        if p.get('id') in LBL: dx, dy, an = LBL[p['id']]
        s.add('<text x="%.2f" y="%.2f" font-size="1.55" fill="#111" text-anchor="%s" font-family="Helvetica, Arial, sans-serif">%s</text>' % (X + dx, Y + dy, an, esc(t)))

LBL = {'S-B': (-1.8, 0.7, 'end'), 'S-TV': (2.0, -1.3, 'start'), 'CX-SIN': (-2.2, -1.6, 'end'), 'QD': (0, -2.4, 'middle'),
       'T-EST': (-1.6, 3.6, 'end'), 'R-EST': (1.6, 3.6, 'start'), 'BT-3': (2.2, 2.6, 'start'), 'BT-4': (2.2, -0.6, 'start'),
       'R-RK': (0, 3.4, 'middle'), 'AP-2': (0, -2.2, 'middle'), 'RK-1': (0, 3.4, 'middle'), 'R-TV': (1.8, 3.4, 'start'),
       'TV-S': (-1.8, 3.4, 'end'), 'MP05': (0, -4.8, 'middle'), 'SP-5': (2.0, 0.8, 'start'), 'RK-2': (-1.6, -1.6, 'end'), 'MCT01': (0, 3.6, 'middle'),
       'SP-CT': (2.0, 1.0, 'start'), 'PE-08': (-1.8, -2.4, 'end'), 'TV-Q': (0, -2.4, 'middle'), 'R-QTV': (1.8, -2.4, 'start'),
       'MP02': (-2.4, 2.6, 'end'), 'MP01': (-2.4, -1.2, 'end'), 'R-Q2S': (-1.8, -2.4, 'end'), 'MP06': (1.6, -2.4, 'start'),
       'R-OFb': (1.6, -2.4, 'start'), 'T-OFb': (-1.6, -2.4, 'end'), 'T-BS': (2.2, 0.7, 'start'), 'EX01': (2.0, 2.6, 'start'),
       'EB-04': (2.0, -1.0, 'start'), 'S-Q1': (1.8, 2.8, 'start'), 'AQ-E': (1.8, 2.8, 'start'), 'TQ-L': (1.6, 5.4, 'start'),
       'S-Q2': (-1.8, -1.6, 'end'), 'TQ-R': (1.6, 2.8, 'start'), 'AQ-D': (1.6, -1.4, 'start'), 'T03': (-2.4, -1.0, 'end'),
       'R-T03': (-2.4, 2.4, 'end'), 'MP03': (-2.4, 2.6, 'end'), 'SP-3': (-2.4, -0.8, 'end'), 'T-H1': (1.6, -1.6, 'start'),
       'R-H1': (1.6, 2.8, 'start'), 'HX': (2.0, 0.7, 'start')}

def hfmt(h): return ('+%.2f' % (h / 1000)).replace('.', ',')

def table(s, X0, Y0, cols, rows, h=1.75, lh=2.9, head_fill='#ececec', maxw=None, colors=None):
    W = sum(c[1] for c in cols)
    s.prect(X0, Y0, W, lh + 0.4, fill=head_fill, w=0.2)
    x = X0
    for c in cols:
        s.ptext(x + 0.8, Y0 + lh - 0.6, c[0], h=h, bold=True); x += c[1]
    y = Y0 + lh + 0.4
    for i, r in enumerate(rows):
        if i % 2 == 1: s.prect(X0, y, W, lh, st='none', fill='#f7f7f7', w=0)
        x = X0
        for j, c in enumerate(cols):
            v = str(r[j]); lim = int(c[1] / (h * 0.5)) if c[1] > 0 else 99
            if len(v) > lim: v = v[:lim - 1] + '…'
            fill = colors(i, j, r) if colors else '#111'
            s.ptext(x + 0.8, y + lh - 0.7, v, h=h, fill=fill); x += c[1]
        y += lh
    s.pline(X0, y, X0 + W, y, w=0.2)
    return y

def wrap(s, X, Y, text, width_chars, h=2.0, lh=2.9, fill='#111', bold=False):
    words = text.split(); line = ''
    for w in words:
        if len(line) + len(w) + 1 > width_chars:
            s.ptext(X, Y, line, h=h, fill=fill, bold=bold); Y += lh; line = w
        else:
            line = (line + ' ' + w).strip()
    if line: s.ptext(X, Y, line, h=h, fill=fill, bold=bold); Y += lh
    return Y

def legend_status(s, X, Y):
    s.ptext(X, Y, 'DESTINO DO PONTO', h=2.2, bold=True); Y += 3.6
    for k, v in D.STATUS.items():
        if k == 'SUBSTITUIDO': continue
        s.add('<circle cx="%.2f" cy="%.2f" r="1.3" fill="%s"/>' % (X + 1.3, Y - 0.7, v['cor']))
        s.ptext(X + 4, Y, '%s — %s' % (k, v['txt']), h=1.8); Y += 2.9
    return Y

def legend_sym(s, X, Y):
    s.ptext(X, Y, 'SÍMBOLOS', h=2.2, bold=True); Y += 3.8
    demo = [('LUZ', 'ponto de luz na laje / caixa de passagem'), ('CMD', 'comando (interruptor, dimmer, persiana)'),
            ('TOM', 'tomada de uso geral (TUG)'), ('TUE', 'tomada de uso específico (TUE)'),
            ('REDE', 'rede / sinais (RJ45 Cat6)'), ('MOT', 'motor 127 V (persiana, cortina)')]
    old = s.X, s.Y
    for cat, t in demo:
        p = dict(cat=cat, x=0, y=0, status='NOVO', id='')
        s.X = (lambda xx, XX=X + 2: XX); s.Y = (lambda yy, YY=Y - 0.7: YY)
        sym(s, p, color='#444', label=False)
        s.X, s.Y = old
        s.ptext(X + 5, Y, t, h=1.8); Y += 3.4
    s.ptext(X, Y, 'h = altura do centro da caixa a partir do piso acabado', h=1.7, fill='#555'); Y += 2.8
    return Y

# ================================================================== PRANCHAS
SHEETS = []

# ---------------- ELI-00 capa
def sheet00():
    s = Sheet('ELI-00', 'Elétrica integrada do MainFloor — capa, escopo e legenda', escala='1:50', sub=
              'Iluminação IL-R07 + tomadas + comandos + rede + ar-condicionado, sobre a planta base (EL-006) e o Quarto 2 (Kitchen Q4)')
    s.legend = False
    arch(s)
    for p in D.PONTOS:
        sym(s, p, label=False)
    for a in D.AC:
        x0, x1, y0, y1 = a['box']; s.rect(x0, x1, y0, y1, st='#0d47a1', w=0.3, fill='#d6e6fb')
    X = 205; Y = 22
    s.ptext(X, Y, 'PROJETO ELÉTRICO INTEGRADO · ELI-R03', h=4.2, bold=True); Y += 7
    txt = ('Unifica num só projeto a iluminação (IL-R07 / C02), os comandos, as tomadas, a rede e as passagens do '
           'ar-condicionado de todo o MainFloor, com atenção à antiga cozinha, que vira Quarto 2 / escritório '
           '(Kitchen Q4-R12). Cada ponto existente da planta base, das fotos e do caderno anterior recebe um '
           'destino: manter, reaproveitar com nova função, desativar ou conferir. Tudo o que é novo está marcado.')
    Y = wrap(s, X, Y, txt, 105, h=2.3, lh=3.4) + 2
    s.ptext(X, Y, 'PRANCHAS', h=2.6, bold=True); Y += 4
    idx = [('ELI-00', 'Capa, escopo e legenda'), ('ELI-01', 'Pontos a manter e reaproveitar'),
           ('ELI-02', 'Iluminação e comandos (onde cada luz é acionada)'), ('ELI-03', 'Tomadas e pontos de força'),
           ('ELI-04', 'Rede Cat6 · quatro enlaces a partir do rack'), ('ELI-05', 'Ar-condicionado: passagens elétricas, linhas e drenos'),
           ('ELI-06', 'Quarto 2 / escritório (antiga cozinha) — ampliação 1:25 e elevações'),
           ('ELI-07', 'Quadro de circuitos e composição dos comandos'), ('ELI-08', 'Pendências e interfaces'),
           ('ELI-09', 'Rotas e metragens gerais'), ('ELI-10', 'Cabeamento trecho a trecho'),
           ('ELI-11', 'Pontos existentes a isolar'), ('ELI-12', 'Metragem comando → iluminação'),
           ('ELI-13', 'Persianas · comandos e motores')]
    for c, t in idx:
        s.ptext(X, Y, c, h=2.2, bold=True); s.ptext(X + 15, Y, t, h=2.2); Y += 3.3
    Y += 3
    cnt = {}
    for p in D.PONTOS: cnt[p['status']] = cnt.get(p['status'], 0) + 1
    s.ptext(X, Y, 'CONTAGEM POR DESTINO', h=2.6, bold=True); Y += 4
    for k in ('MANTER', 'REAPROVEITAR', 'DESATIVAR', 'ANULADO', 'CONFERIR', 'NOVO', 'OPCIONAL'):
        s.add('<circle cx="%.2f" cy="%.2f" r="1.3" fill="%s"/>' % (X + 1.3, Y - 0.7, D.STATUS[k]['cor']))
        s.ptext(X + 4, Y, '%s: %d' % (k, cnt.get(k, 0)), h=2.1); Y += 3.1
    Y += 3
    Y = legend_status(s, X, Y) + 2
    legend_sym(s, X + 105, Y - 34)
    s.ptext(X, Y, 'REGRAS DESTA REVISÃO', h=2.6, bold=True); Y += 4
    for r in ['Planta base prevalece para o existente; o que muda é nova execução.',
              'Sem automação Crestron (decisão 01/12): todo comando é local, na parede. Neutro em todas as caixas de comando, exigido pelos dimmers LED.',
              'Todas as luzes com dimmer de parede Pial Plus+ (611037 / 611039), exceto o Quarto 2 / escritório (K1D, K2D), o Zettelz e o banheiro (B1, B2), que ficam com interruptores.',
              'Onde um circuito dimerizado tem dois pontos (Q2D), o segundo é interruptor paralelo antes do dimmer. Nas arandelas Q3, a chave da peça liga e o dimmer regula.',
              'Persianas: comando local no montante de cada janela, motor 127 V no topo; integração ao Apple Home depois.',
              'Ar: as três linhas correm escondidas no forro do banheiro e do Quarto 2 até a verga da J06.',
              'Pranchas em estudo. Confirmar os pontos e as rotas em obra.']:
        Y = wrap(s, X + 2, Y, '• ' + r, 108, h=2.0, lh=2.9)
    SHEETS.append(s)

# ---------------- ELI-01 existentes
def sheet01():
    s = Sheet('ELI-01', 'Pontos existentes — manter e reaproveitar',
              'Verde indica o ponto que mantém sua função. Azul indica caixa ou infraestrutura existente reaproveitada.')
    s.legend = False
    arch(s, show_bt=False)
    pontos = [p for p in D.PONTOS if p['status'] in ('MANTER', 'REAPROVEITAR')]
    for p in pontos:
        sym(s, p)
    X = 200
    rows = [(p['id'], p['status'], AMB_S(p['amb']), p['funcao'])
            for st in ('MANTER', 'REAPROVEITAR') for p in pontos if p['status'] == st]
    cols = [('ID', 15), ('DESTINO', 25), ('AMB.', 12), ('FUNÇÃO / OBSERVAÇÃO', 151)]
    Y = table(s, X, 14, cols, rows, h=1.7, lh=2.85, colors=lambda i, j, r: D.STATUS[r[1]]['cor'] if j == 1 else '#111')
    wrap(s, X, Y + 7, 'Conferências em obra na ELI-08. Pontos confirmados para isolamento na ELI-11.', 100, h=2.1)
    SHEETS.append(s)

def AMB_S(a): return {'EST': 'estar', 'TV': 'TV', 'HALL': 'hall', 'BAN': 'banho', 'QP': 'quarto', 'OF': 'office', 'Q2': 'Q2', 'GER': '—'}[a]

# ---------------- ELI-02 iluminação e comandos
def draw_lum(s, k=1.0, labels=True):
    for pid, _, c, x, y, _ in BOXIT:
        for xx in (x, x + BOXIT_PASSO):
            s.rect(xx - BOXIT_MEIA_LARGURA, xx + BOXIT_MEIA_LARGURA,
                   y - BOXIT_MEIA_PROF, y + BOXIT_MEIA_PROF, st=CC[c], w=0.25, fill='#fff')
            for eixo in (xx - 45, xx + 45):
                s.circ(eixo, y, 0.35, st=CC[c], fill=CC[c], w=0.12)
        if labels:
            s.text(x + BOXIT_PASSO / 2, y + 170, pid + ' · ' + c, h=1.5 * k, fill=CC[c], anchor='middle')
    for sid, c, x, y in SPOTS:
        if sid.startswith(('K', 'B')):
            s.rect(x - 45, x + 45, y - 45, y + 45, st=CC[c], w=0.3, fill='white')
            s.circ(x, y, 0.45 * k * (50 / s.S), st=CC[c], fill=CC[c], w=0.1)
            if labels and s.S < 50: s.text(x + 70, y + 60, sid, h=1.5, fill=CC[c])
        elif sid.startswith('AQ'):
            s.rect(x - 70, x + 70, y - 35, y + 35, st=CC[c], w=0.3, fill=CC[c])
            if labels: s.text(x, y - 170, sid + ' (Q3)', h=1.4 * k, fill=CC[c], anchor='middle')
    s.circ(ZET['x'], ZET['y'], ZET['diam'] / 2 / s.S, st=CC['L2D'], w=0.35, dash='1,0.6')
    if labels: s.text(ZET['x'], ZET['y'] - 70, 'Z1 Zettelz Ø80 · L2D', h=1.5 * k, fill=CC['L2D'], anchor='middle')
    for fid, c, x0, y0, x1, y1 in FITAS:
        s.line((x0, y0), (x1, y1), st=CC[c], w=0.6, dash='1.2,0.5')

def lig_lines(s):
    for c, cmds in LIG.items():
        fx = [(x, y) for (sid, cc, x, y) in SPOTS if cc == c]
        fx += [(x, y) for _, _, cc, x, y, _ in BOXIT if cc == c]
        if c == 'L2D': fx = [(ZET['x'], ZET['y'])]
        if c == 'B2': fx = [((f[2] + f[4]) / 2, (f[3] + f[5]) / 2) for f in FITAS if f[1] == c]
        for cm in cmds:
            q = PT[cm]
            best = min(fx, key=lambda f: (f[0] - q['x']) ** 2 + (f[1] - q['y']) ** 2)
            mx, my = (best[0] + q['x']) / 2, (best[1] + q['y']) / 2
            # arco suave
            dx, dy = q['x'] - best[0], q['y'] - best[1]; L = math.hypot(dx, dy) or 1
            cx, cy = mx - dy / L * L * 0.12, my + dx / L * L * 0.12
            s.add('<path d="M%.2f %.2fQ%.2f %.2f %.2f %.2f" fill="none" stroke="%s" stroke-width="0.3" stroke-dasharray="1.2,0.7"/>' % (
                s.X(best[0]), s.Y(best[1]), s.X(cx), s.Y(cy), s.X(q['x']), s.Y(q['y']), CC[c]))

def sheet02():
    s = Sheet('ELI-02', 'Iluminação e comandos — onde cada circuito é acionado',
              'Grupos IL-R07, comandos de parede e pontos de alimentação. ELI-12 detalha o comprimento dos fios.')
    arch(s, show_bt=False)
    draw_lum(s)
    lig_lines(s)
    s.text(6065, 2770, 'TV DO QUARTO', h=1.6, fill='#555', anchor='middle', bold=True)
    s.text(6075, 500, 'CABECEIRA · TIJOLINHOS', h=1.6, fill='#555', anchor='middle', bold=True)
    ex, cm = PT['EX01'], PT['S-B']
    s.line((cm['x'], cm['y']), (ex['x'], ex['y']), st='#657481', w=0.24, dash='0.9,0.6')
    sym(s, ex, color='#657481', size=0.8)
    for p in D.PONTOS:
        if p['cat'] == 'LUZ' and p['status'] not in ('DESATIVAR', 'ANULADO'):
            sym(s, p, size=0.8)
        if p['cat'] == 'CMD' and any(p['id'] in cmds for cmds in LIG.values()):
            sym(s, p, color='#111')
    X = 200; Y = 14
    rows = []
    qty = {}
    for sid, c, x, y in SPOTS: qty[c] = qty.get(c, 0) + 1
    for _, _, c, *_ in BOXIT: qty[c] = qty.get(c, 0) + 4
    qty['L2D'] = 1; qty['B2'] = len(FITAS)
    for c in ['L1D', 'L2D', 'H1D', 'T1D', 'Q1D', 'Q2D', 'Q3', 'K1D', 'K2D', 'B1', 'B2']:
        cm = ' + '.join(LIG.get(c, ['na peça'])) + (' + peça' if c == 'Q3' else '')
        rows.append((c, CIRC[c]['nome'][:58], qty.get(c, ''), DIM[c], cm, QC[c]))
    rows.append(('EX01', 'Banheiro · exaustor temporizado', 1, 'interruptor', 'S-B', 'C02'))
    cols = [('CIRC.', 13), ('LUMINÁRIAS', 98), ('QTD', 9), ('COMANDO', 20), ('ONDE', 24), ('QD', 10)]
    Y = table(s, X, Y, cols, rows, h=1.65, lh=2.8, colors=lambda i, j, r: CC.get(r[0], '#111') if j == 0 else '#111') + 6
    rows = [(c[0], c[1], c[2] + ' ' + c[3], c[4]) for c in D.COMANDOS if not c[0].startswith('SP-')]
    cols = [('COMANDO', 15), ('LOCAL', 40), ('CAIXA / h', 25), ('MÓDULOS', 116)]
    Y = table(s, X, Y, cols, rows, h=1.6, lh=2.7) + 5
    for t in ['Linha tracejada: ligação do circuito ao seu comando (traçado real pelo eletroduto, não pela linha).',
              'Tudo dimerizado, exceto o Quarto 2 (K1D; K2D em paralelo S1 ↔ S2), o Zettelz (L2D) e o banheiro (B1, B2), com interruptor.',
              'Q2D tem dois pontos: o dimmer fica no S-Q1 e os dois recebem interruptor paralelo, ligado antes do dimmer. Testar com o modelo escolhido.',
              'Q3: o dimmer 611037 no S-Q2 regula as duas arandelas; a chave de cada peça liga e desliga a sua.',
              'Arandelas AQ-E / AQ-D nas caixas PE-08 / PE-09 da parede sul (cama sul, IL-R07 02/12).',
              'T1D pela ELI-R03: S-H1. A indicação S-TV do caderno IL-R07 precisa ser compatibilizada.',
              'Quarto 2: 10 lâmpadas existentes (6 K1 + 4 K2). Banheiro: 4 existentes em B1. F1/F2 têm 1,60 m cada (12 V).']:
        Y = wrap(s, X, Y, '• ' + t, 118, h=1.9, lh=2.8)
    Y += 6
    s.ptext(X, Y, 'LOCAÇÃO · 14 BOXIT DUPLO / 28 GU10', h=2.4, bold=True)
    Y = table(s, X, Y + 4, [('PAR', 17), ('GRUPO', 15), ('ALIMENTAÇÃO', 33), ('X A (mm)', 21),
             ('X B (mm)', 21), ('Y A/B (mm)', 26)],
              [(pid, c, feed, x, x + BOXIT_PASSO, y) for pid, feed, c, x, y, _ in BOXIT], h=1.8, lh=3.1)
    Y = wrap(s, X, Y + 5, 'Corpos 180 × 96 mm, eixos A/B a 230 mm, medidos na origem COMPAT-PB R00. P-T1/P-T2 são locações propostas até conferir EB-08 em obra.', 128, h=1.9, lh=2.8)
    wrap(s, X, Y + 4, 'Pranchas ELI-09, ELI-10 e ELI-12 mostram rotas, ligações e metragens.', 100, h=1.8)
    SHEETS.append(s)

# ---------------- ELI-03 tomadas
def sheet03():
    s = Sheet('ELI-03', 'Tomadas e pontos de força (TUG, TUE, motores)',
              'Cor = circuito do QD. Existentes reaproveitados onde a caixa coincide com o novo uso; alturas do centro da caixa')
    arch(s)
    ps = [p for p in D.PONTOS if p['cat'] in ('TOM', 'TUE', 'MOT', 'QD') and p['status'] not in ('ANULADO',)]
    for p in ps:
        col = CIRC_CORES.get(p['circ'], '#555') if p['status'] != 'DESATIVAR' else '#8a8a8a'
        sym(s, p, color=col, lab='%s %s' % (p['id'], hfmt(p['h'])) if p['cat'] != 'QD' else 'QD')
    X = 200; Y = 14
    rows = []
    for p in sorted(ps, key=lambda q: (q['circ'] or 'Z', q['id'])):
        if p['cat'] == 'QD': continue
        rows.append((p['circ'] or '—', p['id'], hfmt(p['h']), p['status'], p['funcao']))
    cols = [('CIRC.', 11), ('ID', 15), ('h', 10), ('DESTINO', 21), ('USO', 141)]
    table(s, X, Y, cols, rows, h=1.55, lh=2.5,
          colors=lambda i, j, r: (CIRC_CORES.get(r[0], '#111') if j == 0 else D.STATUS[r[3]]['cor'] if j == 3 else '#111'))
    SHEETS.append(s)

# ---------------- ELI-04 rede / motores
def sheet04():
    s = Sheet('ELI-04', 'Rede Cat6 — distribuição a partir do rack da sala de TV',
              'Quatro cabos dedicados em estrela. Modem da operadora, distribuição LAN e alimentação do rack no CT-TV.')
    s.legend = False
    arch(s, show_bt=False)
    C = CAB()
    wan = C['wan']
    for link in (C['rede'][0], *C['rede'][2:]):
        s.poly(link['rota'], st='#1f5fbf', w=0.54, close=False, dash='1.3,0.6')
    s.poly(wan['rota'], st='#657481', w=0.40, close=False, dash='0.7,0.7')
    for pid, label in [('CX-SIN', 'CX-SIN · WAN'), ('CT-TV', 'CT-TV'), ('R-RK', 'RJ01/02'),
                       ('R-QTV', 'RJ03'), ('R-Q2', 'RJ04')]:
        sym(s, PT[pid], color='#1f5fbf', label=False)
        p = PT[pid]
        shift = -170 if pid in ('R-RK', 'R-QTV') else 160
        s.text(p['x'] + 100, p['y'] + shift, label, h=1.8, fill='#173f78', bold=True)
    X, Y = 205, 18
    s.ptext(X, Y, 'ENLACES LAN · Cat6', h=3, bold=True)
    nomes = {'R-RK': 'Rack da sala de TV', 'R-QTV': 'TV do quarto principal', 'R-Q2': 'Mesa do Quarto 2'}
    rows = [(r['id'], r['de'], r['para'], nomes[r['para']], num(r['cabo'])) for r in C['rede']]
    Y = table(s, X, Y + 7, [('CABO', 14), ('ORIGEM', 18), ('PONTO', 19), ('DESTINO', 96), ('Cat6 m', 18)],
              rows, h=2.15, lh=5) + 7
    s.ptext(X, Y, 'Total Cat6 LAN · %s m' % num(C['rede_total']), h=2.7, bold=True)
    Y = wrap(s, X, Y + 9, 'RJ01 e RJ02 são dois cabos no mesmo trajeto local do rack. RJ03 e RJ04 seguem diretamente do CT-TV para seus destinos.', 83, h=2.25, lh=4)
    Y = wrap(s, X, Y + 6, 'Linha cinza · Entrada da operadora CX-SIN → CT-TV, com %s m estimados de cabo. Confirmar com a operadora o meio de entrada (fibra ou Cat6).' % num(wan['cabo']), 83, h=2.25, lh=4)
    Y = wrap(s, X, Y + 6, 'Linhas azuis · Rotas LAN estimadas. A metragem inclui fator de rota 1,10 e 0,30 m de sobra em cada ponta. Conferir as passagens em obra.', 83, h=2.25, lh=4)
    wrap(s, X, Y + 6, 'Alimentação do rack · BT-TV no C10. As caixas de sinais preservadas podem permanecer como dutos secos.', 83, h=2.25, lh=4)
    SHEETS.append(s)

# ---------------- ELI-05 ar-condicionado
def sheet05():
    s = Sheet('ELI-05', 'Ar-condicionado — passagens elétricas, linhas frigorígenas e drenos',
              'Três evaporadoras hi-wall; linhas + cabo PP no plenum dos forros do banheiro (+2,33) e do Quarto 2 (+2,46 / +2,32) até a verga da J06')
    arch(s)
    s.rect(2240, 3672, 2284, 4845, st='#4a90d9', w=0.2, fill='#e3f0fb', op=0.9)
    s.text(2956, 4520, 'forro banho +2,33', h=1.6, fill='#1f5fbf', anchor='middle'); s.text(2956, 4370, 'plenum ~290', h=1.5, fill='#1f5fbf', anchor='middle')
    s.rect(100, 2140, 2184, 5065, st='#4a90d9', w=0.2, fill='#e9f3fc')
    s.rect(100, 2140, 100, 2184, st='#4a90d9', w=0.2, fill='#dcecfa')
    s.text(1120, 5250 - 400, 'F1 +2,46 · plenum ~160', h=1.5, fill='#1f5fbf', anchor='middle')
    s.text(1120, 1950, 'F2 +2,32 · plenum ~300', h=1.5, fill='#1f5fbf', anchor='middle')
    for nm, (x0, x1, y0, y1) in D.AC_ANTIGOS:
        s.rect(x0, x1, y0, y1, st='#c0262d', w=0.25, dash='0.8,0.6'); s.line((x0, y0), (x1, y1), st='#c0262d', w=0.2)
        s.text(x0, y1 + 60, nm + ' superado', h=1.5, fill='#c0262d')
    for nm, (x0, x1, y0, y1) in D.AC_R02:
        s.rect(x0, x1, y0, y1, st='#c0262d', w=0.25, dash='0.8,0.6'); s.line((x0, y0), (x1, y1), st='#c0262d', w=0.2)
        s.text(x0 + 20, (y1 + 60) if nm.startswith('AC-S') else (y0 - 170), nm + ' superado', h=1.4, fill='#c0262d')
    for a in D.AC:
        x0, x1, y0, y1 = a['box']
        s.rect(x0, x1, y0, y1, st='#0d47a1', w=0.4, fill='#bcd7f5')
        s.poly(a['rota'], st='#0d47a1', w=0.7, close=False)
        lx = (x0 + x1) / 2; ly = y1 + 140 if a['id'] != 'AC-Q1' else y0 - 260
        s.text(lx, ly, '%s · %s BTU · %s' % (a['id'], a['btu'], a['circ']), h=1.7, fill='#0d47a1', anchor='middle', bold=True)
    s.poly(D.TRONCO_AC, st='#0d47a1', w=1.1, close=False)
    s.text(1760, -380, 'saída pela verga da J06 → condensadora (local a definir)', h=1.6, fill='#0d47a1')
    s.rect(1450, 1950, -700, -480, st='#0d47a1', w=0.3, fill='#ffffff', dash='0.8,0.6'); s.text(1700, -640, 'CD', h=1.6, fill='#0d47a1', anchor='middle')
    for nm, x, y in D.DRENOS:
        s.circ(x, y, 0.9, st='#00838f', fill='#00838f', w=0.1); s.text(x + 80, y - 200, nm, h=1.5, fill='#00838f')
    s.poly(D.DRENO_AC, st='#00838f', w=0.45, close=False, dash='0.8,0.5')
    s.text(4950, 2900, 'dreno conjunto AC-S + AC-Q1, i ≥ 1 % → HB-09', h=1.4, fill='#00838f')
    s.poly(D.DRENO_Q4, st='#00838f', w=0.45, close=False, dash='0.8,0.5')
    # alimentação 220 V
    s.poly([(1350, 7080), (1350, 5200), (1700, 5065), (1700, 4600)], st='#c62828', w=0.4, close=False, dash='1.5,0.6')
    s.text(1400, 6000, '220 V: QD → forro Q2 (C12–C14)', h=1.5, fill='#c62828', rot=-90)
    sym(s, PT['QD'])
    X = 200; Y = 14
    rows = [(a['id'], AMB_S(a['amb']), a['btu'], a['circ'], '%s a %s' % (hfmt(a['h'][0]), hfmt(a['h'][1])), a['face'], a['dreno']) for a in D.AC]
    cols = [('AC', 12), ('AMB.', 11), ('BTU', 13), ('CIRC.', 10), ('ALTURA', 22), ('POSIÇÃO', 58), ('DRENO', 72)]
    Y = table(s, X, Y, cols, rows, h=1.6, lh=2.8) + 6
    s.ptext(X, Y, 'POR EVAPORADORA', h=2.2, bold=True); Y += 3.6
    for t in ['Ponto de força 220 V (caixa 4×2, h +2,30, ao lado da evaporadora) e eletroduto de 1" que segue com a linha frigorígena até a condensadora: cabo PP de interligação e comunicação.',
              'Circuito exclusivo bipolar no QD (C12, C13, C14), DR recomendado. Se o aparelho for alimentado pela condensadora (multi-split), o circuito termina nela e a caixa da evaporadora vira passagem.',
              'Linhas de cobre isoladas (1/4" + 3/8" ou 1/2"), sempre com caimento do dreno independente da linha.']:
        Y = wrap(s, X + 2, Y, '• ' + t, 116, h=1.9, lh=2.8)
    Y += 2
    s.ptext(X, Y, 'ROTA', h=2.2, bold=True); Y += 3.6
    for t in ['AC-S e AC-Q1 (R03): costas com costas na divisória drywall sala de TV × quarto, eixo x 6340. Linhas, cabos e dreno sobem juntos dentro da divisória e correm a +2,45/+2,55 sobre a verga da P03 até a parede leste do banheiro.',
              'Do banheiro em diante: plenum do forro +2,33 em y ~3106, paralelo ao duto do EX01 (y 3534), até o forro do Quarto 2. Dreno conjunto desce na parede leste do banheiro até o HB-09.',
              'AC-Q4: sai por trás, já dentro do forro F1.',
              'As três seguem juntas pelo forro do Quarto 2 (x ≈ 1700, fora das linhas de spots em x 820 / 1420) até a verga da J06.',
              'Alimentação: do QD pelo hall até o forro do Quarto 2. Preferir o eletroduto do antigo circuito da cozinha, se existir; senão, aparente pintado ou dentro do armário técnico.']:
        Y = wrap(s, X + 2, Y, '• ' + t, 116, h=1.9, lh=2.8)
    Y += 2
    # corte esquemático do forro F1
    s.ptext(X, Y + 2, 'CORTE ESQUEMÁTICO · FORRO F1 DO QUARTO 2 (1:10)', h=2.0, bold=True); Y += 5
    bx, by = X + 5, Y
    s.prect(bx, by, 110, 2.5, fill='#bdbdbd', w=0.2); s.ptext(bx + 112, by + 2, 'laje +2,62', h=1.7)
    s.prect(bx, by + 16, 110, 1.25, fill='#eeeeee', w=0.2); s.ptext(bx + 112, by + 17.5, 'forro F1 +2,46 (gesso)', h=1.7)
    for i in range(3):
        cx = bx + 20 + i * 14
        s.add('<circle cx="%.2f" cy="%.2f" r="2.2" fill="#bcd7f5" stroke="#0d47a1" stroke-width="0.3"/>' % (cx, by + 11))
        s.add('<circle cx="%.2f" cy="%.2f" r="1.7" fill="#bcd7f5" stroke="#0d47a1" stroke-width="0.3"/>' % (cx + 5, by + 11.5))
    s.prect(bx + 66, by + 9.5, 6, 4, fill='#ffcdd2', st='#c62828', w=0.25); s.ptext(bx + 74, by + 12.5, 'eletrodutos', h=1.6)
    s.ptext(bx, by + 22, 'três pares isolados lado a lado, ~50 mm de altura; o vão útil é ~107 mm', h=1.7, fill='#555')
    SHEETS.append(s)

# ---------------- ELI-06 Quarto 2 ampliado + elevações
def sheet06():
    s = Sheet('ELI-06', 'Quarto 2 / escritório (antiga cozinha) — planta 1:25 e elevações 1:30',
              'Planta com luz, comandos, tomadas, rede e AC; elevação oeste (bancada e torre AT-A) e elevação leste (nichos, S1 / S2)',
              scale=25, origin=(25, 266), escala='1:25 · 1:30', off=(0, 0))
    s.legend = False
    arch(s, labels=False)
    # recorte da planta: só o Quarto 2 e o hall
    s.add('<rect x="%.2f" y="0" width="%.2f" height="297" fill="white"/>' % (s.X(2420), 420 - s.X(2420)))
    s.add('<rect x="0" y="0" width="%.2f" height="%.2f" fill="white"/>' % (s.X(2420), s.Y(5950)))
    s.add('<rect x="0" y="%.2f" width="%.2f" height="%.2f" fill="white"/>' % (s.Y(-260), s.X(2420), 297 - s.Y(-260)))
    s.rect(100, 2140, 2184, 5065, st='#4a90d9', w=0.15, dash='1,0.6')
    s.text(1120, 2215, 'degrau do forro (y 2184): F2 +2,32 ao sul · F1 +2,46 ao norte', h=1.5, fill='#1f5fbf', anchor='middle')
    for (sid, c, x, y) in SPOTS:
        if sid.startswith('K'):
            s.rect(x - 45, x + 45, y - 45, y + 45, st=CC[c], w=0.35, fill='white'); s.circ(x, y, 0.9, st=CC[c], fill=CC[c], w=0.1)
            s.text(x + 70, y + 70, sid + ' · ' + c, h=1.5, fill=CC[c])
    for c, cmds in (('K1D', ['S1']), ('K2D', ['S1', 'S2'])):
        fx = [(x, y) for (sid, cc, x, y) in SPOTS if cc == c]
        for cm in cmds:
            q = PT[cm]; b = min(fx, key=lambda f: (f[0] - q['x']) ** 2 + (f[1] - q['y']) ** 2)
            s.line(b, (q['x'], q['y']), st=CC[c], w=0.3, dash='1.2,0.7')
    a = D.AC[2]; x0, x1, y0, y1 = a['box']; s.rect(x0, x1, y0, y1, st='#0d47a1', w=0.4, fill='#bcd7f5')
    s.text(x1 + 40, y0 - 120, 'AC-Q4 · +2,08 a +2,38 · parede do banheiro', h=1.6, fill='#0d47a1')
    s.poly([(1700, 3116), (1700, 100)], st='#0d47a1', w=0.8, close=False); s.poly(a['rota'], st='#0d47a1', w=0.6, close=False)
    s.text(1760, 3400, 'linhas AC-S / AC-Q1 / AC-Q4 no forro → J06', h=1.5, fill='#0d47a1', rot=-90)
    for p in D.PONTOS:
        if -50 < p['x'] < 2300 and -100 < p['y'] < 5950 and p['amb'] in ('Q2', 'HALL') and p['id'] not in ('QD', 'CX-SIN', 'ES'):
            col = CIRC_CORES.get(p['circ'], '#555') if p['cat'] in ('TOM', 'TUE', 'MOT') else None
            if p['status'] in ('DESATIVAR', 'OPCIONAL'): col = None
            lab = p['id'] + (' ' + hfmt(p['h']) if p['cat'] in ('TOM', 'TUE', 'REDE', 'CMD') else '')
            sym(s, p, color=col, lab=lab, size=1.15)
    s.ptext(25, 283, 'PLANTA 1:25 · QUARTO 2 + HALL', h=2.2, bold=True)
    # ------- elevações 1:25 (eixo horizontal = y do modelo)
    def elev(title, X0, Y0, rev, items):
        S = 30.0; W = 4965 / S
        f = (lambda y: X0 + (5065 - y) / S) if rev else (lambda y: X0 + (y - 100) / S)
        z = lambda h: Y0 - h / S
        s.ptext(X0, z(2620) - 5, title, h=2.2, bold=True)
        s.prect(X0, z(2620) - 1.5, W, 1.5, fill='#bdbdbd', w=0.2)
        s.pline(X0, Y0, X0 + W, Y0, w=0.4)
        a1, b1 = sorted((f(100), f(2184))); c1, d1 = sorted((f(2184), f(5065)))
        s.prect(a1, z(2320), b1 - a1, 1.0, fill='#dcecfa', st='#4a90d9', w=0.2)
        s.prect(c1, z(2460), d1 - c1, 1.0, fill='#e9f3fc', st='#4a90d9', w=0.2)
        s.ptext(a1 + 1, z(2320) - 0.8, 'F2 +2,32', h=1.4, fill='#1f5fbf'); s.ptext(c1 + 1, z(2460) - 0.8, 'F1 +2,46', h=1.4, fill='#1f5fbf')
        for kind, y0, y1, h0, h1, lab in items:
            X1, X2 = sorted((f(y0), f(y1)))
            st = dict(sol=('#555', '#f1f1f1', None), mar=('#8d6e63', '#efe4d6', None), ac=('#0d47a1', '#bcd7f5', None),
                      tra=('#888', 'none', '0.8,0.6'))[kind]
            s.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" stroke="%s" fill="%s" stroke-width="0.25"%s/>' % (
                X1, z(h1), X2 - X1, (h1 - h0) / S, st[0], st[1], (' stroke-dasharray="%s"' % st[2]) if st[2] else ''))
            if lab: s.ptext((X1 + X2) / 2, z(h1) + 2.6, lab, h=1.45, fill='#555', anchor='middle')
        s.ptext(X0, Y0 + 3.2, 'sul' if not rev else 'norte (hall)', h=1.5, fill='#777')
        s.ptext(X0 + W, Y0 + 3.2, 'norte (hall)' if not rev else 'sul (J06)', h=1.5, fill='#777', anchor='end')
        return f, z
    def dots(f, z, ids):
        for i, pid in enumerate(ids):
            p = PT[pid]; X, Y = f(p['y']), z(p['h'])
            col = '#111' if p['cat'] == 'CMD' else CIRC_CORES.get(p['circ'], '#555')
            if p['status'] in ('DESATIVAR', 'OPCIONAL', 'CONFERIR'): col = D.STATUS[p['status']]['cor']
            if p['cat'] == 'REDE':
                s.add('<path d="M%.2f %.2fl1.2 2l-2.4 0Z" fill="%s" stroke="#000" stroke-width="0.12"/>' % (X, Y - 1.2, col))
            else:
                s.add('<rect x="%.2f" y="%.2f" width="2.6" height="2.0" fill="%s" stroke="#000" stroke-width="0.12"/>' % (X - 1.3, Y - 1.0, col))
            dy = -2.0 if i % 2 == 0 else 3.6
            s.ptext(X, Y + dy, '%s %s' % (pid, hfmt(p['h'])), h=1.35, anchor='middle')
    fo, zo = elev('ELEVAÇÃO OESTE · bancada, nichos e torre AT-A (1:30)', 123, 124, False, [
        ('sol', 1700, 2300, 0, 2320, 'torre AT-A'), ('mar', 2300, 4790, 700, 750, ''), ('mar', 2300, 4790, 0, 700, 'bancada · tampo +0,75'),
        ('mar', 2300, 4790, 1250, 1290, ''), ('mar', 2300, 4790, 1730, 1770, ''), ('mar', 2300, 4790, 2210, 2250, 'nichos 0,28'),
        ('mar', 2300, 2300, 0, 0, ''), ('tra', 130, 1030, 0, 850, 'sofá-cama')])
    dots(fo, zo, ['T-SW', 'SP-6', 'T-AQ', 'MQ', 'T-Q2a', 'T08', 'T09', 'R-Q2', 'BT-1', 'BT-2'])
    fe, ze = elev('ELEVAÇÃO LESTE · nichos de livros, S1 / S2 e porta do hall (1:30)', 123, 227, True, [
        ('mar', 2300, 4830, 1000, 2250, 'nichos de livros 0,25'), ('tra', 910, 2184, 0, 2320, 'drywall nova'),
        ('tra', 130, 1030, 0, 850, 'sofá-cama')])
    dots(fe, ze, ['S1', 'T05', 'T06', 'T-NB', 'R-Q2N', 'T-NU', 'S2', 'T-SE'])
    Yn = wrap(s, 123, 240, 'Caixas existentes (T05, T06, T08, T09, BT-1, BT-2, T-NB, T-NU, T-SE): conferir a altura. Na bancada, até +1,15 ficam; acima disso, rebaixar a +0,95.', 105, h=1.6, lh=2.5, fill='#c0262d') + 1
    wrap(s, 123, Yn, 'Quarto 2 sem dimmer (decisão 01/12): S1 = K1D interruptor + K2D paralelo (1 módulo livre) · S2 = K2D paralelo · DRV-L2 = reserva seca · spots da IL-R07 por EB-02 (K1D) e EB-01 (K2D).', 105, h=1.6, lh=2.5)
    SHEETS.append(s)

# ---------------- ELI-07 circuitos e comandos
def sheet07():
    s = Sheet('ELI-07', 'Quadro de circuitos (QD) e composição dos comandos', escala='—', sub=
              'Proposta de distribuição para a troca de fiação; disjuntores a confirmar com o eletricista após abrir o QD e conferir o ramal')
    X, Y = 16, 18
    s.ptext(X, Y, 'QUADRO DE CIRCUITOS — PROPOSTA', h=3.0, bold=True); Y += 4
    cols = [('CIRC.', 14), ('ATENDE', 150), ('V', 12), ('DISJ. (A)', 18), ('CABO mm²', 18), ('CARGA', 22), ('PROTEÇÃO', 22)]
    Y = table(s, X, Y, cols, D.CIRCUITOS, h=2.0, lh=3.4, colors=lambda i, j, r: CIRC_CORES.get(r[0], '#111') if j == 0 else '#111') + 4
    for t in ['QD existente junto à P01: trocar disjuntores; DR 30 mA em todos os circuitos de tomadas, banheiro, Quarto 2 e iluminação (NBR 5410); DPS classe II; barramento de terra; identificar cada circuito na porta.',
              'Circuitos da antiga cozinha (forno, micro-ondas, bancada, máquina) são desligados. O de 220 V e maior seção, se existir, passa a alimentar o AC-Q4.',
              'Iluminação: um circuito de proteção por zona (C01–C03); dentro dele, um retorno por grupo de luminárias até o seu comando na parede.',
              'Disjuntores e seções são indicativos (127 / 220 V, Enel SP). Confirmar demanda total e o disjuntor geral com o eletricista.']:
        Y = wrap(s, X, Y, '• ' + t, 150, h=2.0, lh=3.0)
    Y += 4
    s.ptext(X, Y, 'COMPOSIÇÃO DOS COMANDOS', h=3.0, bold=True); Y += 4
    rows = [(c[0], c[1], c[2], c[3], c[4]) for c in D.COMANDOS]
    cols = [('ID', 16), ('LOCAL', 62), ('CAIXA', 30), ('h', 14), ('MÓDULOS (Legrand Pial Plus+ de referência)', 160)]
    Y = table(s, X, Y, cols, rows, h=1.9, lh=3.2) + 4
    s.ptext(X, Y, 'Dimmers (6): 4 × 611037, rotativo LED 1 módulo (H1D, Q1D, Q2D, Q3) e 2 × 611039, digital universal 2 módulos (L1D, T1D). Zettelz, Quarto 2 e banheiro sem dimmer.', h=2.0); Y += 3
    s.ptext(X, Y, 'Interruptores: K1D, L2D (Zettelz), B1, B2 e EX01 simples; 2 pares de paralelos (K2D: S1 ↔ S2; Q2D: S-Q1 ↔ S-Q2). Botoeiras de persiana: 5 (J01–J05); J06 opcional. Cortina CT01 removida.', h=2.0)
    SHEETS.append(s)

# ---------------- ELI-08 pendências
def sheet08():
    s = Sheet('ELI-08', 'Pendências, interfaces e próximos passos', escala='—', sub=
              'O que precisa estar fechado antes de liberar para obra; interfaces com Lighting, Kitchen, Bath, Living e Air')
    X, Y = 16, 20
    s.ptext(X, Y, 'PENDÊNCIAS E INTERFACES', h=3.0, bold=True); Y += 4
    cols = [('TEMA', 24), ('O QUE FALTA', 356)]
    Y = table(s, X, Y, cols, D.PENDENCIAS, h=2.0, lh=3.6) + 6
    s.ptext(X, Y, 'ALTURAS PADRÃO (centro da caixa, salvo indicação)', h=2.6, bold=True); Y += 4
    for t in ['Comandos +1,10 · cabeceira +0,75 · TUG baixa +0,30 · bancada do Quarto 2 +0,95 (ou existente até +1,15) · atrás das TVs +1,25 · motores +2,50 (Quarto 2: no forro) · evaporadoras +2,00 a +2,55.',
              'Caixa 4×2 leva até 3 módulos e 4×4 até 6; o dimmer 611039 ocupa 2 módulos. Neutro em todas as caixas de comando.']:
        Y = wrap(s, X, Y, '• ' + t, 190, h=2.1, lh=3.1)
    Y += 4
    s.ptext(X, Y, 'FONTES', h=2.6, bold=True); Y += 4
    for t in ['01.2 MaxHaus Mobi / 4.1 Planta Base / PLANTA_ELETRICA.PDF (EL-006 rev.09).', '7.1 AutoCAD / 2026-12-01_COMPAT-PB-R00 (pontos EB, base transferida, NE-01…08).',
              '2.1 Lightining / IL_R07_CAD_A3_MAXCASA (caderno consolidado). Ver decisões de 02/12 no contexto compartilhado.',
              '4.1 Kitchen / 2026-12-01_Estudo_04_Quarto_Escritorio / Executivo Q4-R12 (porta, bancada, rede e forros).',
              '7.1 AutoCAD / 2026-11-17_CADERNOS-R00 (T01…T09, T17, T20, QD, AC01/AC02 do Caderno Alt. A).', 'ARQUITETURA_MASTER.md e CONTEXTO_COMPARTILHADO.md (interfaces e decisões posteriores).']:
        Y = wrap(s, X, Y, '• ' + t, 190, h=2.0, lh=3.0)
    SHEETS.append(s)


# ================================================================== CABEAMENTO (ELI-09 / ELI-10)
_CAB = None
def CAB():
    global _CAB
    if _CAB is None: _CAB = CB.calcular(D, SPOTS_3D, BOXIT, LIG, QC)
    return _CAB

XS_COTA = [0, 100, 2140, 2240, 3672, 3772, 7749, 7849]
YS_COTA = [0, 100, 2184, 2284, 3060, 3160, 4923, 5143, 5867, 7480, 9432]
def mfmt(mm): return ('%.2f' % (mm / 1000)).replace('.', ',')
def cotas(s):
    st = '#444'
    yb = -650
    s.line((XS_COTA[0], yb), (XS_COTA[-1], yb), st=st, w=0.15)
    for x in XS_COTA:
        s.line((x, yb - 90), (x, yb + 90), st=st, w=0.15); s.line((x, -60), (x, yb + 60), st='#bbb', w=0.08)
    for a, b in zip(XS_COTA, XS_COTA[1:]):
        if b - a >= 400: s.text((a + b) / 2, yb + 60, mfmt(b - a), h=1.35, fill=st, anchor='middle')
    s.line((XS_COTA[0], yb - 380), (XS_COTA[-1], yb - 380), st=st, w=0.15)
    for x in (XS_COTA[0], XS_COTA[-1]): s.line((x, yb - 470), (x, yb - 290), st=st, w=0.15)
    s.text(XS_COTA[-1] / 2, yb - 320, 'total ' + mfmt(XS_COTA[-1]), h=1.5, fill=st, anchor='middle', bold=True)
    xl = -650
    s.line((xl, YS_COTA[0]), (xl, YS_COTA[-1]), st=st, w=0.15)
    for y in YS_COTA:
        s.line((xl - 90, y), (xl + 90, y), st=st, w=0.15)
    for a, b in zip(YS_COTA, YS_COTA[1:]):
        if b - a >= 400: s.text(xl - 60, (a + b) / 2, mfmt(b - a), h=1.35, fill=st, anchor='middle', rot=-90)
    s.line((xl - 380, YS_COTA[0]), (xl - 380, YS_COTA[-1]), st=st, w=0.15)
    s.text(xl - 440, YS_COTA[-1] / 2, 'total ' + mfmt(YS_COTA[-1]), h=1.5, fill=st, anchor='middle', rot=-90, bold=True)

def sheet09():
    s = Sheet('ELI-09', 'Cabeamento — rotas, cotas e metragem por trecho',
              'Cada linha liga QD → comando → luz / tomada pela laje (+2,62) com descidas na parede; número do trecho · comprimento de eletroduto em m (fator de rota 1,10). Cotas da planta base COMPAT-PB R00.',
              origin=(30, 205))
    arch(s, labels=False)
    cotas(s)
    C = CAB()
    for i, g in enumerate(C['seg'], 1):
        col = CIRC_CORES.get(g['circ'], '#555')
        dash = '1.0,0.6' if g['via'] == 'parede' else None
        s.poly(g['rota'], st=col, w=0.35, close=False, dash=dash, op=0.85)
        (ax, ay), (bx, by), (cx, cy) = g['rota']
        mx, my = ((ax + bx) / 2, ay) if abs(bx - ax) >= abs(cy - by) else (bx, (by + cy) / 2)
        s.text(mx, my + 40, '%d·%s' % (i, ('%.1f' % (g['L'] / 1000)).replace('.', ',')), h=1.05, fill=col, anchor='middle')
    for p in D.PONTOS:
        if p['status'] in CB.ATIVOS and p['cat'] != 'REDE':
            s.circ(p['x'], p['y'], 0.45, st='#111', fill='#111', w=0.05)
    q = PT['QD']; s.rect(q['x'] - 200, q['x'] + 200, q['y'] - 120, q['y'] + 120, st='#000', w=0.3, fill='#000')
    s.text(q['x'], q['y'] + 200, 'QD', h=1.8, bold=True, anchor='middle')
    # resumo à direita
    X, Y = 215, 16
    s.ptext(X, Y, 'METRAGEM POR CIRCUITO', h=2.4, bold=True); Y += 3.6
    rows = []
    for c in [r[0] for r in D.CIRCUITOS]:
        if c in C['porcirc']:
            d = C['porcirc'][c]; rows.append((c, d['n'], ('%.1f' % d['eletro']).replace('.', ','), ('%.1f' % d['cabo']).replace('.', ',')))
    rows.append(('TOTAL', sum(d['n'] for d in C['porcirc'].values()), ('%.1f' % C['eletro']).replace('.', ','), ('%.1f' % sum(d['cabo'] for d in C['porcirc'].values())).replace('.', ',')))
    Y = table(s, X, Y, [('CIRC.', 16), ('TRECHOS', 18), ('ELETRODUTO m', 26), ('CABO m', 22)], rows, h=1.7, lh=2.7,
              colors=lambda i, j, r: CIRC_CORES.get(r[0], '#111') if j == 0 else '#111') + 4
    s.ptext(X, Y, 'CABO POR SEÇÃO E COR (com sobras)', h=2.4, bold=True); Y += 3.6
    rows = []
    for (sec, cor), m in sorted(C['cabos'].items()):
        rows.append((('%.1f' % sec).replace('.', ',') + ' mm²', cor, ('%.0f' % m), '%d' % math.ceil(m * 1.10 / 100)))
    rows.append(('PP 4×1,5', 'interligação AC (evap. → cond.)', '%.0f' % C['pp_total'], '—'))
    rows.append(('Cat6 U/UTP', 'rede (estrela no rack)', '%.0f' % C['rede_total'], '%d cx 305 m' % max(1, math.ceil(C['rede_total'] * 1.1 / 305))))
    Y = table(s, X, Y, [('SEÇÃO', 22), ('COR / USO', 50), ('m', 12), ('ROLOS 100 m', 22)], rows, h=1.7, lh=2.7) + 4
    for t in ['Linha cheia: pela laje (sobe/desce nas paredes). Tracejada: pela parede entre caixas baixas vizinhas.',
              'Comprimento = subida + |Δx| + |Δy| + descida, × 1,10. Cabo = eletroduto × condutores + 0,30 m por condutor em cada caixa. Rolos com +10 %.',
              'Pontos CONFERIR (EB-08, T-BS…) foram incluídos. Estimativa para orçamento: conferir em obra antes de comprar. Cat6 LAN exclui a entrada da operadora.']:
        Y = wrap(s, X, Y, '• ' + t, 80, h=1.7, lh=2.6)
    SHEETS.append(s)

def sheet10():
    s = Sheet('ELI-10', 'Quadro de ligações — trecho a trecho', escala='—', sub=
              'De onde para onde vai cada eletroduto, com comprimento, condutores e metragem de cabo; numeração igual à da ELI-09')
    C = CAB()
    rows = []
    for i, g in enumerate(C['seg'], 1):
        rows.append((i, g['circ'], g['grupo'][:22], g['de'], g['para'], g['via'], ('%.2f' % (g['L'] / 1000)).replace('.', ','),
                     ' '.join(g['cond']), ('%.1f' % g['secao']).replace('.', ','), ('%.1f' % g['cabo']).replace('.', ',')))
    cols = [('Nº', 8), ('CIRC.', 11), ('GRUPO', 36), ('DE', 17), ('PARA', 17), ('VIA', 12), ('ELETR. m', 15), ('CONDUTORES', 24), ('mm²', 9), ('CABO m', 14)]
    half = (len(rows) + 1) // 2
    clr = lambda i, j, r: CIRC_CORES.get(r[1], '#111') if j == 1 else '#111'
    table(s, 14, 16, cols, rows[:half], h=1.45, lh=2.45, colors=clr)
    Y = table(s, 14 + 172 + 8, 16, cols, rows[half:], h=1.45, lh=2.45, colors=clr) + 4
    X = 194
    s.ptext(X, Y, 'AR-CONDICIONADO · CABO PP 4×1,5 (evaporadora → condensadora)', h=2.0, bold=True); Y += 3.2
    for a in C['pp']:
        s.ptext(X + 2, Y, '%s: %s m' % (a['ac'], ('%.1f' % (a['L'] / 1000)).replace('.', ',')), h=1.7); Y += 2.6
    Y += 2
    s.ptext(X, Y, 'REDE · quatro cabos LAN a partir do CT-TV', h=2.0, bold=True); Y += 3.2
    txt = ' · '.join('%s → %s · %s m' % (r['id'], r['para'], num(r['cabo'])) for r in C['rede'])
    Y = wrap(s, X + 2, Y, txt, 100, h=1.6, lh=2.5)
    Y += 2
    Y = wrap(s, X, Y, 'Cores: F preto · F2 vermelho (220 V) · N azul-claro · PE verde-amarelo · R retorno branco · T paralelo cinza · S/D motor marrom/laranja.', 100, h=1.6, lh=2.5)
    SHEETS.append(s)

def num(value):
    return ('%.2f' % value).replace('.', ',')


def sheet11():
    s = Sheet('ELI-11', 'Pontos existentes a isolar',
              'Os X vermelhos identificam caixas existentes a desativar. O quadro indica o destino de cada ponto.')
    s.legend = False
    arch(s, show_bt=False)
    pontos = [p for p in D.PONTOS if p['status'] == 'DESATIVAR']
    etiquetas = {'BT-3': 4930, 'BT-4': 5280, 'BT-5': 5700}
    for p in pontos:
        x, y = p['x'], p['y']
        for d in (-1, 1):
            s.line((x - 60, y - d * 60), (x + 60, y + d * 60), st='#b32630', w=0.43)
        if p['id'] in etiquetas:
            dy = etiquetas[p['id']]
            s.line((x, y), (x + 570, dy), st='#b32630', w=0.15)
            s.text(x + 610, dy, p['id'], h=2, fill='#b32630', bold=True)
        else:
            s.text(x + 140, y + 110, p['id'], h=2, fill='#b32630', bold=True)
    X = 203
    rows = [(p['id'], AMB_S(p['amb']), hfmt(p['h']), p['funcao']) for p in pontos]
    Y = table(s, X, 19, [('PONTO', 16), ('AMB.', 16), ('ALTURA', 17), ('DESTINO DA CAIXA', 143)], rows, h=1.92, lh=4.3)
    Y = wrap(s, X, Y + 10, 'Levantamento · O eletricista deve identificar a alimentação, confirmar se a caixa serve de passagem a outro ponto ativo e verificar o isolamento em obra. Os pontos com tampa cega permanecem acessíveis.', 94, h=2.2, lh=4)
    wrap(s, X, Y + 7, 'EB-03 segue em conferência. Avaliar tampa cega apenas se a vistoria encontrar uma caixa física distinta da PE-05.', 94, h=2.2, lh=4)
    SHEETS.append(s)


def lighting_rows(C):
    grupos = set(LIG) | {'EX01'}
    return [(i, g) for i, g in enumerate(C['seg'], 1)
            if g['grupo'].removesuffix(' paralelo') in grupos]


def sheet12():
    s = Sheet('ELI-12', 'Metragem de fios — do comando à iluminação', escala='—',
              sub='Estimativa de orçamento para 1,5 mm². IDs de trecho correspondem às ELI-09 e ELI-10.')
    X = 15
    tr = lighting_rows(CAB())
    luz = [(i, g) for i, g in tr if g['grupo'] != 'EX01']
    retornos = sum(g['L'] / 1000 + 2 * CB.SOBRA for _, g in luz if 'R' in g['cond'])
    s.ptext(X, 19, '%s m de fio da iluminação · %s m de retornos até as luminárias' %
            (num(sum(g['cabo'] for _, g in luz)), num(retornos)), h=3.4, bold=True)
    s.ptext(X, 26, '%s m de eletroduto estimado para os trechos da iluminação, incluindo as ligações entre comandos paralelos.' %
            num(sum(g['L'] for _, g in luz) / 1000), h=2.25)
    tr.sort(key=lambda a: (a[1]['circ'], a[1]['grupo'], a[0]))
    rows = [(i, g['grupo'], g['de'], g['para'], num(g['L'] / 1000), ' '.join(g['cond']), num(g['cabo']))
            for i, g in tr]
    cols = [('Nº', 9), ('GRUPO', 31), ('DE', 25), ('PARA', 25), ('DUTO m', 20), ('FIOS', 35), ('FIO m', 23)]
    n = (len(rows) + 1) // 2
    Y = max(table(s, X, 34, cols, rows[:n], h=1.95, lh=3.7), table(s, 215, 34, cols, rows[n:], h=1.95, lh=3.7))
    by_group = []
    for name in sorted(LIG):
        g_rows = [g for _, g in luz if g['grupo'].removesuffix(' paralelo') == name]
        by_group.append((name, QC[name], ' / '.join(LIG[name]), num(sum(g['L'] / 1000 for g in g_rows)),
                         num(sum(g['cabo'] for g in g_rows))))
    Y += 8
    s.ptext(X, Y, 'SUBTOTAIS POR GRUPO DE ILUMINAÇÃO', h=2.6, bold=True)
    table(s, X, Y + 5, [('GRUPO', 18), ('QD', 13), ('COMANDO', 48), ('DUTO m', 22), ('FIO m', 22)],
          by_group, h=1.95, lh=3.4)
    notes = [
        'Fio total é a soma dos comprimentos de cada condutor, com 0,30 m de sobra por ponta. O eletroduto inclui 10% de margem de rota.',
        'R retorno · N neutro · PE proteção · T viajante · RP comum comutado. Validar a ligação dos paralelos e do dimmer escolhido.',
        'EX01 aparece na tabela por compartilhar a caixa S-B. Seu trecho e a alimentação QD → caixas ficam fora dos totais de iluminação.',
        'B2 vai até a interface do espelho. As fitas são 2 × 1,60 m; medir os cabos 12 V após confirmação do local da fonte.',
        'As sete pontes entre Boxit são medidas à parte dos trechos prediais: %s m por ponte e %s m de fio com sobras.' %
        (num(BOXIT_PASSO / 1000), num(sum(g['fio_m'] for g in CAB()['pontes_boxit']))),
        'Confirmar em obra os caminhos e os segmentos que usarão caixas e dutos existentes antes do fechamento do quantitativo.'
    ]
    for note in notes:
        Y = wrap(s, 160, Y + 4, note, 114, h=2.03, lh=3.3)
    tv = [g for _, g in luz if g['grupo'] == 'T1D']
    alt = CAB()['alternativo_tv']
    Y = 176
    s.ptext(X, Y, 'T1D · ALIMENTAÇÃO DA SALA DE TV', h=2.4, bold=True)
    table(s, X, Y + 5, [('CENÁRIO', 33), ('ROTA', 111), ('DUTO m', 19), ('FIO m', 19)],
          [('EB-08 · base', 'S-H1 → EB-08 → ramais P-T1 + P-T2', num(sum(g['L'] for g in tv) / 1000), num(sum(g['cabo'] for g in tv))),
           ('PN-T · alternativa', 'S-H1 → PN-T → P-T1 → P-T2', num(sum(g['L'] for g in alt) / 1000), num(sum(g['cabo'] for g in alt)))],
          h=1.95, lh=3.6)
    SHEETS.append(s)


def sheet13():
    s = Sheet('ELI-13', 'Persianas — botoeiras, motores e cabeamento',
              'Comandos de parede sobe/desce. SP-12 reúne dois comandos independentes para J01 e J02.')
    s.legend = False
    arch(s, show_bt=False)
    rows = []
    trechos = {g['para']: g for g in CAB()['seg'] if g['grupo'].startswith('motor ')}
    for i in range(1, 7):
        p = PT['MP%02d' % i]
        q = PT[p['cmd']]
        g = trechos.get(p['id'])
        rota = g['rota'] if g else CB.trecho(CB._pt(q), CB._pt(p))[1]
        col = '#19724e' if g else '#7a4fc2'
        s.poly(rota, st=col, w=0.46, dash='1.0,0.7', close=False)
        sym(s, p, color=col)
        sym(s, q, color=col)
        rows.append(('J%02d' % i, q['id'], hfmt(q['h']), p['id'], hfmt(p['h']), p['circ'],
                     num(g['L'] / 1000) if g else '—', num(g['cabo']) if g else '—',
                     'Prevista' if g else 'Opcional'))
    X = 200
    cols = [('JANELA', 18), ('BOTÃO', 16), ('h', 12), ('MOTOR', 18), ('h', 12), ('QD', 14),
            ('DUTO m', 20), ('FIO m', 20), ('STATUS', 24)]
    Y = table(s, X, 18, cols, rows, h=2.1, lh=5) + 8
    for note in [
        'J01–J05 · %s m de eletroduto e %s m de fio entre botoeiras e motores.' %
        (num(sum(g['L'] / 1000 for g in trechos.values())), num(sum(g['cabo'] for g in trechos.values()))),
        'Os trechos contabilizados usam quatro condutores de 1,5 mm² no estudo (sobe, desce, neutro e proteção). Alimentação das botoeiras no quadro geral ELI-09 / ELI-10.',
        'J06 · SP-6 e MP06 são previsão opcional do Quarto 2. As quantidades excluem esse conjunto.',
        'Confirmar posição, tensão e esquema de ligação dos motores com o fornecedor antes da execução.'
    ]:
        Y = wrap(s, X, Y, note, 100, h=2.2, lh=4.0) + 5
    SHEETS.append(s)


# ================================================================== DXF (R12, mm reais)
def dxf_master(path):
    L = []
    layers = {}
    def lay(n, c): layers[n] = c
    def ent(*pairs):
        for c, v in pairs: L.append('%d\n%s' % (c, v))
    def line(a, b, ly):
        ent((0, 'LINE'), (8, ly), (10, '%.1f' % a[0]), (20, '%.1f' % a[1]), (30, '0'), (11, '%.1f' % b[0]), (21, '%.1f' % b[1]), (31, '0'))
    def pl(pts, ly, close=True):
        for i in range(len(pts) - (0 if close else 1)):
            line(pts[i], pts[(i + 1) % len(pts)], ly)
    def circle(c, r, ly): ent((0, 'CIRCLE'), (8, ly), (10, '%.1f' % c[0]), (20, '%.1f' % c[1]), (30, '0'), (40, '%.1f' % r))
    def text(p, t, h, ly, rot=0):
        ent((0, 'TEXT'), (8, ly), (10, '%.1f' % p[0]), (20, '%.1f' % p[1]), (30, '0'), (40, '%.1f' % h), (1, t), (50, '%.1f' % rot))
    ST = {'MANTER': 3, 'REAPROVEITAR': 5, 'DESATIVAR': 8, 'ANULADO': 1, 'CONFERIR': 30, 'NOVO': 6, 'OPCIONAL': 200}
    for n, c in [('A-PAREDE', 8), ('A-ESQ', 8), ('A-ESCADA', 9), ('A-CLARAB', 4), ('A-MOV', 9), ('A-PORTA', 9),
                 ('ELI-LUZ', 2), ('ELI-CMD', 7), ('ELI-TOM', 3), ('ELI-TUE', 30), ('ELI-REDE', 6), ('ELI-MOT', 94),
                 ('ELI-QD', 7), ('ELI-TXT', 7), ('ELI-LIG', 2), ('ELI-AC', 5), ('ELI-AC-ROTA', 5), ('ELI-AC-DRENO', 4),
                 ('ELI-FORRO', 4), ('IL-LUM', 40), ('ELI-NOTA', 7)]:
        lay(n, c)
    for k, c in ST.items(): lay('ELI-ST-' + k, c)
    for w in WALLS: pl(w, 'A-PAREDE')
    for w in WINS: pl(w, 'A-ESQ')
    for p in STAIR: pl(p, 'A-ESCADA', close=len(p) > 3)
    for p in CLARAB: pl(p, 'A-CLARAB')
    for (x0, x1, y0, y1, lab, st) in FURN: pl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'A-MOV')
    pl([(TORRE[0], TORRE[2]), (TORRE[1], TORRE[2]), (TORRE[1], TORRE[3]), (TORRE[0], TORRE[3])], 'A-MOV')
    circle((MESA[0], MESA[1]), MESA[2], 'A-MOV')
    for e in DOORS:
        if e['type'] == 'ARC':
            ent((0, 'ARC'), (8, 'A-PORTA'), (10, '%.1f' % e['c'][0]), (20, '%.1f' % e['c'][1]), (30, '0'), (40, '%.1f' % e['r']), (50, '%.1f' % e['a'][0]), (51, '%.1f' % e['a'][1]))
        else: pl(e['p'], 'A-PORTA')
    catly = {'LUZ': 'ELI-LUZ', 'CMD': 'ELI-CMD', 'TOM': 'ELI-TOM', 'TUE': 'ELI-TUE', 'REDE': 'ELI-REDE', 'MOT': 'ELI-MOT', 'QD': 'ELI-QD'}
    for p in D.PONTOS:
        ly = catly[p['cat']]
        circle((p['x'], p['y']), 60, ly)
        circle((p['x'], p['y']), 95, 'ELI-ST-' + p['status'])
        text((p['x'] + 110, p['y'] + 20), '%s %s' % (p['id'], hfmt(p['h'])), 45, 'ELI-TXT')
        text((p['x'] + 110, p['y'] - 45), '%s %s %s' % (p['status'], p['circ'], p['cmd']), 30, 'ELI-TXT')
    for pid, _, c, x, y, _ in BOXIT:
        for xx in (x, x + BOXIT_PASSO):
            dx, dy = BOXIT_MEIA_LARGURA, BOXIT_MEIA_PROF
            pl([(xx-dx, y-dy), (xx+dx, y-dy), (xx+dx, y+dy), (xx-dx, y+dy)], 'IL-LUM')
        text((x, y + 140), pid + ' ' + c, 40, 'IL-LUM')
    for sid, c, x, y in SPOTS:
        circle((x, y), 45, 'IL-LUM'); text((x + 60, y + 60), sid + ' ' + c, 30, 'IL-LUM')
    circle((ZET['x'], ZET['y']), ZET['diam'] / 2, 'IL-LUM')
    for fid, c, x0, y0, x1, y1 in FITAS: line((x0, y0), (x1, y1), 'IL-LUM')
    for c, cmds in LIG.items():
        for cm in cmds:
            q = PT[cm]
            fx = [(x, y) for (sid, cc, x, y) in SPOTS if cc == c] + [(x, y) for _, _, cc, x, y, _ in BOXIT if cc == c]
            if c == 'L2D': fx = [(ZET['x'], ZET['y'])]
            if c == 'B2': fx = [(f[2], f[3]) for f in FITAS if f[1] == c]
            b = min(fx, key=lambda f: (f[0] - q['x']) ** 2 + (f[1] - q['y']) ** 2)
            line(b, (q['x'], q['y']), 'ELI-LIG')
    for a in D.AC:
        x0, x1, y0, y1 = a['box']; pl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'ELI-AC')
        text((x0, y1 + 80), '%s %s BTU %s' % (a['id'], a['btu'], a['circ']), 60, 'ELI-AC')
        pl(a['rota'], 'ELI-AC-ROTA', close=False)
    pl(D.TRONCO_AC, 'ELI-AC-ROTA', close=False)
    pl(D.DRENO_AC, 'ELI-AC-DRENO', close=False)
    pl(D.DRENO_Q4, 'ELI-AC-DRENO', close=False)
    for i, g in enumerate(CAB()['seg'], 1):
        ly = 'ELI-CABO-' + g['circ']; lay(ly, 1 + (int(g['circ'][1:]) % 6))
        pl(g['rota'], ly, close=False); m = g['rota'][1]; text((m[0] + 30, m[1] + 30), '%d %.1fm' % (i, g['L'] / 1000), 35, ly)
    for nm, x, y in D.DRENOS: circle((x, y), 40, 'ELI-AC-DRENO'); text((x + 60, y), nm, 40, 'ELI-AC-DRENO')
    for name, color in [('ELI-REDE-LAN', 5), ('ELI-REDE-WAN', 8)]:
        lay(name, color)
    for r in CAB()['rede']:
        pl(r['rota'], 'ELI-REDE-LAN', close=False)
        x, y = r['rota'][-1]
        text((x + 70, y - (110 if r['id'] == 'RJ02' else 170)), r['id'], 45, 'ELI-REDE-LAN')
    pl(CAB()['wan']['rota'], 'ELI-REDE-WAN', close=False)
    lay('ELI-DESATIVAR', 1)
    for p in (p for p in D.PONTOS if p['status'] == 'DESATIVAR'):
        line((p['x'] - 70, p['y'] - 70), (p['x'] + 70, p['y'] + 70), 'ELI-DESATIVAR'); line((p['x'] - 70, p['y'] + 70), (p['x'] + 70, p['y'] - 70), 'ELI-DESATIVAR')
    pl([(100, 5065), (220, 5065), (220, 5745), (100, 5745)], 'ELI-DESATIVAR')
    text((1320, 5600), 'BT-3 BT-4 BT-5: DESATIVAR - atras do pacote da porta camarao (Q4-R12) - tampa cega', 45, 'ELI-DESATIVAR')
    pl([(2240, 2284), (3672, 2284), (3672, 4845), (2240, 4845)], 'ELI-FORRO'); text((2300, 4700), 'FORRO BANHO +2330', 50, 'ELI-FORRO')
    pl([(100, 2184), (2140, 2184), (2140, 5065), (100, 5065)], 'ELI-FORRO'); text((150, 4950), 'F1 +2460', 50, 'ELI-FORRO')
    pl([(100, 100), (2140, 100), (2140, 2184), (100, 2184)], 'ELI-FORRO'); text((150, 2050), 'F2 +2320', 50, 'ELI-FORRO')
    text((0, -1100), 'MaxHaus 81 I - MainFloor - ELI-R03 Eletrica integrada - %s - mm, origem COMPAT-PB R00' % DATA, 90, 'ELI-NOTA')
    hdr = ['0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n0\nENDSEC',
           '0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n%d' % len(layers)]
    for n, c in layers.items():
        hdr.append('0\nLAYER\n2\n%s\n70\n0\n62\n%d\n6\nCONTINUOUS' % (n, c))
    hdr.append('0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES')
    body = '\n'.join(hdr + L + ['0\nENDSEC\n0\nEOF']) + '\n'
    # DXF R12 é ASCII: troca acentos por equivalentes simples
    import unicodedata
    body = ''.join(ch if ord(ch) < 128 else (unicodedata.normalize('NFKD', ch).encode('ascii', 'ignore').decode() or '?') for ch in body)
    atomic_write(path, body.encode('ascii'))

def atomic_write(path, data):
    d = os.path.dirname(path); fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    with os.fdopen(fd, 'wb') as f: f.write(data)
    os.replace(tmp, path)

# ================================================================== planilha
def xlsx(path):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Pontos'
    hd = ['ID', 'Categoria', 'Ambiente', 'X mm', 'Y mm', 'h mm', 'Destino', 'Função / uso', 'Circuito', 'Comando', 'Origem', 'Observação']
    ws.append(hd)
    for p in D.PONTOS:
        ws.append([p['id'], p['cat'], D.AMB[p['amb']], p['x'], p['y'], p['h'], p['status'], p['funcao'], p['circ'], p['cmd'], p['origem'], p['obs']])
    for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='EEEEEE')
    for i, w in enumerate([10, 9, 30, 8, 8, 7, 14, 70, 9, 12, 32, 50]): ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        st = row[6].value; row[6].font = Font(bold=True, color=D.STATUS[st]['cor'][1:].upper())
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
    w2 = wb.create_sheet('Circuitos'); w2.append(['Circuito', 'Atende', 'V', 'Disjuntor A', 'Cabo mm²', 'Carga', 'Proteção'])
    for r in D.CIRCUITOS: w2.append(list(r))
    w3 = wb.create_sheet('Comandos'); w3.append(['ID', 'Local', 'Caixa', 'h', 'Módulos'])
    for r in D.COMANDOS: w3.append(list(r))
    w4 = wb.create_sheet('Ar-condicionado'); w4.append(['AC', 'Ambiente', 'BTU', 'Circuito', 'h', 'Posição', 'Dreno'])
    for a in D.AC: w4.append([a['id'], D.AMB[a['amb']], a['btu'], a['circ'], '%s a %s' % (hfmt(a['h'][0]), hfmt(a['h'][1])), a['face'], a['dreno']])
    C = CAB()
    w6 = wb.create_sheet('Cabeamento'); w6.append(['Nº', 'Circuito', 'Grupo', 'De', 'Para', 'Via', 'Eletroduto m', 'Condutores', 'Seção mm²', 'Cabo m'])
    for i, g in enumerate(C['seg'], 1): w6.append([i, g['circ'], g['grupo'], g['de'], g['para'], g['via'], round(g['L'] / 1000, 2), ' '.join(g['cond']), g['secao'], round(g['cabo'], 1)])
    w6.append([]); w6.append(['', 'TOTAL', '', '', '', '', round(C['eletro'], 1), '', '', round(sum(g['cabo'] for g in C['seg']), 1)])
    w7 = wb.create_sheet('Cabos (compra)'); w7.append(['Seção', 'Cor / uso', 'Metros', 'Rolos 100 m (+10 %)'])
    for (sec, cor), m in sorted(C['cabos'].items()): w7.append(['%.1f mm²' % sec, cor, round(m, 1), math.ceil(m * 1.1 / 100)])
    w7.append(['PP 4×1,5', 'interligação AC', round(C['pp_total'], 1), '']); w7.append(['Cat6', 'rede', round(C['rede_total'], 1), math.ceil(C['rede_total'] * 1.1 / 305)])
    w7.append(['1,5 mm²', 'Pontes Boxit · R/N/PE · à parte', round(sum(g['fio_m'] for g in C['pontes_boxit']), 2), ''])
    w7.append([]); w7.append(['Eletroduto', 'quantidade · seção a validar', round(C['eletro'], 1), ''])
    w8 = wb.create_sheet('Fios da iluminação', 1)
    w8.append(['Trecho', 'Circuito', 'Grupo', 'De', 'Para', 'Duto m', 'Condutores', 'Fio m'])
    for i, g in lighting_rows(C):
        w8.append([i, g['circ'], g['grupo'], g['de'], g['para'], g['L'] / 1000, ' '.join(g['cond']), g['cabo']])
        for col in ('F', 'H'):
            w8[col + str(w8.max_row)].number_format = '0.00'
    last = w8.max_row
    w8.append(['Total luz', '', '', '', '', '=SUMIF(C2:C%d,"<>EX01",F2:F%d)' % (last, last), '',
               '=SUMIF(C2:C%d,"<>EX01",H2:H%d)' % (last, last)])
    for col in ('F', 'H'):
        w8[col + str(w8.max_row)].number_format = '0.00'
    w8.auto_filter.ref = 'A1:H%d' % last
    w10 = wb.create_sheet('Locação IL-R07', 2)
    w10.append(['Par', 'Grupo', 'Ponto de alimentação', 'X A mm', 'X B mm', 'Y mm', 'Corpos', 'GU10', 'Ponte m', 'Fios ponte m'])
    for (pid, feed, c, x, y, _), bridge in zip(BOXIT, C['pontes_boxit']):
        w10.append([pid, c, feed, x, x + BOXIT_PASSO, y, 2, 4, bridge['rota_m'], bridge['fio_m']])
    w10.append(['TOTAL BOXIT', '', '', '', '', '', '=SUM(G2:G8)', '=SUM(H2:H8)', '=SUM(I2:I8)', '=SUM(J2:J8)'])
    w10.append([])
    w10.append(['Outros pontos', 'Grupo', 'Situação', 'Qtd.'])
    for row in [('Quarto 2', 'K1D', 'Existentes · não comprar', 6), ('MaxQuintal', 'K2D', 'Existentes · não comprar', 4),
                ('Banheiro', 'B1', 'Existentes · não comprar', 4), ('Arandelas', 'Q3', 'PE-08 / PE-09', 2),
                ('Pendente', 'L2D', 'E27 comum', 1), ('Fitas do espelho', 'B2', '2 × 1,60 m · 12 V', 2)]:
        w10.append(row)
    w10.append([])
    w10.append(['Alternativa PN-T', 'De', 'Para', 'Duto m', 'Fio m'])
    first = w10.max_row + 1
    for g in C['alternativo_tv']:
        w10.append(['T1D', g['de'], g['para'], g['L'] / 1000, g['cabo']])
    last = w10.max_row
    w10.append(['Total PN-T', '', '', '=SUM(D%d:D%d)' % (first, last), '=SUM(E%d:E%d)' % (first, last)])
    for row in w10.iter_rows(min_row=first, max_row=last+1, min_col=4, max_col=5):
        for cell in row:
            cell.number_format = '0.00'
    for i, width in enumerate((21, 14, 33, 13, 13, 12, 12, 12, 13, 15), 1):
        w10.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
    w9 = wb.create_sheet('Rede', 3)
    w9.append(['Enlace', 'Origem', 'Destino', 'Via estimada', 'Rota m', 'Cabo m'])
    for r in [*C['rede'], C['wan']]:
        w9.append([r['id'], r['de'], r['para'], r['via'], r['L'] / 1000, r['cabo']])
    w9.append(['Total LAN', '', '', '', '', '=SUM(F2:F5)'])
    w9.append(['WAN', 'Meio de entrada a confirmar com a operadora'])
    for row in w9.iter_rows(min_row=2, max_row=7, min_col=5, max_col=6):
        for cell in row:
            cell.number_format = '0.00'
    for w in (w6, w7, w8, w9, w10):
        for c in w[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill('solid', fgColor='EEEEEE')
        w.freeze_panes = 'A2'
    for i, width in enumerate((12, 13, 27, 17, 17, 13, 20, 13), 1):
        w8.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
    for i, width in enumerate((16, 20, 20, 20, 13, 13), 1):
        w9.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
    w5 = wb.create_sheet('Pendências'); w5.append(['Tema', 'O que falta'])
    for r in D.PENDENCIAS: w5.append(list(r))
    for w in (w2, w3, w4, w5):
        for c in w[1]: c.font = Font(bold=True)
        for col in 'ABCDEFG': w.column_dimensions[col].width = 18
        w.column_dimensions['B'].width = 60
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix='.xlsx'); os.close(fd)
    wb.save(tmp); openpyxl.load_workbook(tmp); os.replace(tmp, path)

# ================================================================== execução
def main():
    for f in (sheet00, sheet01, sheet02, sheet03, sheet04, sheet05, sheet06, sheet07, sheet08, sheet09, sheet10, sheet11, sheet12, sheet13): f()
    pdir = os.path.join(OUT, 'pranchas'); os.makedirs(pdir, exist_ok=True)
    svgs = []
    for s in SHEETS:
        p = os.path.join(pdir, s.code + '.svg'); atomic_write(p, s.svg().encode('utf-8')); svgs.append((s, p))
    import fitz
    doc = fitz.open()
    for s, p in svgs:
        src = fitz.open(p); pdfb = src.convert_to_pdf(); doc.insert_pdf(fitz.open('pdf', pdfb))
    pdfp = os.path.join(OUT, 'MaxHaus81_ELI-R03_Eletrica_Integrada_A3_MAXCASA.pdf')
    fd, tmp = tempfile.mkstemp(dir=OUT, suffix='.pdf'); os.close(fd); doc.save(tmp); doc.close()
    chk = fitz.open(tmp); n = chk.page_count; chk.close(); assert n == len(SHEETS); os.replace(tmp, pdfp)
    prev = os.path.join(HERE, 'preview'); os.makedirs(prev, exist_ok=True)
    d = fitz.open(pdfp)
    for i, pg in enumerate(d):
        pg.get_pixmap(dpi=110).save(os.path.join(prev, '%s.png' % SHEETS[i].code))
    dxf_master(os.path.join(OUT, 'MaxHaus81_ELI-R03_Eletrica_Integrada.dxf'))
    chk = dxfmini.load(os.path.join(OUT, 'MaxHaus81_ELI-R03_Eletrica_Integrada.dxf'))
    xlsx(os.path.join(OUT, 'MaxHaus81_ELI-R03_Lista_de_Pontos.xlsx'))
    html(os.path.join(OUT, 'Abrir_ELI-R03_MAXCASA.html'), svgs)
    dxfp = os.path.join(OUT, 'MaxHaus81_ELI-R03_Eletrica_Integrada.dxf'); dwgp = dxfp[:-4] + '.dwg'
    import subprocess
    r = subprocess.run(['/opt/homebrew/bin/cadcraft-cli', 'convert', dxfp, dwgp + '.tmp.dwg'], capture_output=True, text=True)
    if r.returncode == 0 and os.path.getsize(dwgp + '.tmp.dwg') > 1000: os.replace(dwgp + '.tmp.dwg', dwgp)
    else: print('DWG não gerado:', r.stderr[-400:])
    cnt = {}
    for p in D.PONTOS: cnt[p['status']] = cnt.get(p['status'], 0) + 1
    res = dict(rev=REV, data=DATA, pranchas=[s.code for s in SHEETS], pontos=len(D.PONTOS), por_destino=cnt,
               dxf_entidades=len(chk), circuitos=len(D.CIRCUITOS), comandos=len(D.COMANDOS),
               fontes={'COMPAT': hashlib.sha256(open(COMPAT, 'rb').read()).hexdigest()[:16],
                       'il_r07_design': hashlib.sha256(open(os.path.join(HERE, 'il_r07_design.py'), 'rb').read()).hexdigest()[:16]})
    atomic_write(os.path.join(HERE, 'validacao.json'), json.dumps(res, ensure_ascii=False, indent=1).encode('utf-8'))
    print(json.dumps(res, ensure_ascii=False))

def html(path, svgs):
    nav = ''.join('<a href="#%s">%s</a>' % (s.code, s.code) for s, p in svgs)
    body = ''.join('<section id="%s"><h2>%s · %s</h2>%s</section>' % (s.code, s.code, esc(s.title), open(p, encoding='utf-8').read()) for s, p in svgs)
    rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="st" style="color:%s">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        esc(p['id']), p['cat'], esc(D.AMB[p['amb']]), hfmt(p['h']), D.STATUS[p['status']]['cor'], p['status'], esc(p['funcao']), p['circ'], esc(p['cmd'])) for p in D.PONTOS)
    doc = '''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>MaxHaus 81 · ELI-R03 Elétrica integrada</title>
<style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;margin:0;background:#f3f1ec;color:#111}
header{position:sticky;top:0;background:#111;color:#fff;padding:10px 18px;z-index:2}header b{margin-right:16px}
header a{color:#ffd27a;margin-right:12px;text-decoration:none;font-size:14px}section{margin:18px auto;max-width:1500px;background:#fff;padding:10px;box-shadow:0 1px 4px #0002}
section h2{font-size:15px;margin:4px 6px 8px}section svg{width:100%%;height:auto}table{border-collapse:collapse;font-size:12px;width:100%%}
td,th{border-bottom:1px solid #ddd;padding:3px 6px;text-align:left}.st{font-weight:bold}input{padding:6px;width:300px;margin:6px}
@media print{header{display:none}section{page-break-after:always;box-shadow:none;margin:0;padding:0}}</style></head><body>
<header><b>MaxHaus 81 · ELI-R03 · Elétrica integrada · %s</b>%s<a href="#lista">Lista de pontos</a></header>%s
<section id="lista"><h2>Lista de pontos (%d)</h2><input id="f" placeholder="filtrar (ID, ambiente, destino, circuito)" oninput="flt()">
<table id="t"><tr><th>ID</th><th>Cat.</th><th>Ambiente</th><th>h</th><th>Destino</th><th>Função</th><th>Circ.</th><th>Comando</th></tr>%s</table></section>
<script>function flt(){var q=document.getElementById('f').value.toLowerCase();document.querySelectorAll('#t tr').forEach(function(r,i){if(i)r.style.display=r.innerText.toLowerCase().indexOf(q)>=0?'':'none'})}</script>
</body></html>''' % (DATA, nav, body, len(D.PONTOS), rows)
    atomic_write(path, doc.encode('utf-8'))

if __name__ == '__main__':
    main()
