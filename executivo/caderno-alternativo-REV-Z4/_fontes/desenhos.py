# -*- coding: utf-8 -*-
"""Plantas e detalhes usados pelo Caderno Alternativo e pelo Caderno de Fornecedores · REV. Z"""
from base import *
import eletrica_eli_r03 as EL
import iluminacao_il_r10 as IL

RP = 'Base: levantamento de 02/09/2026 e medidas de obra do banheiro de 14/11/2026.'
A = {k: area(v) for k, v in AMB.items()}
TOT = sum(A.values())
XR, LR = 222, 184                     # coluna da direita
PALHA = '#e8dcb9'                      # cor de tela, só para leitura da planta
REVS = [('REV. W', '16/11', 'Emissão anterior, com closet aberto e cozinha.'),
        ('REV. Y, Z', '26/12', 'Closet fechado, parede de 15 cm e Quarto 2; EXECUTIVO FINAL no CADCraft.'),
        ('REV. Z1', '26/12', 'R02 para os dois lados, P02 para dentro, piso Palha, paginação do banheiro.'),
        ('REV. Z2', '26/12', 'Box na prancha de esquadrias; divisão real das janelas; box na FO-07.'),
        ('REV. Z3', '26/12', 'P02 com vão de 900 × 2100; box de 3 lâminas, da AT-B à parede leste.'),
        ('REV. Z4', '26/12', 'Box com 1 lâmina fixa, junto da AT-B, e 2 de correr.')]


def planta_(F, e=50, px=38, py=43, **k):
    P = Planta(F, px, py, e); P.base(**k); return P


def demolicao(F):
    P = planta_(F, areas=False); P.norte()
    for r in [(740, 2190, 2634, 2734), (740, 840, 200, 2634)]:
        P.rect(r, st=DEM, w=.9, dash=[3, 2])
    P.rect((2240, 3672, 2209, 2259), st=DEM, w=.9, dash=[3, 2])
    P.rect((100, 2140, 2184, 2284), st='#9e9e9e', w=.8, dash=[1.2, 1.6])
    P.tag(1500, 2960, 'D10', (1500, 2700), DEM); P.tag(430, 1000, 'D09', (780, 1200), DEM)
    P.tag(1300, 2080, 'R04 cancelada', None, '#777777'); P.tag(2850, 1700, 'D06 + R02', (2850, 2180))
    P.tag(1500, 1350, 'R05', (2180, 1450)); P.rect((3672, 3772, 3284, 3384), st=DEM, w=.9, dash=[3, 2]); P.tag(4400, 3420, 'P02 +10 cm', (3740, 3334), DEM); P.tag(4450, 2650, 'D01', (4450, 3080), DEM)
    P.tag(3000, 4500, 'D02 · D03 · D04', None, DEM); P.tag(6120, 6700, 'D07 forro · D08 pisos', None, DEM)
    return P


def piso(F):
    F.faixa((1, 2))
    P = Planta(F, 38, 43, 50)
    for k, q in AMB.items():
        P.poly(q, fill='#f7f5f0' if k == 'Banheiro' else PALHA, st=None)
    for r in [(653, 753, 6330, 7330), (4002, 4902, 3056, 3156)]:
        P.rect(r, fill=PALHA, st=None)
    P.rect(P02, fill='#f7f5f0', st=None)
    P.base(fundo=None, areas=True); P.marcas(((2, 2700, 2600),))
    P.rect((2240, 3672, 2309, 4845), st=MAG, w=1, dash=[3, 2])
    P.l((3672, 3284), (3672, 4184), MAG, 1.4)
    F.leg(25, 21, [('cx', PALHA, 'Monolítico, cor Palha'), ('cx', '#f7f5f0', 'Banheiro: Silex Branco 90 × 90')])
    return P


