# -*- coding: utf-8 -*-
"""Desenho IL-R07: planta de teto/feixes + elevações + cortes → DXF R12 (CADCraft) e SVG (HTML).
Uso: /usr/bin/python3 draw.py <pasta_saida>"""
import sys, os, math, json
from design import *

P = []   # primitivas: (tipo, camada, dados)
LAYERS = {}
def lay(n, c, lt='CONTINUOUS'): LAYERS[n] = (c, lt)

lay('A-PAREDE', 7); lay('A-ESQUADRIA', 4); lay('A-MOB', 8, 'DASHED'); lay('A-HIPOTESE', 9, 'DASHED')
lay('A-CLARAB', 2); lay('A-ESCADA', 8); lay('A-FORRO-COZ', 30, 'DASHED'); lay('A-TXT', 7)
lay('IL-BASE', 3); lay('A-CORTE', 7); lay('A-FORRO', 30, 'DASHED'); lay('IL-EXIST', 1); lay('IL-ALIM', 8, 'DASHED'); lay('IL-TXT', 7); lay('IL-NOTA', 7); lay('IL-FOLHA', 7)
for k, c in CIRC.items():
    lay('IL-%s' % k, c['cor']); lay('IL-%s-FEIXE' % k, c['cor'])

def line(a, b, l): P.append(('L', l, (a, b)))
def pl(pts, l, closed=False, w=0): P.append(('P', l, (list(pts), closed, w)))
def rect(x0, y0, x1, y1, l, w=0): pl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], l, True, w)
def circ(c, r, l): P.append(('C', l, (c, r)))
def txt(at, s, h, l='IL-TXT', j='L', rot=0): P.append(('T', l, (at, s, h, j, rot)))

