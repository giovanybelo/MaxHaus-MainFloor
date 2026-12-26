# -*- coding: utf-8 -*-
"""IL-R10 EXECUTIVO FINAL · 26/12/2026 · geometria do projeto (derivada da projeto_r9 com os ajustes de 26/12):
norte e sul com a largura da moldura (2,22 m, alinhados às bordas); Quarto 1 em quadrado fechado de 2,22 m,
da cabeceira até a altura de Q2/Q4 da R9 (y 2350); cabeceira também 2,22 m. Usado por gerar_il_r10.py e lux_r10.py.
mm, origem COMPAT-PB R00, x leste, y norte. Trilho Stella Eco preto sobreposto direto na laje (+2620), spots para baixo.
Circuitos: P = sala luz principal (moldura, inclui os 2 spots da claraboia) · F = sala foco (norte + TV)
           QP = Quarto 1 luz principal (3 lados do quadrado) · QF = Quarto 1 cabeceira · H = hall · C = guarda-roupa · J = pendentes (existentes)."""
TETO = 2620
CLARABOIA = (5171, 7091, 4790, 7791)
OF = 150                                                     # trilho a 15 cm da borda da claraboia
MOLDURA = (CLARABOIA[0] - OF, CLARABOIA[1] + OF, CLARABOIA[2] - OF, CLARABOIA[3] + OF)   # 5021, 7241, 4640, 7941
MX0, MX1, MY0, MY1 = MOLDURA
CCX, CCY = (CLARABOIA[0] + CLARABOIA[1]) / 2, (CLARABOIA[2] + CLARABOIA[3]) / 2

def lados(x0, x1, y0, y1):
    return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]