def detalhe_paredes(F):
    F.faixa((1, 2))
    P = Planta(F, 26, 62, 20, 1500, 700)
    P.recorte(1500, 4300, 700, 3500)
    P.base(nomes=False, ids=False, portas=False)
    P.rect((2496, 3666, 2191, 2309), fill='#ffffff', st=AZUL, w=.8)
    P.l((4002, 3056), (4002, 2156), PRETO, 1.1)
    P.solta()
    F.rect(26, 62, 166, 202, st=CLARO, w=.6)
    F.t(26, 211, 'PLANTA 1:20', 8, 'B')
    P.cota([2159, 2309], 3950, hor=False, sz=8, ref=3772); P.cota([2140, 2240, 3672, 3772], 2480, sz=8)
    P.cota([910, 2284], 2060, hor=False, sz=8); P.cota([2496, 3666], 2010, sz=8); P.cota([2191, 2309], 2380, hor=False, sz=7, cor=AZUL)
    P.t(1760, 1200, 'QUARTO 2', 9, 'B', PRETO, 'c'); P.t(3100, 1200, 'CLOSET DO QUARTO 1', 9, 'B', PRETO, 'c'); P.t(3250, 2900, 'BOX', 9, 'B', PRETO, 'c')
    P.t(2371, 2800, 'AT-B', 8, 'B', '#333333', 'c', 90)
    P.tag(2700, 1720, 'R02 · 15 cm', (2700, 2145)); P.tag(1750, 1900, 'R05 · 10 cm', (2140, 1900))
    P.tag(3400, 2620, 'nicho', (3400, 2230), AZUL)
    F.t(26, 54, 'Face do box em y 2309; face do quarto em y 2159 (mm, origem COMPAT-PB R00).', 7.4, 'R', CINZA)
    F.leg(26, 46, [('hac', NOVA, 'Parede nova'), ('cx', '#ffffff', 'Nicho do box'), ('cx', '#bdbdbd', 'AT-B, não demolir')])
    # corte vertical da R02
    S = Planta(F, 186, 62, 20, 1900, 0)
    S.rect((1900, 2700, -100, 0), fill='#c9c9c9', st=PRETO, w=.6); S.rect((1900, 2700, 2620, 2720), fill='#c9c9c9', st=PRETO, w=.6)
    S.hac((2159, 2309, 0, 2620)); S.rect((2191, 2309, 1077, 1546), fill='#ffffff', st=AZUL, w=.8)
    S.rect((2309, 2700, 2330, 2342), fill='#ffffff', st=PRETO, w=.6)
    F.t(186, 211, 'CORTE DA R02 1:20', 8, 'B')
    S.cota([2159, 2309], 2820, sz=8, ref=2720); S.cota([0, 1077, 1546, 2330, 2620], 2560, hor=False, sz=7.4)
    S.t(2010, 1900, 'CLOSET', 7.4, 'B', PRETO, 'c', 90); S.t(2400, 500, 'BOX', 7.4, 'B', PRETO, 'c')
    return P


def luz_ar(F):
    P = planta_(F, nomes=False, areas=False, cinza=True)
    P.rect(CLARAB, fill='#e3f0fa', st=AZUL, w=.7); P.t(6131, 6230, 'CLARABOIA', 8, 'B', AZUL, 'c'); P.t(6131, 6040, '1,92 × 3,00 m · não furar', 7, 'R', AZUL, 'c')
    P.rect((100, 2140, 100, 5065), st=VERDE, w=.8, dash=[3, 2]); P.rect((2240, 3672, 2309, 4845), st=VERDE, w=.8, dash=[3, 2])
    C_ = {'P': '#d98200', 'F': '#c0392b', 'QP': '#2e7d32', 'QF': '#ad1457'}
    for a, b in IL.lados(*IL.MOLDURA) + [IL.LIGACAO]: P.l(a, b, C_['P'], 1.7)
    for s in (IL.NORTE, IL.SUL): P.l(*s, C_['F'], 1.7)
    for s in IL.Q_U: P.l(*s, C_['QP'], 1.7)
    P.l(*IL.Q_CAB, C_['QF'], 1.7)
    for i, c, tp, (x, yy), alvo in IL.SPOTS_R10:
        dx, dy = alvo[0] - x, alvo[1] - yy; n = math.hypot(dx, dy)
        P.l((x, yy), (x + 330 * dx / n, yy + 330 * dy / n), C_[c], .7); P.circ(x, yy, .9, fill='#ffffff', st=C_[c], w=.8)
    for i, c, (x, yy), _ in IL.PLAFONS_R9:
        P.rect((x - 110, x + 110, yy - 110, yy + 110), fill='#ffffff', st='#6a1b9a', w=.9); P.t(x + 170, yy - 40, i, 7, 'B', '#6a1b9a')
    for x, yy in [(5774, 8261), (6115, 8441), (6469, 8291)]: P.circ(x, yy, 2.4, st='#6a1b9a', w=.8)
    P.t(6640, 8230, 'pendentes', 6.6, 'R', '#6a1b9a')
    for a in EL.AC:
        P.rect(a['box'], fill='#d5edf7', st=AZUL, w=.8); x0, x1, y0, y1 = a['box']
        P.t((x0 + x1) / 2, (y0 + y1) / 2 - 40, a['id'], 6.6, 'B', AZUL, 'c', 90 if y1 - y0 > x1 - x0 else 0)
    P.circ(3056, 3534, 1.6, fill='#d5edf7', st=AZUL); P.t(3170, 3490, 'EX01', 6.6, 'B', AZUL)
    for n, x, yy in [('QUARTO 2', 1000, 3700), ('HALL', 2450, 5600), ('QUARTO 1', 4400, 700), ('BANHEIRO', 2960, 4500)]: P.t(x, yy, n, 7, 'B', PRETO, 'c')
    F.leg(25, 21, [('ln', C_['P'], 'Sala, principal'), ('ln', C_['F'], 'Sala, foco'), ('ln', C_['QP'], 'Quarto 1'), ('ln', C_['QF'], 'Cabeceira'), ('cx', '#d5edf7', 'Ar'), ('tr', VERDE, 'Forro')])
    return P