def hull(pts):
    pts = sorted(set((round(p[0], 1), round(p[1], 1)) for p in pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

RES = build()
SPOT = {r['id']: r for r in RES}

# ================================================================ PLANTA
def planta():
    for b in BOX:
        x0, x1, y0, y1, z0, z1, n, c = b
        if c == 'W' and z1 >= LAJE: rect(x0, y0, x1, y1, 'A-PAREDE', 0)
        elif 'HIPÓTESE' in n: rect(x0, y0, x1, y1, 'A-HIPOTESE')
        else: rect(x0, y0, x1, y1, 'A-MOB')
    txt((2780, 400), 'mesa office (hipótese)', 60, 'A-TXT')
    txt((2300, 5350), 'buffet Tauari (hipótese)', 60, 'A-TXT')
    # janelas
    for n, x0, x1, y0, y1 in [('J01', 7749, 7849, 7930, 9030), ('J02', 7749, 7849, 5556, 7456), ('J03', 7749, 7849, 3525, 4525),
                              ('J04', 7749, 7849, 981, 2181), ('J05', 2365, 3565, 0, 100), ('J06', 117, 2117, 0, 100)]:
        rect(x0, y0, x1, y1, 'A-ESQUADRIA'); txt((x0 + 140 if x0 > 7000 else x0, y0 - 170 if y0 == 0 else (y0 + y1) / 2), n, 80, 'A-TXT')
    # claraboia
    x0, x1, y0, y1 = CLARABOIA; rect(x0, y0, x1, y1, 'A-CLARAB'); rect(*[CLARABOIA_EXT[i] for i in (0, 2, 1, 3)], 'A-CLARAB')
    for d in range(int(x0 - y1) + 300, int(x1 - y0), 300):     # diagonais x - y = d recortadas
        ya, yb = max(y0, x0 - d), min(y1, x1 - d)
        if yb > ya: line((ya + d, ya), (yb + d, yb), 'A-CLARAB')
    txt((6131, 6350), 'CLARABOIA · NÃO FURÁVEL', 90, 'A-TXT', 'MC'); txt((6131, 6180), 'fundo de vidro da piscina 1,92 × 3,00', 65, 'A-TXT', 'MC')
    # escada
    ex0, ex1, ey0, ey1 = ESCADA; rect(ex0, ey0, ex1, ey1, 'A-ESCADA')
    for i in range(1, 11): x = ex1 - i * (ex1 - ex0) / 11; line((x, ey0), (x, ey1), 'A-ESCADA')
    txt((3170, 7060), 'ESCADA · sobe de leste para oeste', 70, 'A-TXT', 'MC')
    # R07 · forros (Quarto 2: Kitchen E04 rev.4; banheiro: planta base +2,33)
    for x0, x1, y0, y1, zf, nome in FORRO_Q2:
        rect(x0, y0, x1, y1, 'A-FORRO'); txt((x0 + 60, y0 + 60), nome, 50, 'A-TXT')
    rect(2240, 2284, 3672, 4845, 'A-FORRO'); txt((3100, 2340), 'forro +2,33 (base)', 50, 'A-TXT')
    line((100, 5110), (2140, 5110), 'A-ESQUADRIA'); txt((150, 5180), 'porta de correr serralheria + vidro (hall)', 50, 'A-TXT')
    txt((1120, 3500), 'QUARTO 2', 100, 'A-TXT', 'MC'); txt((1120, 3330), 'antiga cozinha · escritório', 55, 'A-TXT', 'MC')
    txt((1120, 700), 'MAXQUINTAL · sofá-cama', 70, 'A-TXT', 'MC')
    txt((3200, 3330), 'BANHEIRO', 80, 'A-TXT', 'MC')
    # pontos da planta base
    for eid, x, y, d in BASE_EB:
        circ((x, y), 80, 'IL-BASE'); line((x - 115, y), (x + 115, y), 'IL-BASE'); line((x, y - 115), (x, y + 115), 'IL-BASE')
        txt((x + 100, y + 95), eid, 50, 'IL-BASE')
    # alimentação Quarto 2 e banheiro a partir dos EB (eletroduto no forro)
    for eid, sids in [('EB-02', ['K1a', 'K1b', 'K2a', 'K2b', 'K3a', 'K3b']), ('EB-01', ['K4a', 'K4b', 'K5a', 'K5b'])]:
        e = next(b for b in BASE_EB if b[0] == eid)
        ys = sorted(SPOT[i]['src'][1] for i in sids)
        pl([(e[1], e[2]), (1120, e[2])], 'IL-ALIM'); pl([(1120, ys[0]), (1120, ys[-1])], 'IL-ALIM')
        for y in sorted(set(ys)): pl([(Q2_W, y), (Q2_E, y)], 'IL-ALIM')
    e = next(b for b in BASE_EB if b[0] == 'EB-04'); pl([(e[1], e[2]), (2956, 2744)], 'IL-ALIM'); pl([(e[1], e[2]), (2800, 3650), (2800, 4400)], 'IL-ALIM'); pl([(e[1], e[2]), (3350, 4025)], 'IL-ALIM')
    # embutidos quadrados (Quarto 2) e redondos (banheiro)
    for r in RES:
        if r['circ'] in ('K1D', 'K2D'):
            sx, sy, _ = r['src']; rect(sx - 45, sy - 45, sx + 45, sy + 45, 'IL-%s' % r['circ'])
    # fitas do espelho
    for fid, cc, a, b, pos in FITAS:
        off = 40 if '1,34' in pos else 0
        pl([(a[0] + 30 + off, a[1]), (b[0] + 30 + off, b[1])], 'IL-%s' % cc, False, 25)
    txt((2300, 3260), 'F1/F2 · fitas LED 2700K', 45, 'IL-B2')
    for s, at in [('SALA DE ESTAR / JANTAR', (6120, 9150)), ('HALL', (2200, 6400)), ('SALA DE TV', (4300, 4300)), ('QUARTO / OFFICE', (3900, 1800))]:
        txt(at, s, 120, 'A-TXT', 'MC')
    # pontos existentes
    for pid_, x, y, d, f in EXIST:
        rect(x - 70, y - 70, x + 70, y + 70, 'IL-EXIST'); line((x - 70, y - 70), (x + 70, y + 70), 'IL-EXIST')
        if not any(pp[1] == pid_ for pp in PLAFONS): txt((x + 95, y + 85), pid_, 55, 'IL-EXIST')
    # trilhos + alimentação
    for tid, cc, a, b, pecas, alim in TRILHOS:
        L = 'IL-%s' % cc
        pl([a, b], L, False, 34)
        pl(alim, 'IL-ALIM')
        circ(alim[-1], 30, 'IL-ALIM')
        txt((a[0], a[1] + 120), '%s · %s · circ. %s' % (tid, pecas, cc), 70, L)
    # feixes
    for r in RES:
        L = 'IL-%s' % r['circ']; LF = L + '-FEIXE'
        sx, sy, sz = r['src']
        h = hull([(p[0], p[1]) for p in r['rays']])
        if len(h) >= 3: pl(h, LF, True)
        cx, cy, cz = r['center']
        line((sx, sy), (cx, cy), LF)
        if sz < 2000 or not any(abs(pp[3][0] - sx) < 90 and abs(pp[3][1] - sy) < 5 for pp in PLAFONS):
            circ((sx, sy), 55, L); circ((sx, sy), 20, L)
            txt((sx + 40, sy - 150), r['id'], 60, L)
    # plafons Boxit duplos
    for pid_, pt, cc, (x, y), tipo in PLAFONS:
        L = 'IL-%s' % cc
        rect(x - 125, y - 50, x - 25, y + 50, L, 0); rect(x + 25, y - 50, x + 125, y + 50, L, 0)
        circ((x - 75, y), 30, L); circ((x + 75, y), 30, L); line((x - 25, y), (x + 25, y), 'IL-ALIM')
        ids = '/'.join(r['id'] for r in RES if abs(r['src'][0] - x) < 90 and abs(r['src'][1] - y) < 5)
        txt((x - 90, y + 90), '%s (%s)' % (pid_, ids), 60, L)
    # pontos novos + eletroduto curto
    for nid, x, y, d, rota, obs in NOVOS:
        pl([(x - 80, y), (x, y + 80), (x + 80, y), (x, y - 80)], 'IL-ALIM', True)
        pl(rota, 'IL-ALIM')
        txt((x + 110, y - 190), nid, 55, 'IL-ALIM')
    # Zettelz sobre a mesa
    z = ZETTELZ; L = 'IL-%s' % z['circ']
    circ((z['x'], z['y']), z['diam'] / 2, L); circ((z['x'], z['y']), 60, L)
    for k in range(8):
        a = math.radians(22.5 + 45 * k); line((z['x'] + 120 * math.cos(a), z['y'] + 120 * math.sin(a)), (z['x'] + 380 * math.cos(a), z['y'] + 380 * math.sin(a)), L)
    pl([(6110, 8434), (z['x'], z['y'])], 'IL-ALIM')
    txt((z['x'] - 380, z['y'] - 520), 'Z1 · Zettelz Ø80 sobre a mesa · base +1,65', 60, L)
    txt((z['x'] - 380, z['y'] - 610), 'gancho na laje ao norte da moldura; caixa em PE-02', 50, L)
    txt((800, 6200), 'hall: P-H1 (buffet + entrada)', 55, 'IL-NOTA')
    txt((200, 9000), 'IL-R07 · PLANTA BASE', 110, 'IL-NOTA'); txt((200, 8820), 'IL-R06 + Quarto 2 (2 linhas, 10 embutidos) + banheiro (4 spots 4000K + fitas 2700K)', 60, 'IL-NOTA'); txt((200, 8660), 'base: COMPAT-PB R00 · Kitchen Estudo 04 rev.4', 60, 'IL-NOTA')

# ================================================================ ELEVAÇÕES / CORTES
def vista(ox, oy, titulo, u_of, plano, sel, faixa, ids, u_range):
    """u_of(x,y) → u horizontal na vista; plano: ('y',valor) ou ('x',valor); sel: função(box)→bool."""
    u0, u1 = u_range
    rect(ox + 0, oy, ox + (u1 - u0), oy + LAJE, 'A-CORTE')
    line((ox - 200, oy), (ox + (u1 - u0) + 200, oy), 'A-CORTE')
    txt((ox, oy + LAJE + 200), titulo, 80, 'IL-FOLHA')
    def U(x, y): return ox + (u_of(x, y) - u0)
    for b in BOX:
        if not sel(b): continue
        x0, x1, y0, y1, z0, z1, n, c = b
        us = [U(x0, y0), U(x1, y1), U(x0, y1), U(x1, y0)]
        a, bb = max(min(us), ox), min(max(us), ox + (u1 - u0))
        if bb - a < 5: continue
        fundo = c == 'W' and (bb - a) > 0.6 * (u1 - u0)      # parede ao fundo da vista: só contorno
        rect(a, oy + z0, bb, oy + min(z1, LAJE), 'A-CORTE' if fundo else ('A-PAREDE' if c == 'W' else ('A-HIPOTESE' if 'HIPÓTESE' in n else 'A-MOB')))
    for i, sid in enumerate(ids):
        r = SPOT[sid]; L = 'IL-%s' % r['circ']; LF = L + '-FEIXE'
        sx, sy, sz = r['src']
        pts = [(U(p[0], p[1]), oy + p[2]) for p in r['rays']]
        h = hull(pts)
        if len(h) >= 3: pl(h, LF, True)
        s = (U(sx, sy), oy + sz)
        # silhueta do cone: fonte → pontos extremos do contorno
        ang = sorted(h, key=lambda q: math.atan2(q[1] - s[1], q[0] - s[0]))
        if ang:
            line(s, ang[0], LF); line(s, ang[-1], LF)
        c = r['center']; line(s, (U(c[0], c[1]), oy + c[2]), LF)
        circ(s, 45, L)
        txt((s[0] + 60, s[1] - 120 - 75 * i), '%s · %d lx' % (sid, r['lux']), 55, L)
    return U

def vistas():
    X0 = 9800
    # EV-1 sala de estar, parede norte (olhando norte: u = x)
    U = vista(X0, 9600, 'EV-1 · Estar/jantar · norte + Zettelz · olhando N',
          lambda x, y: x, None, lambda b: b[3] >= 7480 and b[0] >= 4390 and b[2] > 7400 and (b[3] - b[2] < 600 or b[1] - b[0] < 600 or 'mesa' in b[6]),
          None, ['E1a', 'E1b', 'E2a', 'E2b'], (4490, 7749))
    z = ZETTELZ; zc = z['base'] + z['diam'] / 2
    circ((U(z['x'], 0), 9600 + zc), z['diam'] / 2, 'IL-L2D'); line((U(z['x'], 0), 9600 + zc + z['diam'] / 2), (U(z['x'], 0), 9600 + LAJE), 'IL-L2D')
    txt((U(z['x'], 0) - 380, 9600 + z['base'] - 150), 'Z1 · base +1,65 · %d lx na mesa' % zettelz_lux(), 55, 'IL-L2D')
    # SC-1 hall (x 3000, olhando O)
    vista(X0 + 4060, 9600, 'SC-1 · Hall · x 3000 · olhando O',
          lambda x, y: -y, None, lambda b: b[0] <= 3000 <= b[1] and 4900 <= b[3] and b[2] <= 7600,
          None, ['H1a', 'H1b'], (-7580, -4923))
    # EV-2 painel sala TV (olhando sul: u = -x)
    vista(X0, 5600, 'EV-2 · Sala de TV · painel Ipê/Tauari (TV) · olhando S',
          lambda x, y: -x, None, lambda b: b[2] <= 3600 and b[3] >= 3000 and b[2] >= 3030 and b[0] >= 3700,
          None, ['T1a', 'T2a'], (-7749, -3772))
    # SC-2 sala de TV (x 5250, olhando oeste)
    vista(X0 + 4780, 5600, 'SC-2 · Sala de TV · corte x 5250 (painel e sofá) · olhando O',
          lambda x, y: -y, None, lambda b: b[0] <= 5250 <= b[1] and 3000 <= b[3] and b[2] <= 7480 and b[2] >= 3000,
          None, ['T1a', 'T1b'], (-7480, -3160))
    # EV-3 quarto, painel da cabeceira (olhando norte: u = x)
    vista(X0, 1600, 'EV-3 · Quarto · parede da cabeceira (divisória) · olhando N',
          lambda x, y: x, None, lambda b: 2800 <= b[3] <= 3200 and b[0] >= 3700,
          None, ['Q2a', 'Q2b', 'AQ-E', 'AQ-D'], (3772, 7749))
    # SC-3 office (x 3800, olhando oeste)
    vista(X0 + 4780, 1600, 'SC-3 · Quarto · corte x 3800 (office, TV ao fundo) · olhando O',
          lambda x, y: -y, None, lambda b: b[0] <= 3800 <= b[1] and b[3] <= 3200,
          None, ['Q1a', 'Q1b'], (-3160, -100))
    # R07 · SC-4 Quarto 2, corte longitudinal x 1120 olhando O (porta do hall à esquerda, J06 à direita)
    oy = -2600
    U = vista(X0, oy, 'SC-4 · Quarto 2 · corte x 1120 · linha oeste (bancada → MaxQuintal) · olhando O',
          lambda x, y: -y, None, lambda b: b[1] <= 2240 and b[2] < 5100 and b[0] < 1120,
          None, ['K1a', 'K2a', 'K3a', 'K4a', 'K5a'], (-5110, 0))
    for x0, x1, y0, y1, zf, nome in FORRO_Q2:
        line((U(0, y1), oy + zf), (U(0, y0), oy + zf), 'A-FORRO'); txt((U(0, y1) + 60, oy + zf + 30), nome, 45, 'A-TXT')
    # SC-5 Quarto 2, corte transversal y 3747 olhando N
    U = vista(X0 + 5500, oy, 'SC-5 · Quarto 2 · corte y 3747 · bancada | nichos · olhando N',
          lambda x, y: x, None, lambda b: b[2] <= 3747 <= b[3] and b[0] < 2240,
          None, ['K2a', 'K2b'], (0, 2240))
    line((U(100, 0), oy + 2460), (U(2140, 0), oy + 2460), 'A-FORRO')
    # SC-6 banheiro, corte x 2900 olhando O (espelho, fitas, bancada; box à direita)
    U = vista(X0 + 8700, oy, 'SC-6 · Banheiro · corte x 2900 · espelho e fitas · olhando O',
          lambda x, y: -y, None, lambda b: b[0] >= 2240 and b[1] <= 3772 and b[3] > 2284 and b[2] < 4845,
          None, ['B1a', 'B1b', 'B1c'], (-4845, -2284))
    line((U(0, 4845), oy + FORRO_BANHO), (U(0, 2284), oy + FORRO_BANHO), 'A-FORRO'); txt((U(0, 4845) + 60, oy + FORRO_BANHO + 30), 'forro +2,33', 45, 'A-TXT')
    for fid, cc, a, b, pos in FITAS:
        pl([(U(0, a[1]), oy + a[2]), (U(0, b[1]), oy + b[2])], 'IL-%s' % cc, False, 30)
        txt((U(0, b[1]), oy + a[2] + 50), '%s · %s' % (fid, pos), 45, 'IL-%s' % cc)

# ================================================================ LEGENDA / QUADRO
def legenda():
    x, y = 0, -1200
    txt((x, y), 'MAXHAUS 81 · MAIN FLOOR · IL-R07 · PLANTA BASE · LIVING, HALL, QUARTO, QUARTO 2 E BANHEIRO (01/12/2026)', 120, 'IL-FOLHA')
    y -= 230
    for s in ['Planta de teto com feixes (contorno = onde o facho de 36°/24°/40° toca a primeira superfície). Coordenadas C2 em mm.',
              'Base: COMPAT-PB R00 (planta base prevalece) + R100 + Kitchen Estudo 04 rev.4. Pontos PE: fotos 20261130 (±150 mm). Pontos EB: planta base (±10 cm).',
              'Pares Stella Square Out (lâmpada a +2,54) e trilho TR-T (spot a +2,50); GU10 LED 2700K dimerizável (IRC 90 em material/arte). Lux: 500 lm.',
              'Quarto 2: embutido Stella recuado direcionável GU10 2700K. Banheiro: 4 spots 4000K (3 Halo + 1 Tiny IP65 no box) + fitas LED 2700K no espelho. Não executar sem aprovação.']:
        txt((x, y), s, 75, 'IL-NOTA'); y -= 130
    y -= 80
    txt((x, y), 'CIRCUITOS', 100, 'IL-FOLHA'); y -= 150
    for k, c in CIRC.items():
        L = 'IL-%s' % k
        pl([(x, y + 30), (x + 400, y + 30)], L, False, 34)
        n = len([r for r in RES if r['circ'] == k])
        extra = ' · 1 pendente' if k == 'L2D' else ('' if n == 0 else ' · %d luminária(s)' % n)
        txt((x + 500, y), '%s · %s%s%s' % (k, c['nome'], extra, ' · dimerizável' if c['dim'] else ''), 70, L)
        y -= 120
    y -= 60
    rect(x, y - 20, x + 140, y + 120, 'IL-EXIST'); line((x, y - 20), (x + 140, y + 120), 'IL-EXIST')
    txt((x + 220, y), 'PE-xx · ponto de luz existente na laje (foto)', 70, 'IL-EXIST'); y -= 150
    circ((x + 70, y + 50), 70, 'IL-BASE'); txt((x + 220, y), 'EB-xx · ponto de luz da planta base (EL-006 rev.09, ±10 cm)', 70, 'IL-BASE'); y -= 150
    line((x, y + 30), (x + 400, y + 30), 'IL-ALIM'); txt((x + 500, y), 'PN-xx · ponto novo: descida pela divisória drywall ou eletroduto aparente preto curto', 70, 'IL-ALIM')
    y -= 140
    for nid, xx, yy, d, rota, obs in NOVOS:
        txt((x + 500, y), '%s (%d, %d) · %s · %s' % (nid, xx, yy, d, obs), 62, 'IL-ALIM'); y -= 110
    y -= 120
    txt((x, y), 'QUADRO DE LUMINÁRIAS', 100, 'IL-FOLHA'); y -= 150
    for r in RES:
        txt((x, y), '%-5s  %-4s  %2d°  %4d lm  E ~%4d lx  · %s' % (r['id'], r['circ'], r['ang'], r['lm'], r['lux'], r['func']), 62, 'IL-%s' % r['circ'])
        y -= 105
    for fid, cc, a, b, pos in FITAS:
        txt((x, y), '%-5s  %-4s  fita LED 24 V 2700K IRC 90 IP65 · 1,60 m · %s' % (fid, cc, pos), 62, 'IL-%s' % cc); y -= 105
    txt((x, y), 'Z1    L2D  pendente Zettelz Ø80 sobre a mesa · %s · mesa ~%d lx (difuso)' % (ZETTELZ['fonte'], zettelz_lux()), 62, 'IL-L2D')

# ================================================================ DXF R12
def dxf(path):
    o = []
    def g(c, v): o.append('%d\n%s\n' % (c, v))
    g(0, 'SECTION'); g(2, 'HEADER'); g(9, '$ACADVER'); g(1, 'AC1009'); g(9, '$DWGCODEPAGE'); g(3, 'ANSI_1252')
    g(9, '$INSUNITS'); g(70, 4); g(9, '$LTSCALE'); g(40, 20.0); g(0, 'ENDSEC')
    g(0, 'SECTION'); g(2, 'TABLES')
    g(0, 'TABLE'); g(2, 'LTYPE'); g(70, 2)
    g(0, 'LTYPE'); g(2, 'CONTINUOUS'); g(70, 0); g(3, 'Solid line'); g(72, 65); g(73, 0); g(40, 0.0)
    g(0, 'LTYPE'); g(2, 'DASHED'); g(70, 0); g(3, '__ __ __'); g(72, 65); g(73, 2); g(40, 9.525); g(49, 6.35); g(49, -3.175)
    g(0, 'ENDTAB')
    g(0, 'TABLE'); g(2, 'LAYER'); g(70, len(LAYERS) + 1)
    g(0, 'LAYER'); g(2, '0'); g(70, 0); g(62, 7); g(6, 'CONTINUOUS')
    for n, (c, lt) in LAYERS.items():
        g(0, 'LAYER'); g(2, n); g(70, 0); g(62, c); g(6, lt)
    g(0, 'ENDTAB'); g(0, 'ENDSEC')
    g(0, 'SECTION'); g(2, 'ENTITIES')
    J = {'L': (0, 0), 'C': (1, 0), 'R': (2, 0), 'MC': (1, 2), 'ML': (0, 2)}
    for t, l, d in P:
        if t == 'L':
            (a, b) = d; g(0, 'LINE'); g(8, l); g(10, a[0]); g(20, a[1]); g(30, 0); g(11, b[0]); g(21, b[1]); g(31, 0)
        elif t == 'C':
            c, r = d; g(0, 'CIRCLE'); g(8, l); g(10, c[0]); g(20, c[1]); g(30, 0); g(40, r)
        elif t == 'P':
            pts, closed, w = d
            g(0, 'POLYLINE'); g(8, l); g(66, 1); g(10, 0); g(20, 0); g(30, 0); g(70, 1 if closed else 0)
            if w: g(40, w); g(41, w)
            for p in pts:
                g(0, 'VERTEX'); g(8, l); g(10, round(p[0], 2)); g(20, round(p[1], 2)); g(30, 0)
            g(0, 'SEQEND'); g(8, l)
        elif t == 'T':
            at, s, h, j, rot = d
            s = s.replace('≈', '~').replace('≥', '>=').replace('→', '->').replace('Ø', '%%c')
            g(0, 'TEXT'); g(8, l); g(10, at[0]); g(20, at[1]); g(30, 0); g(40, h); g(1, s)
            if rot: g(50, rot)
            hj, vj = J.get(j, (0, 0))
            if hj or vj:
                g(72, hj); g(73, vj); g(11, at[0]); g(21, at[1]); g(31, 0)
    g(0, 'ENDSEC'); g(0, 'EOF')
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='cp1252', errors='replace', newline='\r\n') as f:
        f.write(''.join(o))
    os.replace(tmp, path)

# ================================================================ SVG (HTML)
ACI = {1: '#d23228', 2: '#e6b400', 3: '#28a03c', 4: '#00a0be', 5: '#285ad2', 6: '#c83ca0', 7: '#222', 8: '#8a8a8a', 9: '#b0b0b0', 30: '#e67814',
       40: '#966428', 210: '#963caa', 150: '#1e78c8', 50: '#e1a01e'}
def svg(path, window, scale=0.05, layers_off=()):
    (x0, y0), (x1, y1) = window
    W, H = (x1 - x0) * scale, (y1 - y0) * scale
    def X(x): return round((x - x0) * scale, 2)
    def Y(y): return round((y1 - y) * scale, 2)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" font-family="Helvetica,Arial,sans-serif">' % (W, H),
           '<rect width="100%" height="100%" fill="#fff"/>']
    for t, l, d in P:
        if l in layers_off: continue
        c = ACI.get(LAYERS.get(l, (7,))[0], '#222')
        dash = ' stroke-dasharray="6 4"' if LAYERS.get(l, (7, 'C'))[1] == 'DASHED' else ''
        sw = 1.6 if l == 'A-PAREDE' else 0.8
        if t == 'L':
            a, b = d; out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>' % (X(a[0]), Y(a[1]), X(b[0]), Y(b[1]), c, sw, dash))
        elif t == 'C':
            cc, r = d; out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (X(cc[0]), Y(cc[1]), round(r * scale, 2), c, sw))
        elif t == 'P':
            pts, closed, w = d
            ps = ' '.join('%s,%s' % (X(p[0]), Y(p[1])) for p in pts)
            if l.endswith('-FEIXE') and closed:
                out.append('<polygon points="%s" fill="%s" fill-opacity="0.18" stroke="%s" stroke-width="0.7"/>' % (ps, c, c))
            elif l == 'A-PAREDE' and closed:
                out.append('<polygon points="%s" fill="#3a3a3a" stroke="#222" stroke-width="0.6"/>' % ps)
            else:
                tag = 'polygon' if closed else 'polyline'
                out.append('<%s points="%s" fill="none" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>' % (tag, ps, c, max(sw, w * scale), dash))
        elif t == 'T':
            at, s, h, j, rot = d
            anchor = 'middle' if j in ('MC', 'C') else 'start'
            s = s.replace('&', '&amp;').replace('<', '&lt;')
            out.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
                X(at[0]), Y(at[1]) + (h * scale * 0.35 if j == 'MC' else 0), round(h * scale * 1.15, 2), c, anchor, ' dominant-baseline="auto"', s))
    out.append('</svg>')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))

if __name__ == '__main__':
    out = sys.argv[1]
    planta(); vistas(); legenda()
    dxf(os.path.join(out, '_fontes', 'IL-R07_gerado_R12.dxf'))
    svg(os.path.join(out, '_fontes', 'planta.svg'), ((-300, -400), (8200, 9900)), 0.09, layers_off=('IL-NOTA',))
    svg(os.path.join(out, '_fontes', 'vistas.svg'), ((9500, -3100), (21200, 12700)), 0.07)
    svg(os.path.join(out, '_fontes', 'planta_r07.svg'), ((-300, -200), (4200, 5600)), 0.16, layers_off=('IL-NOTA',))
    json.dump(dict(spots=RES, trilhos=TRILHOS, circ=CIRC, exist=EXIST, base_eb=BASE_EB, fitas=FITAS, zettelz=ZETTELZ, zettelz_lux=zettelz_lux()),
              open(os.path.join(out, '_fontes', 'resultado.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('primitivas', len(P), 'camadas', len(LAYERS))
