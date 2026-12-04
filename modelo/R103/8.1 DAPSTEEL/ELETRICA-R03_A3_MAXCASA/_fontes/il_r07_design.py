# -*- coding: utf-8 -*-
"""IL-R07 · planta base (COMPAT-PB R00) · IL-R06 + Quarto 2 (antiga cozinha + MaxQuintal) + banheiro (01/12/2026).

Sistema de coordenadas: C2 / Caderno Alternativo (mm), origem no canto SW externo,
y para o norte da folha. Conversão para o SKP R100 (m): X = x/1000 - 3.929 ; Y = y/1000 - 4.705.
Geometria de paredes e mobiliário lida do MaxHaus_R100.skp (scan somente leitura em 30/11).
Python 3.9 do sistema, sem pacotes externos.
"""
import math, json

LAJE = 2620
H_SPOT = 2540          # centro óptico da lâmpada no Stella Square Out (cubo 100×100×120 sob a laje, foco recuado)
SKP_DX, SKP_DY = 3.929, 4.705

def to_skp(x, y, z=0.0):
    return (x / 1000 - SKP_DX, y / 1000 - SKP_DY, z / 1000)

# ------------------------------------------------------------------ caixas (x0,x1,y0,y1,z0,z1,nome,classe)
# classe: 'W' parede (bloqueia e recebe luz), 'F' mobiliário, 'G' vidro/TV (bloqueia, marcado como alvo proibido)
BOX = [
    # paredes (R100)
    (4390, 7849, 9332, 9432, 0, LAJE, 'parede norte sala de estar', 'W'),
    (653, 4490, 7480, 7580, 0, LAJE, 'parede norte escada', 'W'),
    (653, 753, 5867, 7580, 0, LAJE, 'parede entrada P01', 'W'),
    (0, 753, 5867, 5967, 0, LAJE, 'parede geladeira', 'W'),
    (2190, 7849, 0, 100, 0, LAJE, 'parede sul (J05)', 'W'),
    (2140, 2240, 2184, 5023, 0, LAJE, 'parede cozinha|banho', 'W'),
    (7749, 7849, 0, 9432, 0, LAJE, 'parede leste (J01–J04)', 'W'),
    (4390, 4490, 7480, 9432, 0, LAJE, 'parede oeste sala de estar', 'W'),
    (3672, 3772, 2184, 5023, 0, LAJE, 'parede banho leste (P02)', 'W'),
    (2140, 3772, 4923, 5143, 0, LAJE, 'parede concreto 22 cm (buffet)', 'W'),
    (0, 100, 0, 5967, 0, LAJE, 'parede oeste', 'W'),
    (2140, 3772, 2184, 2284, 0, LAJE, 'parede banho|quarto', 'W'),
    (3770, 7750, 3060, 3160, 0, LAJE, 'divisória sala|quarto REV W', 'W'),
    # painéis e mobiliário (R100)
    (3770, 7740, 3160, 3185, 0, 2200, 'painel sala Ipê/Tauari tom noz', 'W'),
    (5655, 6997, 3184, 3266, 710, 1490, 'TV sala', 'G'),
    (4969, 7699, 3185, 3585, 0, 500, 'rack sala', 'F'),
    (4882, 7532, 4267, 6067, 0, 450, 'sofá Ilha Taj (assento)', 'F'),
    (5540, 6740, 7266, 8466, 0, 750, 'mesa jantar Ø1,20 (aprox.)', 'F'),
    (5234, 7064, 9062, 9312, 1100, 2600, 'estante 3 prateleiras', 'F'),
    (4526, 4652, 7480, 9332, 0, 2520, 'cortina veludo R17', 'F'),
    (4683, 4713, 7985, 8685, 1000, 2400, 'quadro vertical R17', 'F'),
    (6940, 7740, 8452, 9330, 0, 1680, 'Ficus lyrata', 'F'),
    # QUARTO — layout novo (30/11): cama com cabeceira na divisória norte (SEM painel de madeira no quarto), TV na parede de tijolos (sul)
    # parede sul do quarto: só tijolos (sem painel baixo de madeira · decisão 30/11)
    (5405, 6747, 140, 200, 1100, 1880, 'TV quarto (parede sul, tijolos)', 'G'),
    (5050, 7100, 735, 3035, 0, 550, 'cama Mochi queen (cabeceira na divisória)', 'F'),
    (5050, 7100, 2875, 3035, 0, 1100, 'cabeceira estofada Mochi', 'F'),
    (7499, 7749, 140, 3035, 0, 400, 'móvel quarto gelo', 'F'),
    # hipóteses (não estão no R100)
    (2750, 4800, 140, 690, 0, 750, 'mesa office (HIPÓTESE)', 'F'),
    (2240, 3700, 5143, 5593, 0, 750, 'buffet Tauari (HIPÓTESE)', 'F'),
    # ---------------- R07 · QUARTO 2 (antiga cozinha + MaxQuintal) · Kitchen Estudo 04 rev.4 sobre a COMPAT-PB R00
    (0, 2190, 0, 100, 0, LAJE, 'fachada J06 (sul)', 'W'),
    (2140, 2240, 100, 910, 0, LAJE, 'parede quarto2|quarto (base)', 'W'),
    (2140, 2240, 910, 2184, 0, LAJE, 'parede nova drywall acústico (fecha vão da base)', 'W'),
    (100, 700, 1700, 2300, 0, 2320, 'torre técnica do aquecedor AT-A', 'F'),
    (100, 700, 2300, 5065, 0, 750, 'bancada 0,60 × 2,77', 'F'),
    (100, 380, 2300, 5065, 1250, 2250, 'nichos suspensos oeste 0,28', 'F'),
    (1890, 2140, 2300, 4830, 1000, 2250, 'nichos de livros leste 0,25', 'F'),
    (120, 2120, 130, 1530, 0, 450, 'sofá-cama aberto 2,00 × 1,40', 'F'),
    (120, 2120, 130, 330, 0, 850, 'encosto do sofá-cama', 'F'),
    (1890, 2140, 1100, 1650, 1100, 1400, 'nicho +1,10', 'F'),
    # ---------------- R07 · BANHEIRO (forro +2,33 da base) · R100 / COMPAT-PB
    (2246, 2646, 3204, 4844, 740, 880, 'bancada Linho', 'F'),
    (2240, 2262, 3224, 4824, 1340, 2240, 'espelho 160 × 90', 'F'),
    (3031, 3421, 4194, 4844, 0, 420, 'bacia', 'F'),
    (3031, 3421, 4669, 4844, 0, 800, 'caixa acoplada / parede', 'F'),
    (2246, 3672, 3196, 3212, 0, 2000, 'vidro do box', 'F'),
    (100, 2140, 5100, 5150, 0, 2400, 'porta de correr do hall (vidro)', 'F'),
]