def eletrica(F):
    P = planta_(F, nomes=False, areas=False, cinza=True, ids=False)
    for j, x, yy, r in [('J01', 7640, 8471, 90), ('J02', 7640, 6501, 90), ('J03', 7640, 4150, 90), ('J04', 7640, 1581, 90), ('J05', 2720, 330, 0), ('J06', 1110, 170, 0)]:
        P.t(x, yy, j, 6.6, 'B', CINZA, 'c', r)
    # rótulos fora da posição padrão, para não encavalar: id -> dx, dy, alinhamento, rotação
    ROT = {'QD': (170, 60, 'l', 0), 'CX-SIN': (0, -170, 'c', 0), 'BT-3': (90, -150, 'l', 0), 'BT-2': (90, -150, 'l', 0), 'S-B2': (90, -35, 'l', 0),
           'T07': (0, -170, 'c', 0), 'T-OFb': (90, 10, 'l', 0), 'PE-09': (-25, 90, 'l', 90), 'BT-TV': (75, 90, 'l', 90), 'S-B': (90, -35, 'l', 0),
           'S-Q1': (-55, -190, 'l', 0), 'T-AQ': (0, -170, 'c', 0)}
    cor = {'TOM': PRETO, 'TUE': MAG, 'CMD': AZUL, 'MOT': VERDE, 'REDE': '#7a4fc2', 'QD': MAG}
    des = 0
    for q in EL.PONTOS:
        if q['cat'] not in cor or q['status'] in ('ANULADO', 'OPCIONAL') or q['id'].startswith('AQ'):
            continue
        x, yy, c = q['x'], q['y'], cor[q['cat']]
        if q['id'] in ('S-Q4', 'T-BW'): yy = 2159 - 24             # acompanham a face nova da R02
        if q['id'] == 'S-B': x, yy = 3800, 4400                  # o vão de 900 ocupa o lugar antigo; posição proposta, face do hall
        if q['status'] == 'DESATIVAR':
            a, b = P.p(x, yy); F.l(a - 1.2, b - 1.2, a + 1.2, b + 1.2, DEM, 1); F.l(a - 1.2, b + 1.2, a + 1.2, b - 1.2, DEM, 1); c = DEM; des += 1
        elif q['cat'] == 'QD': P.rect((x - 143, x + 143, yy, yy + 200), fill=MAG, st=MAG)
        else: P.circ(x, yy, 1.05, fill='#ffffff' if q['cat'] != 'CMD' else c, st=c, w=.8)
        # rótulo para dentro do ambiente
        k, s = q['id'], 5.6
        if k in ROT: dx, dy, al, r = ROT[k]; P.t(x + dx, yy + dy, k, s, 'B', c, al, r)
        elif x < 200 or (x < 900 and yy < 6300): P.t(x + 90, yy - 35, k, s, 'B', c)
        elif x > 7600: P.t(x - 90, yy - 35, k, s, 'B', c, 'r')
        elif 2050 < x < 2140: P.t(x - 90, yy - 35, k, s, 'B', c, 'r')
        elif yy < 220 or (3150 < yy < 3400) or 5050 < yy < 5100: P.t(x + 18, yy + 90, k, s, 'B', c, 'l', 90)
        elif 9200 < yy or 3000 < yy < 3100 or 4780 < yy < 4845 or 2090 < yy < 2170: P.t(x + 18, yy - 90, k, s, 'B', c, 'r', 90)
        else: P.t(x + 90, yy - 35, k, s, 'B', c)
    for n, x, yy in [('SALA DE ESTAR', 6120, 8500), ('SALA DE TV', 5700, 5000), ('HALL', 2950, 6000), ('QUARTO 1', 5700, 1700), ('QUARTO 2', 1250, 3200), ('BANHEIRO', 3090, 2750), ('CLOSET', 3000, 1300)]: P.t(x, yy, n, 7, 'B', '#8a8a8a', 'c')
    F.leg(25, 21, [('o', '#ffffff', 'Tomada'), ('o', AZUL, 'Comando'), ('ln', MAG, 'Uso específico e quadro'), ('ln', VERDE, 'Motor de persiana'), ('ln', '#7a4fc2', 'Rede'), ('ln', DEM, 'Desativar')])
    return P


