# -*- coding: utf-8 -*-
"""Prancha de esquadrias (CA-07): janelas, portas e box. Usada no caderno e na folha avulsa para fornecedores.

Larguras das janelas: scan de 02/09/2026. Alturas: medição do cliente de 12/09/2026. Divisão dos caixilhos: fotos de 02/09 e 13/12/2026.
Box: EB-R02 (vidro a y 3200, painel fixo a oeste, folha de correr a leste, altura 2100)."""
from base import *
from desenhos import esq, RP, XR, LR

AMB_J = {'J01': 'Sala de estar', 'J02': 'Sala de TV', 'J03': 'Sala de TV', 'J04': 'Quarto 1', 'J05': 'Quarto 1, closet', 'J06': 'Quarto 2'}
PEITORIL = 710          # J01 a J05: só para desenhar (modelo 3D); não foi medido
VIDRO, CAIXILHO = '#dcecf3', '#2b2b2b'


def janela(F, x, yb, j, e=50):
    nome, lg, hh = j[0], j[6] * 1000, j[7] * 1000
    a, h, b = lg / e, hh / e, yb + (100 if nome == 'J06' else PEITORIL) / e
    F.l(x - 5, yb, x + a + 5, yb, CINZA, .5); F.rect(x, b, x + a, b + h, fill=VIDRO, st=CAIXILHO, w=1.4)
    t = b + h * .37                                   # travessa: proporção tirada das fotos
    F.l(x, t, x + a, t, CAIXILHO, 1.2)
    n = {'J02': 3, 'J06': 2}.get(nome, 2)
    for i in range(1, n):
        F.l(x + a * i / n, b, x + a * i / n, t if nome == 'J06' else b + h, CAIXILHO, 1.2)
    if nome != 'J06':
        for i in range(n):                            # maxim-ar: vértice do triângulo no lado da articulação (topo)
            x0, x1 = x + a * i / n, x + a * (i + 1) / n
            F.l(x0, t, (x0 + x1) / 2, b + h, CINZA, .35, [2, 1.4]); F.l(x1, t, (x0 + x1) / 2, b + h, CINZA, .35, [2, 1.4])
    F.t(x + a / 2, b + h + 2.5, nome, 9, 'B', PRETO, 'c')
    F.t(x + a / 2, yb - 4.6, '%d × %d mm' % (round(lg), round(hh)), 7.8, 'B', PRETO, 'c')
    F.t(x + a / 2, yb - 8.2, AMB_J[nome], 6.8, 'R', CINZA, 'c')
    F.t(x + a / 2, yb + 3.2 if nome != 'J06' else yb - 11.4, 'peitoril a medir' if nome != 'J06' else 'peitoril 100 mm', 5.8, 'R', DEM if nome != 'J06' else CINZA, 'c')


def box_vista(F, x, yb, e=50):
    """vista de dentro do banheiro, olhando para o box: correr à esquerda, fixo à direita"""
    s = lambda v: v / e
    F.l(x - 4, yb, x + s(1420) + 4, yb, CINZA, .5)
    F.rect(x + s(682), yb, x + s(1416), yb + s(2100), fill=VIDRO, st=AZUL, w=.9)
    F.rect(x + s(4), yb + .2, x + s(726), yb + s(2100), fill='#c5e0ec', st=AZUL, w=.9)
    F.l(x, yb + s(2100) + .8, x + s(1420), yb + s(2100) + .8, PRETO, 1.2)
    m = yb + s(1000)
    F.l(x + s(180), m, x + s(560), m, AZUL, .8); F.l(x + s(560), m, x + s(480), m + 1, AZUL, .8); F.l(x + s(560), m, x + s(480), m - 1, AZUL, .8)
    F.t(x + s(365), yb + s(1500), 'correr', 6.4, 'B', AZUL, 'c'); F.t(x + s(1070), yb + s(1500), 'fixo', 6.4, 'B', AZUL, 'c')
    F.t(x + s(710), yb + s(2100) + 3.6, 'VB · box', 9, 'B', AZUL, 'c')
    F.t(x + s(710), yb - 4.6, '1420 × 2100 mm', 7.8, 'B', PRETO, 'c'); F.t(x + s(710), yb - 8.2, 'banheiro', 6.8, 'R', CINZA, 'c')


def portas(F, xs, yb):
    for x, a in zip(xs, [('P01', 1.0, 2.29, 'entrada'), ('P02', .7, 2.10, 'banheiro'), ('P03', .9, 2.10, 'Quarto 1'), ('P04', 2.04, 2.40, 'Quarto 2, camarão')]):
        n, lg, hh, sub = a; w, h = lg * 20, hh * 20
        F.l(x - 4, yb, x + w + 4, yb, CINZA, .5); F.rect(x, yb, x + w, yb + h, fill='#f2f2f2', st=PRETO, w=.9)
        if n == 'P04':
            for i in (1, 2): F.l(x + w * i / 3, yb, x + w * i / 3, yb + h, PRETO, .5)
        if n == 'P02': F.circ(x + 7, yb + 31.5, 4, fill=VIDRO, w=.5)
        F.t(x + w / 2, yb + h + 2.5, n, 9, 'B', PRETO, 'c')
        F.t(x + w / 2, yb - 4.6, '%d × %s' % (lg * 1000, 'a medir' if n == 'P04' else '%d mm' % round(hh * 1000)), 7.8, 'B', PRETO, 'c'); F.t(x + w / 2, yb - 8.2, sub, 6.8, 'R', CINZA, 'c')