CLARABOIA = (5171, 7091, 4790, 7791)          # vão (não furável)
CLARABOIA_EXT = (5051, 7211, 4670, 7911)      # moldura
ESCADA = (1659, 4681, 6642, 7480)

# ------------------------------------------------------------------ pontos existentes na laje (fotos 20261130, ±150 mm — CONFERIR)
EXIST = [
    ('PE-01', 5090, 8816, 'sala de estar · par Square Out P-E1', 'IMG_4778'),
    ('PE-02', 6110, 8434, 'sala de estar · alimenta a Zettelz (gancho desviador)', 'IMG_4778'),
    ('PE-03', 6975, 8743, 'sala de estar · par Square Out P-E2', 'IMG_4778'),
    ('PE-04', 3000, 6085, 'hall · par Square Out P-H1', 'IMG_4779 (cota 1,02)'),
    ('PE-05', 2919, 1086, 'quarto oeste · alimenta P-Q1 (office)', 'IMG_4780'),
    ('PE-06', 5986, 1051, 'quarto · sem uso na R05 (tampa cega) ou reserva', 'IMG_4780'),
    ('PE-07', 5899, 1403, 'quarto (marcado com X) · tampa cega', 'IMG_4780'),
    ('PE-08', 5470, 160, 'parede sul · agora lado da TV (tomada/reserva)', 'IMG_4780'),
    ('PE-09', 7093, 160, 'parede sul · agora lado da TV (tomada/reserva)', 'IMG_4780'),
]
# pontos da PLANTA BASE (EL-006 rev.09, transferidos por escala na COMPAT-PB R00, ±10 cm — CONFERIR)
BASE_EB = [
    ('EB-01', 1184, 1579, 'Quarto 2 · MaxQuintal · alimenta a linha K2'),
    ('EB-02', 1184, 3908, 'Quarto 2 · bancada · alimenta a linha K1'),
    ('EB-04', 2942, 3652, 'banheiro · teto · alimenta os 4 spots B1'),
    ('EB-05', 2464, 3862, 'banheiro · parede do espelho · fitas LED B2 (ponto que já existe)'),
    ('EB-08', 5901, 3908, 'sala de TV · cai sobre a linha do trilho TR-T: se existir na laje, substitui o PN-T'),
]
FORRO_Q2 = [(100, 2140, 100, 2184, 2320, 'forro +2,32 (MaxQuintal)'), (100, 2140, 2184, 5065, 2460, 'forro +2,46')]
FORRO_BANHO = 2330
EMB = 20   # face da lâmpada recuada ~20 mm acima da face do forro