EB08 = (5901, 3908)
LIGACAO = ((5901, 3958), (5901, MY0))                        # trilho de ligação EB-08 → moldura (conexão T), alimentador próprio
NORTE = ((MX0, 8780), (MX1, 8780))                         # foco: quadro, estante, Ficus · alimentado no PE-01
SUL = ((MX0, 3908), (MX1, 3908))                           # foco: painel da TV · alimentado no EB-08
TRILHOS_SALA = lados(*MOLDURA) + [LIGACAO, NORTE, SUL]
# Quarto 1: quadrado fechado 2,22 m centrado no PE-06 (x 5986). Oeste, norte e leste = luz principal;
# cabeceira (sul, sobre o PE-06) = foco, circuito próprio, folga de 50 mm nos dois cantos para separar os circuitos.
QW = MX1 - MX0                                               # 2220, mesma largura da moldura
Q = (5986 - QW // 2, 5986 + QW // 2, 1051, 2350)           # 4876, 7096, 1051, 2350
GAP = 50
Q_U = [((Q[0], Q[2] + GAP), (Q[0], Q[3])), ((Q[0], Q[3]), (Q[1], Q[3])), ((Q[1], Q[3]), (Q[1], Q[2] + GAP))]
Q_CAB = ((Q[0], Q[2]), (Q[1], Q[2]))
TRILHOS_QUARTO = Q_U + [Q_CAB]
CANALETA_Q = ((5986, 1081), (Q[0], 1081))                    # cabo do retorno QP do PE-06 até a ponta oeste, em canaleta preta

# id, circuito, tipo de facho (P aberto 60° · F foco 36° · K claraboia 36°), posição no trilho, alvo (x, y, z)
SPOTS_R10 = []
for i, y in enumerate((5000, 6290, 7580)):
    SPOTS_R10 += [('P%d' % (i + 1), 'P', 'P', (MX0, y), (MX0 - 900, y, 400)),
                 ('P%d' % (i + 4), 'P', 'P', (MX1, y), (MX1 + 900, y, 400))]
for i, x in enumerate((5650, 6560)):
    SPOTS_R10 += [('P%d' % (i + 7), 'P', 'P', (x, MY1), (x, MY1 + 900, 400)),
                 ('P%d' % (i + 9), 'P', 'P', (x, MY0), (x, MY0 - 900, 400))]
# K1/K2 inclinados ~38° para cima (R10): na R9, mirando o centro do vão, ficavam quase horizontais e metade do facho
# atravessava a sala na altura dos olhos. Ângulo final depende da profundidade do vão (medir em 28/12).
SPOTS_R10 += [('K1', 'P', 'K', (MX0, 5650), (CCX, 5650, TETO + 0.78 * (CCX - MX0))),
              ('K2', 'P', 'K', (MX1, 6930), (CCX, 6930, TETO + 0.78 * (MX1 - CCX)))]
SPOTS_R10 += [('F1', 'F', 'F', (5250, 8780), (4490, 8335, 1700)), ('F2', 'F', 'F', (5800, 8780), (5650, 9062, 1750)),
              ('F3', 'F', 'F', (6500, 8780), (6600, 9062, 1750)), ('F4', 'F', 'F', (7200, 8780), (7340, 8890, 1100)),
              ('F5', 'F', 'F', (5400, 3908), (5400, 3160, 1300)), ('F6', 'F', 'F', (6900, 3908), (6900, 3160, 1300))]
SPOTS_R10 += [('Q1', 'QP', 'P', (Q[0], 1500), (Q[0] - 600, 1500, 400)), ('Q2', 'QP', 'P', (Q[0], 2100), (Q[0] - 600, 2100, 400)),
              ('Q3', 'QP', 'P', (Q[1], 1500), (Q[1] + 600, 1500, 400)), ('Q4', 'QP', 'P', (Q[1], 2100), (Q[1] + 600, 2100, 400)),
              ('Q5', 'QF', 'F', (5486, Q[2]), (5486, 140, 1300)), ('Q6', 'QF', 'F', (6486, Q[2]), (6486, 140, 1300))]
FOCO_TXT = {'F1': 'quadro parede oeste', 'F2': 'estante', 'F3': 'estante', 'F4': 'Ficus', 'F5': 'painel TV', 'F6': 'painel TV',
            'K1': 'dentro da claraboia', 'K2': 'dentro da claraboia', 'Q5': 'cabeceira', 'Q6': 'cabeceira'}
PLAFONS_R9 = [('PH', 'H', (3000, 6085), [(2500, 5585, 0), (3500, 5585, 0), (2500, 6585, 0), (3500, 6585, 0)]),
              ('PC', 'C', (2919, 1086), [(2419, 586, 0), (3419, 586, 0), (2419, 1586, 0), (3419, 1586, 0)])]   # PC 26/12: igual ao hall, 4 direções
ALIM_R9 = [(5090, 8816), (6975, 8743), EB08, (5986, 1051)]
PONTOS = {'PE-01': (5090, 8816, 'F · trilho norte'), 'PE-03': (6975, 8743, 'sob o trilho norte · tampa cega'),
          'EB-08': (5901, 3908, 'P · moldura + F · trilho da TV'), 'PE-02': (6110, 8434, 'J · pendentes'),
          'PE-04': (3000, 6085, 'H · plafon hall'), 'PE-05': (2919, 1086, 'C · plafon guarda-roupa'),
          'PE-06': (5986, 1051, 'QP · quadrado + QF · cabeceira'), 'PE-07': (5899, 1403, 'tampa cega')}

def comp(a, b):
    return abs(b[0] - a[0]) + abs(b[1] - a[1])

def metros():
    return {'moldura': sum(comp(a, b) for a, b in lados(*MOLDURA)), 'ligacao': comp(*LIGACAO), 'norte': comp(*NORTE),
            'sul': comp(*SUL), 'quarto_3lados': sum(comp(a, b) for a, b in Q_U), 'cabeceira': comp(*Q_CAB)}

if __name__ == '__main__':
    m = metros(); print({k: round(v / 1000, 2) for k, v in m.items()}, 'total', round(sum(m.values()) / 1000, 2))
    from collections import Counter
    print(len(SPOTS_R10), Counter((s[1], s[2]) for s in SPOTS_R10))