def laminas(P):
    """três lâminas do box, fechadas; a primeira, junto da AT-B, é fixa (em preto)"""
    for i, yy in enumerate(VB_Y):
        x0 = VB[0] + i * (LAM - 30); P.rect((x0, x0 + LAM, yy - 4, yy + 4), fill=AZUL if i else PRETO, st=AZUL if i else PRETO, w=.6)


def banheiro(F):
    F.faixa((1, 2, 'P'))
    P = Planta(F, 40, 48, 20, 1900, 1950)
    P.recorte(1900, 4700, 1950, 5200); P.base(nomes=False, ids=False, areas=False); P.solta()
    P.rect((2246, 2646, 3204, 4844), fill='#ffffff', st=PRETO, w=.7)
    a, b = P.p(2446, 4034); F.circ(a, b, 7.5, st=PRETO, w=.6)
    P.rect((3031, 3421, 4669, 4844), fill='#ffffff', st=PRETO, w=.6); a, b = P.p(3226, 4430); F.elipse(a, b, 8.7, 12, fill='#ffffff')
    P.marcas(((1, 3400, 2060), (2, 2800, 3000))); P.rect((2498, 2588, 2356, 3076), fill='#e6e6e6', st=PRETO, w=.5); laminas(P)
    P.rect((2496, 3666, 2191, 2309), fill='#ffffff', st=AZUL, w=.8)
    for x, yy, s in [(2446, 3560, 'bancada'), (3226, 4530, 'bacia'), (3180, 2740, 'BOX'), (3080, 2230, 'nicho'), (2371, 2560, 'AT-B')]: P.t(x, yy, s, 7.6, 'B', CINZA, 'c')
    P.t(2660, 2520, 'ralo linear 720', 6.8, 'R', CINZA, 'l', 90); P.t(3060, 3250, 'box: 1 fixa + 2 de correr · 1170', 6.8, 'R', AZUL, 'c')
    P.t(3400, 3850, 'P02', 9, 'B', PRETO, 'c'); P.t(4180, 3700, 'HALL', 8, 'B', CINZA, 'c')
    P.cota([2140, 2240, 3672, 3772], 5180, sz=8); P.cota([2159, 2309, 3184, 4845, 5065], 2020, hor=False, sz=8, ref=2140)
    P.cota([2159, 3284, 4184, 5065], 4560, hor=False, sz=8, ref=3772)
    F.leg(40, 40, [('hac', NOVA, 'Parede nova'), ('cx', '#bdbdbd', 'AT-B, prumadas do condomínio: não demolir')])
    return P