# pontos novos (dependem de eletroduto aparente curto ou descida pela divisória drywall)
NOVOS = [
    ('PN-T', 4300, 3900, 'sala TV · alimentação do trilho TR-T', [(4300, 3160), (4300, 3900)], 'descida pela divisória drywall + 0,74 m aparente'),
    ('PN-Q1', 3800, 950, 'quarto · par Square Out P-Q1 (office)', [(2919, 1086), (3800, 1086), (3800, 950)], 'derivação de PE-05 · 1,0 m aparente'),
    ('PN-Q2', 6075, 2450, 'quarto · par Square Out P-Q2 (cabeceira)', [(6075, 3060), (6075, 2450)], 'descida pela divisória drywall + 0,61 m aparente'),
]

# ------------------------------------------------------------------ circuitos (todos com dimmer Matter, exceto arandelas)
CIRC = {
    'L1D': dict(nome='Sala de estar · pares P-E1/P-E2 (estante, quadro, Ficus)', cor=2, rgb=(230, 180, 0), dim=True),
    'L2': dict(nome='Jantar · pendente Zettelz sobre a mesa', cor=6, rgb=(200, 60, 160), dim=True),
    'H1D': dict(nome='Hall · par P-H1 (buffet + entrada)', cor=30, rgb=(230, 120, 20), dim=True),
    'T1D': dict(nome='Sala de TV · trilho único TR-T (painel + sofá)', cor=4, rgb=(0, 160, 190), dim=True),
    'Q1D': dict(nome='Quarto · office P-Q1', cor=5, rgb=(40, 90, 210), dim=True),
    'Q2D': dict(nome='Quarto · cabeceira P-Q2 (luz geral indireta na parede)', cor=1, rgb=(210, 50, 40), dim=True),
    'Q3': dict(nome='Quarto · arandelas na parede da cabeceira (interruptor na peça)', cor=3, rgb=(40, 160, 60), dim=False),
    'K1': dict(nome='Quarto 2 · duas linhas sobre a bancada e os nichos (3 pares)', cor=40, rgb=(150, 100, 40), dim=True),
    'K2': dict(nome='Quarto 2 · duas linhas no MaxQuintal / sofá-cama (2 pares)', cor=210, rgb=(150, 60, 170), dim=True),
    'B1': dict(nome='Banheiro · 4 spots de teto, luz branca 4000K', cor=150, rgb=(30, 120, 200), dim=False),
    'B2': dict(nome='Banheiro · fitas LED do espelho, em cima e embaixo, 2700K', cor=50, rgb=(225, 160, 30), dim=False),
}

# R05 misto: um único trilho, na sala de TV (sem ponto existente e com layout que pode mudar)
TRILHOS = [('TR-T', 'T1D', (4300, 3900), (7300, 3900), '2 × 1,5 m preto', [(4300, 3160), (4300, 3900)])]