def box_planta(F, px, py, e=25):
    P = Planta(F, px, py, e, 2246, 2309)
    P.rect((2246, 3666, 2309, 3204), fill='#f7f5f0', st=PRETO, w=.8)
    P.rect((2246, 2496, 2309, 3184), fill='#bdbdbd', st=CINZA, w=.5); P.t(2371, 2740, 'AT-B', 6.4, 'B', CINZA, 'c', 90)
    P.rect((2246, 2646, 3204, 3480), fill='#ffffff', st=CINZA, w=.5); P.t(2446, 3310, 'bancada', 6, 'R', CINZA, 'c')
    P.rect((2250, 2984, 3190, 3200), fill=AZUL, st=AZUL, w=.7); P.rect((2940, 3662, 3210, 3220), fill=AZUL, st=AZUL, w=.7)
    P.t(2740, 3110, 'fixo 734', 6, 'B', AZUL, 'c'); P.t(3310, 3110, 'correr 722', 6, 'B', AZUL, 'c')
    P.l((3500, 3290), (2760, 3290), AZUL, .6); P.l((2760, 3290), (2830, 3320), AZUL, .6); P.l((2760, 3290), (2830, 3260), AZUL, .6)
    P.t(3080, 2650, 'BOX', 8, 'B', PRETO, 'c')
    P.cota([2246, 3666], 2170, sz=7.2, ref=2309); P.cota([2309, 3204], 3790, hor=False, sz=7.2, ref=3666)


def prancha(F, num='07'):
    F.nova(num, 'Quadro de esquadrias: janelas, portas e box', 'Larguras das janelas pelo scan de 02/09/2026 e alturas medidas pelo cliente em 12/09/2026.', 'escala 1:50 · box 1:30', 'vistas de dentro do ambiente · medidas de vão, para orçamento', RP)
    F.faixa(('J', 'B'))
    for j, x in zip(JANELAS, (32, 92, 162, 32, 92, 150)):
        janela(F, x, 205 if j[0] in ('J01', 'J02', 'J03') else 132, j)
    portas(F, (28, 57, 81, 109), 53); box_vista(F, 164, 53)
    F.par(25, 34, 'Linhas tracejadas: folha maxim-ar, articulada no topo. Sem tracejado: vidro fixo. Na J06 a divisão superior não aparece nas fotos.', 178, 6.6)
    y = F.tab(XR, 256, 'JANELAS EXISTENTES (vão, largura × altura)', ['ID', 'Ambiente', 'Medida mm', 'Caixilho preto existente'], [
        [j[0], AMB_J[j[0]], '%d × %d' % (round(j[6] * 1000), round(j[7] * 1000)),
         {'J02': '3 maxim-ar em cima, 3 fixos embaixo', 'J06': 'quase piso a teto; travessa e 2 vidros embaixo'}.get(j[0], '2 maxim-ar em cima, 2 fixos embaixo')] for j in JANELAS], [16, 40, 34, 94], sz=7.2)
    y = F.tab(XR, y, 'BOX DO BANHEIRO', ['ID', 'Definição', 'Medida mm'], [
        ['VB', 'vidro fixo do lado da bancada e folha de correr; ferragens em níquel escovado', '1420 × 2100'],
        ['', 'painel fixo e folha, com 44 mm de sobreposição', '734 e 722'],
        ['', 'profundidade do box, com a parede de 15 cm dividida em 25 + 25', '895'],
        ['', 'espessura do vidro e perfis', 'com a vidraçaria']], [16, 122, 46], sz=7.2)
    y = F.tab(XR, y, 'PORTAS', ['ID', 'Definição', 'Vão mm'], [
        ['P01', 'entrada, existente', '1000 × 2290'],
        ['P02', 'folha 694 × 2088 × 40, visor Ø 400 com vidro aramado, Suvinil Estrela Intensa R671; abre para dentro, sentido horário', '700 × 2100'],
        ['P03', 'de abrir, para o Quarto 1', '900 × 2100'],
        ['P04', 'camarão de 3 folhas de ~680, serralheria preta e vidro aramado, trilho superior', '2040 × a medir']], [16, 122, 46], sz=7.2)
    y = F.nota(XR, y, 'Folha do box contra a bancada.', 'A folha corre por fora do painel fixo, e a bancada começa a 4 mm dele. Do jeito que está, a folha para na bancada e a passagem fica em ~300 mm, em vez de ~680. Recuar a ponta da bancada em ~30 mm resolve. Definir antes de fabricar.', LR, 7.2, DEM)
    F.nota(XR, y, 'Persianas.', 'J01 a J05 têm ponto de 127 V previsto; J06 é opcional. As alavancas do maxim-ar avançam para dentro: prever folga.', LR, 7.2)
    F.t(228, 66, 'BOX, PLANTA 1:30', 7.6, 'B'); box_planta(F, 228, 24, 30)
    return F