def piso_banheiro(F, px, py):
    """paginação do Silex Branco 90 x 90; junta de 2 mm; medidas entre faces acabadas"""
    P = Planta(F, px, py, 20, 2246, 2309)
    P.rect((2246, 3666, 2309, 4844), fill='#ffffff', st=PRETO, w=1.1)
    P.rect((2246, 2496, 2309, 3184), fill='#bdbdbd', st=CINZA, w=.5); P.rect((2498, 2588, 2356, 3076), fill='#dcdcdc', st=PRETO, w=.5)
    for k, x0, x1, y0, y1 in [('1', 2766, 3666, 2311, 3183), ('2', 2590, 2764, 2311, 3183), ('3', 2766, 3666, 3185, 4085), ('4', 2246, 2764, 3185, 4085), ('5', 2766, 3666, 4087, 4843), ('6', 2246, 2764, 4087, 4843)]:
        P.rect((x0, x1, y0, y1), fill='#f7f5f0', st=CINZA, w=.5); P.t((x0 + x1) / 2, (y0 + y1) / 2, k, 9, 'B', PRETO, 'c')
        P.t((x0 + x1) / 2, (y0 + y1) / 2 - 90, '%d × %d' % (x1 - x0, y1 - y0), 6.4, 'R', CINZA, 'c', 0) if x1 - x0 > 200 else None
    P.rect((3666, 3766, 3284, 4184), fill='#f7f5f0', st=CINZA, w=.5); P.t(3735, 3734, 'soleira P02', 6, 'R', CINZA, 'c', 90)
    laminas(P); P.t(3215, 3030, 'box: 1 fixa + 2 de correr', 6.2, 'R', AZUL, 'c')
    P.t(2371, 2700, 'AT-B', 7, 'B', CINZA, 'c', 90); P.t(2556, 2700, 'ralo', 6.4, 'R', CINZA, 'c', 90)
    P.l((3400, 2480), (2850, 2480), AZUL, .7); P.l((2850, 2480), (2920, 2515), AZUL, .7); P.l((2850, 2480), (2920, 2445), AZUL, .7); P.t(3420, 2460, 'caimento', 6, 'R', AZUL)
    P.cota([2309, 3184, 4844], 2120, hor=False, sz=7.4, ref=2246); P.cota([2246, 2765, 3666], 2200, sz=7.4, ref=2309)
    F.t(px, py + 131, 'PAGINAÇÃO DO PISO 1:20 · Eliane Silex Branco 90 × 90', 7.6, 'B')
    return P


def quarto2(F):
    P = Planta(F, 36, 50, 30, 0, 0)
    P.recorte(-10, 2700, -10, 6000); P.base(nomes=False, areas=False, ids=False); P.solta()
    P.t(1250, 3500, 'QUARTO 2', 11, 'B', PRETO, 'c'); P.t(1250, 3330, br(A['Quarto 2 / escritório']) + ' m²', 8.5, 'R', CINZA, 'c'); P.t(400, 1950, 'AT-A', 8, 'B', CINZA, 'c')
    P.t(1110, 180, 'J06', 8, 'B', CINZA, 'c'); P.t(1300, 5780, 'HALL', 8, 'B', CINZA, 'c'); P.t(1200, 5180, 'P04 · 3 folhas de ~0,68 m', 7.6, 'B', AZUL, 'c'); P.t(280, 5400, 'folhas recolhidas', 6.8, 'R', AZUL)
    P.rect((1900, 2140, 2400, 3200), fill='#d5edf7', st=AZUL, w=.7); P.t(2040, 2800, 'AC-Q4', 7, 'B', AZUL, 'c', 90)
    for x, yy, s in [(2110, 4960, 'S1'), (2110, 1780, 'S2')]: P.circ(x, yy, 1.2, fill=AZUL, st=AZUL); P.t(x - 70, yy - 30, s, 7.6, 'B', AZUL, 'r')
    P.tag(1500, 1300, 'R05', (2180, 1300))
    P.cota([100, 2140, 2240], -250, sz=8, ref=0); P.cota([0, 100, 910, 2284, 4845], 2560, hor=False, sz=8, ref=2240); P.cota([100, 5065, 5745], -250, hor=False, sz=8, ref=0)
    F.leg(36, 24, [('hac', NOVA, 'Parede nova'), ('ln', AZUL, 'Porta camarão'), ('cx', '#fff3a8', 'Aquecedor a gás')])
    return P


def esq(F, x, yb, nome, lg, hh, pe, sub, cor_=PRETO, folhas=1, fill='#dcecf3'):
    e = 50; a = lg * 1000 / e; h = hh * 1000 / e; b = yb + pe * 1000 / e
    F.l(x - 5, yb, x + a + 5, yb, CINZA, .5); F.rect(x, b, x + a, b + h, fill=fill, st=PRETO, w=.9)
    for i in range(1, folhas): F.l(x + a * i / folhas, b, x + a * i / folhas, b + h, PRETO, .5)
    F.t(x + a / 2, yb + 50, nome, 9, 'B', cor_, 'c'); F.t(x + a / 2, yb - 5, '%s × %s m' % (br(lg), br(hh)), 7.6, 'R', PRETO, 'c'); F.t(x + a / 2, yb - 9, sub, 6.8, 'R', CINZA, 'c')