# plafons: id, ponto, circuito, (x,y), tipo
PLAFONS = [
    ('P-E1', 'PE-01', 'L1D', (5090, 8816), 'par Stella Square Out STH20915PTO'),
    ('P-E2', 'PE-03', 'L1D', (6975, 8743), 'par Stella Square Out STH20915PTO'),
    ('P-H1', 'PE-04', 'H1D', (3000, 6085), 'par Stella Square Out STH20915PTO'),
    ('P-Q1', 'PN-Q1', 'Q1D', (3800, 950), 'par Stella Square Out STH20915PTO'),
    ('P-Q2', 'PN-Q2', 'Q2D', (6075, 2450), 'par Stella Square Out STH20915PTO'),
]
PL = {p[0]: p for p in PLAFONS}
def foco(pid, k):
    """posição da peça k (0/1) do par de Square Out: cubos 100 mm com eixos a ±75 mm (x) do ponto."""
    x, y = PL[pid][3]
    return (x - 75 + 150 * k, y, H_SPOT)

# ------------------------------------------------------------------ focos: id, circuito, fonte, alvo, facho, lm, função
LM = 500   # GU10 LED 7 W 2700K dimerizável (referência)
IRC90 = {'E1a', 'E1b', 'E2a', 'E2b', 'H1a', 'T1a', 'T2a'}   # demais: econômica IRC ~80
SPOTS = [
    ('E1a', 'L1D', foco('P-E1', 0), (4713, 8400, 1750), 36, LM, 'quadro vertical (parede oeste)'),
    ('E1b', 'L1D', foco('P-E1', 1), (5650, 9062, 1750), 36, LM, 'estante · metade oeste'),
    ('E2a', 'L1D', foco('P-E2', 0), (6600, 9062, 1750), 36, LM, 'estante · metade leste'),
    ('E2b', 'L1D', foco('P-E2', 1), (7380, 8950, 1100), 36, LM, 'Ficus lyrata'),
    ('H1a', 'H1D', foco('P-H1', 0), (3000, 5143, 1250), 36, LM, 'buffet Tauari + parede de concreto'),
    ('H1b', 'H1D', foco('P-H1', 1), (1900, 6550, 0), 36, LM, 'piso da entrada (P01) · circulação'),
    ('T1a', 'T1D', (5050, 3900, 2500), (5050, 3185, 1300), 36, LM, 'painel Ipê/Tauari · lado oeste da TV'),
    ('T1b', 'T1D', (5350, 3900, 2500), (5300, 4800, 450), 36, LM, 'assento do sofá · oeste (leitura)'),
    ('T2a', 'T1D', (7250, 3900, 2500), (7480, 3185, 1300), 36, LM, 'painel Ipê/Tauari · lado leste da TV'),
    ('T2b', 'T1D', (6950, 3900, 2500), (7050, 4800, 450), 36, LM, 'assento do sofá · leste (leitura)'),
    ('Q1a', 'Q1D', foco('P-Q1', 0), (3300, 420, 750), 36, LM, 'mesa office · oeste'),
    ('Q1b', 'Q1D', foco('P-Q1', 1), (4300, 420, 750), 36, LM, 'mesa office · leste'),
    ('Q2a', 'Q2D', foco('P-Q2', 0), (5500, 3035, 1550), 36, LM, 'parede da cabeceira (divisória pintada) · oeste'),
    ('Q2b', 'Q2D', foco('P-Q2', 1), (6650, 3035, 1550), 36, LM, 'parede da cabeceira (divisória pintada) · leste'),
    ('AQ-E', 'Q3', (4870, 3000, 1200), (5300, 2450, 600), 40, 250, 'arandela na parede da cabeceira · esquerda'),
    ('AQ-D', 'Q3', (7280, 3000, 1200), (6850, 2450, 600), 40, 250, 'arandela na parede da cabeceira · direita'),
]
# ------------------------------------------------------------------ R07 · Quarto 2: duas linhas da porta do hall ao centro do MaxQuintal
# eixo entre paredes x 1120 (diretriz vigente: fileiras simétricas, ±30 cm) · 5 pares a cada ~0,87 m · embutido recuado direcionável
Q2_W, Q2_E = 820, 1420
Q2_Y = [4615, 3747, 2879, 2010, 1142]      # 1º par a 0,45 m da porta; último no centro do MaxQuintal (y 100–2184)
def zq2(y): return (2460 if y > 2184 else 2320) - EMB
for i, y in enumerate(Q2_Y):
    k = i + 1; cc = 'K1' if i < 3 else 'K2'; z = zq2(y)
    if i < 3:
        SPOTS.append(('K%da' % k, cc, (Q2_W, y, z), (560, y, 750), 36, LM, 'bancada · linha oeste'))
        SPOTS.append(('K%db' % k, cc, (Q2_E, y, z), (1890, y, 1500), 36, LM, 'nichos de livros · linha leste'))
    elif i == 3:
        SPOTS.append(('K%da' % k, cc, (Q2_W, y, z), (Q2_W, y, 0), 36, LM, 'passagem junto à torre do aquecedor'))
        SPOTS.append(('K%db' % k, cc, (Q2_E, y, z), (Q2_E, y, 0), 36, LM, 'MaxQuintal · piso'))
    else:
        SPOTS.append(('K%da' % k, cc, (Q2_W, y, z), (Q2_W, y, 0), 36, LM, 'centro do MaxQuintal · sofá-cama'))
        SPOTS.append(('K%db' % k, cc, (Q2_E, y, z), (1890, 1375, 1250), 36, LM, 'nicho +1,10 (desvia do rosto de quem deita)'))
# ------------------------------------------------------------------ R07 · Banheiro: 4 spots no forro +2,33, luz branca
ZB = FORRO_BANHO - EMB
SPOTS += [
    ('B1a', 'B1', (2956, 2744, ZB), (2956, 2744, 0), 36, 450, 'box · versão IP65 (Tiny)'),
    ('B1b', 'B1', (2800, 3650, ZB), (2800, 3650, 0), 36, LM, 'frente da bancada · sul'),
    ('B1c', 'B1', (2800, 4400, ZB), (2800, 4400, 0), 36, LM, 'frente da bancada · norte'),
    ('B1d', 'B1', (3350, 4025, ZB), (3350, 4025, 0), 36, LM, 'bacia e porta P02'),
]
IRC90 |= {'K1a', 'K1b', 'K2a', 'K2b', 'K3a', 'K3b'}
K4000 = {'B1a', 'B1b', 'B1c', 'B1d'}
# fitas LED do espelho (ponto existente EB-05): id, circ, a, b, posição
FITAS = [('F1', 'B2', (2262, 3224, 2240), (2262, 4824, 2240), 'topo do espelho (+2,24)'),
         ('F2', 'B2', (2262, 3224, 1340), (2262, 4824, 1340), 'base do espelho (+1,34)')]

# pendente difuso — sobre a mesa (como na Occa+): laje logo ao norte da moldura da claraboia
ZETTELZ = dict(id='Z1', circ='L2', x=6140, y=7965, diam=800, lm=1521, base=1650,
               fonte='E27 LED 12–15 W ~1500 lm 2700K dimerizável (trocar a 3000K inclusa)')

# ------------------------------------------------------------------ raios
def norm(v):
    l = math.sqrt(sum(c * c for c in v)); return tuple(c / l for c in v)
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def ray_box(o, d, b):
    t0, t1 = -1e18, 1e18
    for i, (lo, hi) in enumerate(((b[0], b[1]), (b[2], b[3]), (b[4], b[5]))):
        if abs(d[i]) < 1e-12:
            if o[i] < lo or o[i] > hi: return None
        else:
            a, c = (lo - o[i]) / d[i], (hi - o[i]) / d[i]
            if a > c: a, c = c, a
            t0, t1 = max(t0, a), min(t1, c)
            if t0 > t1: return None
    return t0 if t0 > 1e-6 else None

def cast(o, d):
    best, hit = None, None
    if d[2] < 0:
        t = -o[2] / d[2]; best, hit = t, 'piso'
    for b in BOX:
        t = ray_box(o, d, b)
        if t is not None and (best is None or t < best):
            best, hit = t, b
    p = tuple(o[i] + d[i] * best for i in range(3))
    return p, best, hit

def cone(spot, n=48):
    _, _, o, tgt, ang, lm, _ = spot
    a = norm(tuple(tgt[i] - o[i] for i in range(3)))
    up = (0, 0, 1) if abs(a[2]) < 0.95 else (1, 0, 0)
    u = norm(cross(a, up)); v = cross(a, u)
    h = math.radians(ang / 2)
    rays = []
    for k in range(n):
        th = 2 * math.pi * k / n
        d = norm(tuple(a[i] * math.cos(h) + math.sin(h) * (u[i] * math.cos(th) + v[i] * math.sin(th)) for i in range(3)))
        p, t, b = cast(o, d)
        rays.append(dict(p=p, t=t, surf='piso' if b == 'piso' else b[6], cls='P' if b == 'piso' else b[7]))
    c, tc, bc = cast(o, a)
    # iluminância no centro do facho: I = 0,6·Φ / Ω (60 % do fluxo dentro do facho); E = I·cosθ / d²
    om = 2 * math.pi * (1 - math.cos(h))
    I = 0.6 * lm / om
    if bc == 'piso':
        nrm = (0, 0, 1)
    else:
        b = bc; eps = 2
        if abs(c[2] - b[5]) < eps: nrm = (0, 0, 1)
        elif abs(c[1] - b[2]) < eps: nrm = (0, -1, 0)
        elif abs(c[1] - b[3]) < eps: nrm = (0, 1, 0)
        elif abs(c[0] - b[0]) < eps: nrm = (-1, 0, 0)
        elif abs(c[0] - b[1]) < eps: nrm = (1, 0, 0)
        else: nrm = (0, 0, 1)
    cosi = abs(sum(-a[i] * nrm[i] for i in range(3)))
    E = I * cosi / (tc / 1000) ** 2
    surfs = sorted(set(r['surf'] for r in rays))
    glass = [r for r in rays if r['cls'] == 'G']
    return dict(center=c, center_surf='piso' if bc == 'piso' else bc[6], dist=tc, lux=E, cd=I,
                rays=rays, surfs=surfs, hits_glass=len(glass))

def build():
    out = []
    for s in SPOTS:
        r = cone(s)
        out.append(dict(id=s[0], circ=s[1], src=s[2], tgt=s[3], ang=s[4], lm=s[5], func=s[6],
                        center=r['center'], center_surf=r['center_surf'], dist=round(r['dist']),
                        lux=round(r['lux']), cd=round(r['cd']), surfs=r['surfs'], hits_glass=r['hits_glass'],
                        rays=[[round(c, 1) for c in q['p']] for q in r['rays']],
                        ray_surf=[q['surf'] for q in r['rays']]))
    return out

def zettelz_lux():
    """Lux no tampo da mesa (z 750) sob o pendente, fonte isotrópica no centro do corpo (aprox.)."""
    I = ZETTELZ['lm'] / (4 * math.pi) * 0.7   # 30 % absorvido pelo papel
    zc = ZETTELZ['base'] + ZETTELZ['diam'] / 2
    return round(I / ((zc - 750) / 1000) ** 2)

def inclinacao(s):
    o, t = s[2], s[3]
    h = math.hypot(t[0] - o[0], t[1] - o[1]); v = o[2] - t[2]
    return round(math.degrees(math.atan2(h, v)))


# 02/12/2026 — posições medidas no SKP editado pelo usuário, mantidas nesta IL-R07.
# Não repor AQ-D: corpo e feixe ausentes no arquivo fornecido.
_REPOS = {'H1a': ([2925.0, 6213.5875, 2540.0], [3000, 5143, 1250]), 'H1b': ([3075.0, 6213.5875, 2540.0], [1832.058719147643, 6441.506284555161, 0.0]), 'Q1a': ([3725.0, 1406.3893065745813, 2540.0], [3300, 420, 750]), 'Q1b': ([3875.0, 1406.3893065745813, 2540.0], [4300, 420, 750]), 'Q2a': ([5954.680042752992, 1411.175598750502, 2540.0], [5500, 3035, 1550]), 'Q2b': ([6104.680042752992, 1411.175598750502, 2540.0], [6650, 3035, 1550])}
SPOTS = [(s[0], s[1], tuple(_REPOS[s[0]][0]), tuple(_REPOS[s[0]][1]), *s[4:]) if s[0] in _REPOS else s for s in SPOTS if s[0] != 'AQ-D']
_PARES = {'P-H1': (3000.0,6213.5875), 'P-Q1': (3800.0,1406.3893065745813), 'P-Q2': (6029.680042752992,1411.175598750502)}
PLAFONS = [(a,b,c,_PARES.get(a,xy),e) for a,b,c,xy,e in PLAFONS]
PL = {p[0]:p for p in PLAFONS}


# 02/12 — pedido posterior: cama ao sul / TV ao norte, corpos sobre saídas existentes.
BOX = [(b[0],b[1],3160-b[3],3160-b[2],b[4],b[5],
        ('TV quarto (divisória norte)' if b[6].startswith('TV quarto') else
         'cama Mochi queen (cabeceira sul)' if b[6].startswith('cama Mochi') else 'cabeceira estofada Mochi sul'), b[7])
       if b[6].startswith(('TV quarto','cama Mochi','cabeceira estofada Mochi')) else b for b in BOX]
_ANCHORS={'P-E1':(5090,8816),'P-E2':(6975,8743),'P-H1':(3000,6085),'P-Q1':(2919,1086),'P-Q2':(5986,1051)}
# Center of pair is 75mm east of active electrical exit: first 100mm housing conceals exit.
PLAFONS=[(a,b,c,(_ANCHORS[a][0]+75,_ANCHORS[a][1]),e) for a,b,c,xy,e in PLAFONS]
PL={p[0]:p for p in PLAFONS}
_PAIR_IDS={'E1a':('P-E1',0),'E1b':('P-E1',1),'E2a':('P-E2',0),'E2b':('P-E2',1),'H1a':('P-H1',0),'H1b':('P-H1',1),'Q1a':('P-Q1',0),'Q1b':('P-Q1',1),'Q2a':('P-Q2',0),'Q2b':('P-Q2',1)}
_new=[]
for s in SPOTS:
    if s[0].startswith('AQ'):continue
    src=s[2];tgt=s[3];desc=s[6]
    if s[0] in _PAIR_IDS:
        pid,k=_PAIR_IDS[s[0]];x,y=_ANCHORS[pid];src=(x+150*k,y,H_SPOT)
    if s[0]=='Q2a':tgt=(5500,300,900);desc='cabeceira sul · lado oeste'
    if s[0]=='Q2b':tgt=(6650,300,900);desc='cabeceira sul · lado leste'
    if s[0]=='H1b':tgt=(src[0]-1242.941280852357,src[1]+227.918784555161,0)
    _new.append((s[0],s[1],src,tgt,s[4],s[5],desc))
SPOTS=_new+[
 ('AQ-E','Q3',(5470,160,1200),(5500,800,600),40,250,'arandela PE-08 · cabeceira sul esquerda'),
 ('AQ-D','Q3',(7093,160,1200),(6800,800,600),40,250,'arandela PE-09 · cabeceira sul direita')]
CIRC['Q2D']['nome']='Quarto · cabeceira sul P-Q2'
CIRC['Q3']['nome']='Quarto · arandelas PE-08/PE-09 na parede sul'

# Alimentação direta nos pontos existentes, sem PN-Q1/PN-Q2.
NOVOS=[n for n in NOVOS if n[0] not in ('PN-Q1','PN-Q2')]
PLAFONS=[(a,{'P-Q1':'PE-05','P-Q2':'PE-06'}.get(a,b),c,xy,e) for a,b,c,xy,e in PLAFONS]
PL={p[0]:p for p in PLAFONS}

# Consolidação atual — Boxit Duplo, orçamento e duas arandelas; 02/12/2026.
# Dimensões oficiais SE-385.2550: 180x96x130mm. Eixos ópticos esquemáticos +/-45mm.
BOXIT_GROUPS=[
 ('P-E1','PE-01','L1D',5090,8816,'E1'),('P-E2','PE-03','L1D',6975,8743,'E2'),
 ('P-H1','PE-04','H1D',3000,6085,'H1'),('P-Q1','PE-05','Q1D',2919,1086,'Q1'),
 ('P-Q2','PE-06','Q2D',5986,1051,'Q2'),
 ('P-T1','EB-08/PN-T','T1D',5050,3900,'T1'),('P-T2','EB-08/PN-T','T1D',6950,3900,'T2')]
_old={s[0]:s for s in SPOTS};_new=[]
for pid,feed,cc,x,y,prefix in BOXIT_GROUPS:
    if prefix=='T1':targets=[(5050,3185,1300),(5300,4800,450)];desc=['painel TV oeste','leitura sofá oeste']
    elif prefix=='T2':targets=[(7480,3185,1300),(7050,4800,450)];desc=['painel TV leste','leitura sofá leste']
    else:targets=[_old[prefix+'a'][3],_old[prefix+'b'][3]];desc=[_old[prefix+'a'][6],_old[prefix+'b'][6]]
    for i,dx in enumerate([-45,45,185,275]):
        _new.append((prefix+'abcd'[i],cc,(x+dx,y,2510),targets[i%2],36,500,desc[i%2]+' · Boxit '+('A' if i<2 else 'B')))
SPOTS=_new+[s for s in SPOTS if s[0].startswith(('K','B1','AQ'))]
PLAFONS=[(a,b,c,(x+115,y),'2 Boxit Duplos SE-385.2550 · 4 GU10') for a,b,c,x,y,k in BOXIT_GROUPS]
PL={p[0]:p for p in PLAFONS}
TRILHOS=[]
H_SPOT=2510
IRC90={'E1a','E1b','E2a','E2b','H1a','T1a','T2a'}
CIRC['T1D']['nome']='Sala de TV · P-T1/P-T2 · 4 Boxit / 8 GU10'
CIRC['L1D']['nome']='Estar · P-E1/P-E2 · 4 Boxit / 8 GU10'
for key in ['K1','K2','B1','B2','L2']:CIRC[key]['dim']=False
CIRC['K1']['nome']='Quarto 2 · 6 lâmpadas existentes · NÃO COMPRAR'
CIRC['K2']['nome']='MaxQuintal · 4 lâmpadas existentes · NÃO COMPRAR'
CIRC['B1']['nome']='Banheiro · 4 lâmpadas existentes · NÃO COMPRAR'
CIRC['B2']['nome']='Espelho · LED 12V 2700K · comando existente'
CIRC['L2']['nome']='Zettelz · E27 comum 2700K · sem dimmer'
CIRC['Q3']['nome']='Cabeceira sul · 2 arandelas · chave na peça'
ZETTELZ['fonte']='E27 comum 2700K ~1500 lm, não dimerizável'
BOX=[b for b in BOX if not (b[1]<=2240 and any(k in b[6] for k in ['bancada 0,60','nichos suspensos','nichos de livros','nicho +1,10'])) and 'buffet Tauari' not in b[6]]
BOX=[(b[0],b[1],5025,5065,b[4],2460,'porta camarão Q4-R12',b[7]) if 'porta de correr do hall' in b[6] else b for b in BOX]
BASE_EB=[(a,x,y,('sala TV: alimentação dos pares Boxit P-T1/P-T2 (conferir)' if a=='EB-08' else t)) for a,x,y,t in BASE_EB]
NOVOS=[(a,x,y,('alimentação alternativa dos pares Boxit P-T1/P-T2' if a=='PN-T' else t),route,obs) for a,x,y,t,route,obs in NOVOS]
# K1/K2 lâmpadas existentes; alvos de bancada/nichos sem marcenaria deixam de ser executivos.
SPOTS=[(a,c,src,(src[0],src[1],750) if a.startswith('K') and int(a[1])<=3 else (src[0],src[1],450) if a=='K5b' else tgt,ang,lm,
        'área de trabalho · existente' if a.startswith('K') and int(a[1])<=3 else 'MaxQuintal · existente' if a.startswith('K') else desc)
       for a,c,src,tgt,ang,lm,desc in SPOTS]

if __name__ == '__main__':
    res = build()
    for r in res:
        flag = ' !! VIDRO/TV' if r['hits_glass'] else ''
        print('%-5s %-4s %-46s centro=%-32s d=%4d  E≈%4d lx  sup=%s%s' % (
            r['id'], r['circ'], r['func'], r['center_surf'], r['dist'], r['lux'], ','.join(r['surfs']), flag))
    print('Zettelz: mesa ≈', zettelz_lux(), 'lx')
    print('inclinação dos focos (graus a partir da vertical):', {s[0]: inclinacao(s) for s in SPOTS})
