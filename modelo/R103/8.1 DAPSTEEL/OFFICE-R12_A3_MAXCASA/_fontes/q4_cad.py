# -*- coding: utf-8 -*-
"""Executivo do Quarto 2 (antiga cozinha + MaxQuintal) · Q4-R07 · caderno A3 no padrão do executivo de
iluminação IL-R07 (selo MAXCASA, um layout por prancha, cadcraft-cli headless).

Uso: /usr/bin/python3 q4_cad.py <pasta_saida>
- model space em mm reais, origem COMPAT-PB R00;
- geometria do Quarto 2 = mestre Kitchen Q4 R06 (base_Q4_R06.dxf, inserido explodido);
- iluminação = IL-R07 (design.py/draw.py, cópia sem alteração);
- pontos elétricos, comandos, circuitos e AC = ELI-R01 (eli_r01_dados.py, cópia sem alteração).
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cad
from cad import *
import design as D
import draw as DR
import eli_r01_dados as E

DATA = '02/12/2026'
REV = 'R12'
OBRA = 'MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor'
END = 'Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP'
CLIENTE = 'Giovany Belo do Nascimento'
PROJ = 'Projeto de interiores · Quarto 2 / escritório · Q4-R12'
CODES = ['Q4-01', 'Q4-02', 'Q4-03', 'Q4-04', 'Q4-05', 'Q4-06', 'Q4-07', 'Q4-08', 'Q4-09']
NF = len(CODES)
BASE = os.path.join(HERE, 'base_Q4_R11.dxf')
FORRO06 = os.path.join(HERE, 'forro_R06_Q4-09.dxf')   # prancha Q4-08B da R06 (prep_forro_r06.py)
OX = 40000          # deslocamento da Q4-09 no model space (fora das outras janelas)
YP = 5065          # R12 (decisão 02/12): porta rente à face norte do pilar do banheiro, até a parede oeste (antiga geladeira)
YGIRO = YP + 680   # giro da 1ª folha / pacote no hall (3 folhas de 0,68)
YB = 4790          # fim da bancada / nichos (folga de 55 mm para a folha e o batente)
ZNL = 1950         # R11: topo dos nichos de livros leste (AC-Q4 acima, +2,08)
ACQ4 = (1900, 2140, 2400, 3200)   # R11 / ELI-R03: AC-Q4 na parede do banheiro, sopra p/ oeste
# ELI-R01 ajustado à porta no alinhamento (interface Electrical): pontos que caíam fora do cômodo
for _p in E.PONTOS:
    if _p['id'] == 'S1': _p['obs'] = 'R12: face oeste do pilar (x 2110, y 4960), lado do quarto, oposto ao pacote'
    if _p['id'] == 'DRV-L2': _p['y'] = 4700; _p['obs'] = 'R09: dentro do nicho, antes da porta'
    if _p['id'] in ('BT-4', 'BT-5'):
        _p['status'] = 'DESATIVAR'; _p['funcao'] = 'atrás do pacote da porta (R12); a TUE do rack vai junto com o CT-01 (Elétrica)'
    if _p['id'] == 'BT-3': _p['funcao'] = 'no alinhamento da porta, atrás do pacote: tampa cega'
E.PONTOS = [p for p in E.PONTOS if p['id'] != 'CT-01']   # R12: armário técnico sai do hall (giro da folha até y 5745)
for _a in E.AC:
    if _a['id'] == 'AC-Q4':
        _a.update(box=ACQ4, h=(2080, 2380), rota=[(2020, 2800), (1700, 2800)],
                  dreno='desce na própria parede até a prumada AT-B do banheiro (y 2729)')
E.TRONCO_AC = [(1700, 3116), (1700, 100), (1700, -450)]   # ELI-R03
DRENO_Q4 = [(2020, 2800), (2190, 2800), (2190, 2729), (2371, 2729)]   # ELI-R03: AC-Q4 → AT-B

# ---------------------------------------------------------------- camadas do mestre R06 (cor, espessura, tipo)
R06 = {
    'A-PAR-EXIST': (7, 0.35), 'A-ESQ': (4, 0.18), 'A-ABERTO': (8, 0.13),
    'Q4-PAR-NOVA': (8, 0.35), 'Q4-MARC': (30, 0.25), 'Q4-MOV': (8, 0.18), 'Q4-TORRE': (6, 0.3), 'Q4-VENT': (4, 0.13),
    'Q4-OCULTO': (8, 0.13, 'Dashed'), 'Q4-TXT': (7, 0.18), 'Q4-COTA': (8, 0.13), 'Q4-ELEV': (7, 0.25), 'Q4-ELEV-AUX': (8, 0.13, 'Dashed'),
    'Q4-CORTE': (1, 0.35), 'Q4-SECAO': (7, 0.3),
    'Q4-ILUM': (30, 0.25), 'Q4-ILUM-LED': (30, 0.5), 'Q4-CMD': (6, 0.18, 'Dashed'), 'Q4-TXT-ILUM': (30, 0.18),
    'Q4-ELE': (1, 0.18), 'Q4-TXT-ELE': (1, 0.18), 'Q4-AC': (4, 0.25), 'Q4-AC-LINHA': (4, 0.18, 'Dashed'),
    'Q4-FORRO-CONTORNO': (30, 0.35), 'Q4-FORRO-F1': (30, 0.18), 'Q4-FORRO-F2': (30, 0.18), 'Q4-FORRO-TXT': (7, 0.18),
    'Q4-FORRO-DEGRAU': (30, 0.25, 'Dashed'),
}
for p in ('ALT-A-', 'ALT-B-'):
    for n in ('Q4-PORTA-A', 'Q4-PORTA-B', 'Q4-VIDRO', 'Q4-PA-ELEV', 'Q4-PB-ELEV', 'Q4-TXT-PA', 'Q4-TXT-PB', 'Q4-OCULTO',
              'Q4-COTA', 'Q4-ELEV-AUX', 'A-ABERTO'):
        R06[p + n] = (5 if 'PORTA' in n else (151 if 'VIDRO' in n else 8), 0.25 if 'PORTA' in n else 0.13,
                      'Dashed' if ('OCULTO' in n or 'AUX' in n) else 'Continuous')

def camadas():
    for n, v in R06.items():
        layer(n, v[0], v[1], v[2] if len(v) > 2 else 'Continuous')
    layer('X-ELE', 1, 0.2); layer('X-ELE-TXT', 7, 0.13); layer('X-AC', 4, 0.3); layer('X-AC-ROTA', 4, 0.18, 'Dashed')
    layer('X-PAR-TXT', 7, 0.18); layer('X-PORTA', 5, 0.3); layer('X-PORTA-TXT', 5, 0.18); layer('X-PORTA-OC', 5, 0.13, 'Dashed'); layer('X-ARM', 8, 0.25); layer('X-REDE', 5, 0.2); layer('X-HID', 5, 0.25); layer('COTA', 8, 0.13)

ALTA = [n for n in R06 if n.startswith('ALT-A-')]
ALTB = [n for n in R06 if n.startswith('ALT-B-')]
PLANTA_BASE = ['A-PAR-EXIST', 'A-ESQ', 'A-ABERTO', 'Q4-PAR-NOVA', 'X-PAR-TXT', 'X-PORTA', 'X-PORTA-OC', 'X-ARM']
MARC = ['Q4-MARC', 'Q4-MOV', 'Q4-TORRE', 'Q4-VENT']

# ---------------------------------------------------------------- pontos ELI-R01 do Quarto 2 (desenhados no model)
def rgb_hex(h):
    h = h.lstrip('#'); return '%d,%d,%d' % (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def no_q2(p):
    return p['amb'] in ('Q2',) or (p['amb'] == 'HALL' and -50 < p['x'] < 2300 and p['y'] < 6000)

PTS = [p for p in E.PONTOS if no_q2(p) and p['cat'] in ('TOM', 'TUE', 'REDE', 'MOT')]

def eletrica_model():
    for p in PTS:
        x, y = p['x'], p['y']
        cor = rgb_hex(E.STATUS[p['status']]['cor'])
        lay = 'X-REDE' if p['cat'] == 'REDE' else 'X-ELE'
        if p['cat'] == 'REDE':
            pl([(x - 55, y - 45), (x + 55, y - 45), (x, y + 55)], lay, True, color=cor)
        elif p['cat'] == 'MOT':
            pl([(x - 60, y), (x, y + 60), (x + 60, y), (x, y - 60)], lay, True, color=cor)
        else:
            rect(x - 50, y - 50, x + 50, y + 50, lay, color=cor)
            line((x - 50, y - 50), (x + 50, y + 50), lay, color=cor)
            if p['cat'] == 'TUE':
                rect(x - 30, y - 30, x + 30, y + 30, lay, color=cor)
        dx = 80 if x < 1100 else -80
        yy = y + 20 + {'MP06': 130, 'DRV-L2': -40, 'BT-2': -110}.get(p['id'], 0)
        txt((x + dx, yy), '%s +%s' % (p['id'], br(p['h'] / 1000)), 50, 'X-ELE-TXT', just='BL' if dx > 0 else 'BR', color=cor, bold=True)
    # AC-Q4 (ELI-R01)
    ac = next(a for a in E.AC if a['id'] == 'AC-Q4')
    x0, x1, y0, y1 = ac['box']
    rect(x0, y0, x1, y1, 'X-AC'); line((x0, y0), (x1, y1), 'X-AC'); line((x0, y1), (x1, y0), 'X-AC')
    txt((1840, 2420), 'AC-Q4 %s BTU' % ac['btu'], 45, 'X-AC', just='BL', bold=True, rot=90)
    txt((1775, 2420), '+%s a +%s · %s' % (br(ac['h'][0] / 1000), br(ac['h'][1] / 1000), ac['circ']), 40, 'X-AC', just='BL', rot=90)
    pl(DRENO_Q4, 'X-AC-ROTA', False)
    pl(ac['rota'], 'X-AC-ROTA', False)
    pl(E.TRONCO_AC, 'X-AC-ROTA', False)
    txt((1740, 600), 'tronco frigorígeno no forro → J06 / condensadora', 42, 'X-AC', just='BL', rot=90)
    # dreno e pontos hidráulicos tamponados (Estudo 04)
    for pid, x, y, t in [('HB-01', 381, 4703, 'HB-01: AF/AQ e esgoto tampar'),
                         ('NE-08', 560, 4250, 'NE-08: tampar'), ('GÁS', 560, 3080, 'gás do cooktop: tampão'),
                         ('HB-08', 1700, 700, 'HB-08 máquina: tampar'), ('HB-07', 1918, 1136, 'HB-07 ralo: vedar')]:
        circ((x, y), 45, 'X-HID'); line((x - 65, y - 65), (x + 65, y + 65), 'X-HID')
        txt((x + 80, y - (300 if pid == 'HB-01' else 90)), t, 40, 'X-HID', just='BL')

def porta_planta():
    """R12: porta camarão rente à face norte do pilar (y 5065), 3 folhas de 0,68, pacote na ombreira OESTE dobrando para o hall."""
    for a, b in [(100, 780), (780, 1460), (1460, 2140)]:
        rect(a, YP - 40, b, YP, 'X-PORTA')
    line((100, YP - 20), (2140, YP - 20), 'X-PORTA-OC')
    L = 680; ang = math.radians(50); dx = L * math.cos(ang); dy = L * math.sin(ang)
    pl([(100, YP), (100 + dx, YP + dy), (100 + 2 * dx, YP), (100 + 3 * dx, YP + dy)], 'X-PORTA-OC', False)
    for k in range(3):
        rect(100 + 40 * k, YP, 100 + 40 * (k + 1), YP + 680, 'X-PORTA-OC')
    pl([(100 + L, YP), (100, YP + L)], 'X-PORTA-OC', False, bulges=[0.41421356, 0])   # giro da 1ª folha (R 0,68)
    circ((120, YP - 20), 25, 'X-PORTA')
    txt((140, YGIRO + 30), 'giro até y %d' % YGIRO, 36, 'X-PORTA-TXT', just='BL')
    rect(2140, 4845, 2240, YP, 'A-PAR-EXIST')                    # pilar do banheiro (face norte = alinhamento da porta)
    txt((2270, 4930), 'pilar', 40, 'X-PAR-TXT', just='BL')
    for i, (t, h, bd) in enumerate([('PORTA CAMARÃO · 3 folhas ~0,68', 48, True), ('serralheria preta + vidro aramado', 45, False),
                                    ('abre da esq. p/ a dir. (vista do hall)', 45, False), ('pacote no hall, junto à parede oeste', 45, False)]):
        txt((960, 5860 - 80 * i), t, h, 'X-PORTA-TXT', just='BL', bold=bd)

def ajustes_r09():
    """Redesenha nas camadas do R06 o que o alinhamento novo da porta encurtou."""
    # planta
    rect(100, 2300, 700, YB, 'Q4-MARC')
    rect(100, 2300, 380, YB, 'Q4-OCULTO')                 # nichos suspensos (projeção)
    rect(1890, 2300, 2140, 4550, 'Q4-OCULTO')             # nichos atrás terminam antes do S1
    line((380, 2320), (380, YB - 20), 'Q4-ILUM-LED')       # fita Q4-L2
    x0, x1, y0, y1 = ACQ4                                  # AC-Q4 (R11: parede do banheiro)
    rect(x0, y0, x1, y1, 'Q4-AC'); line((x0, y0), (x1, y1), 'Q4-AC')
    circ((2085, 4960), 45, 'Q4-CMD')                          # R12: S1 no pilar, lado do quarto
    txt((1500, 4880), 'S1 a b c  +1,10', 70, 'Q4-TXT-ILUM', just='BL')
    pl([(2085, 4960), (1420, 4615)], 'Q4-CMD', False, bulges=[0.3, 0])
    pl([(2085, 4960), (1420, 2010)], 'Q4-CMD', False, bulges=[-0.12, 0])
    txt((470, 2600), 'BANCADA 0,60 x %s - tampo +0,75' % br((YB - 2300) / 1000), 70, 'Q4-TXT', just='BL', rot=90)
    # elevação oeste (x = 9000 + y; z = 5600 + h)
    A = lambda y, h: (9000 + y, 5600 + h)
    rect(*A(2300, 710), *A(YB, 750), 'Q4-MARC')
    rect(*A(YB - 60, 0), *A(YB, 710), 'Q4-MARC')
    w = (YB - 2300) / 3
    for k in range(3):
        a, b = 2300 + 15 + k * w, 2300 + (k + 1) * w - 15
        rect(*A(a, 1250), *A(b, 2250), 'Q4-MARC'); line(A(a, 1580), A(b, 1580), 'Q4-MARC')
        line(A(a, 1920), A(b, 1920), 'Q4-MARC')          # R11: 3º vão volta a +2,25 (AC saiu da parede oeste)
    line(A(YP, 0), A(YP, 2460), 'Q4-ELEV'); txt(A(YP + 40, 1200), 'porta camarão (alinhamento)', 45, 'Q4-TXT', just='BL', rot=90)
    # corte transversal (z = 2580 + h): nicho de livros leste até +1,95 e AC-Q4 em vista na parede do banheiro
    T = lambda x, h: (10600 + x, 2580 + h)
    rect(*T(1890, 1000), *T(2140, ZNL), 'Q4-MARC')
    rect(*T(1900, 2080), *T(2140, 2380), 'Q4-AC'); txt(T(1860, 2230), 'AC-Q4 (vista)', 45, 'Q4-TXT-ELE', just='MR')
    line(A(2320, 1240), A(YB - 20, 1240), 'Q4-ILUM-LED')
    dim(A(2300, 0), A(YB, 0), A(3400, 450), 'Q4-COTA', 'D25')

def cotas_planta():
    dst = 'D25'
    chain([(100, -260), (700, -260), (2140, -260)], -430, 'COTA', dst, True)
    chain([(-260, y) for y in (100, 1530, 1700, 2300, YB, YP)], -430, 'COTA', dst, False)
    chain([(2400, y) for y in (100, 910, 2184, 2284, YP)], 2620, 'COTA', dst, False)
    chain([(-650, y) for y in (100, YP)], -820, 'COTA', dst, False)

# ---------------------------------------------------------------- folha: moldura + selo MAXCASA (padrão IL-R07)
def moldura(code, titulo, sub, escala):
    rect(20, 10, 410, 287, 'PAPEL-GROSSO')
    rect(10, 5, 415, 292, 'PAPEL-FINO')
    txt((25, 282), titulo, 4.2, 'PAPEL-GROSSO', just='TL', bold=True)
    txt((25, 276.5), sub, 1.8, 'PAPEL-FINO', just='TL')
    selo(code, titulo, escala)

def selo(code, titulo, escala):
    x0, x1, y0 = 290, 410, 10
    yt = 76
    rect(x0, y0, x1, yt, 'PAPEL-GROSSO')
    fillrect(x0, yt - 11, x1, yt, 'PAPEL-COR', '18,18,18')
    txt((x0 + 4, yt - 5.5), 'MAXCASA', 6.0, 'PAPEL-GROSSO', just='ML', color='255,255,255', bold=True)
    txt((x1 - 3, yt - 5.5), 'PLANTA FINAL · 01/12', 1.9, 'PAPEL', just='MR', color='250,200,60', bold=True)
    y = yt - 11
    for k, v in [('OBRA', OBRA), ('ENDEREÇO', END), ('CLIENTE', CLIENTE), ('PROJETO', PROJ), ('CONTEÚDO', titulo)]:
        line((x0, y), (x1, y), 'PAPEL-FINO')
        txt((x0 + 2, y - 1.4), k, 1.35, 'PAPEL-FINO', just='TL', color='120,120,120')
        mt((x0 + 2, y - 3.4), v, 1.75, x1 - x0 - 4, 'PAPEL', just='TL', bold=(k == 'CONTEÚDO'))
        y -= 7.4 if k != 'CONTEÚDO' else 8.6
    line((x0, y), (x1, y), 'PAPEL-FINO')
    cols = [(x0, 'PRANCHA', '%s  (%d/%d)' % (code, CODES.index(code) + 1, NF)), (x0 + 36, 'ESCALA', escala),
            (x0 + 66, 'DATA', DATA), (x0 + 92, 'REVISÃO', REV)]
    for i, (xx, k, v) in enumerate(cols):
        if i:
            line((xx, y), (xx, y0), 'PAPEL-FINO')
        txt((xx + 2, y - 1.4), k, 1.35, 'PAPEL-FINO', just='TL', color='120,120,120')
        txt((xx + 2, y - 4.2), v, 2.2 if i == 0 else 1.9, 'PAPEL', just='TL', bold=True)
    txt((x0 + 2, y0 + 2.2), 'Cotas em mm · conferir em obra · pontos EB/HB ±10 cm · sem ART', 1.3, 'PAPEL-FINO', just='BL')
    yr = yt + 1.5
    revs = [('R12', '02/12', 'Porta em y 5065, rente ao pilar, pacote oeste (3 folhas); CT-01 sai do hall; S1 no pilar; BT-3/4/5 desativadas.'),
            ('R11', '02/12', 'AC-Q4 na parede do banheiro (ELI-R03); nichos de livros leste até +1,95; 3º vão oeste volta a +2,25.'),
            ('R10', '02/12', 'Planta final (pacote oeste, CT-01 recuado) · 02/12: + Q4-09 forro no contorno R06; piso Protécnica Linho.'),
            ('R09', '01/12', 'Porta camarão no alinhamento da parede do banheiro (y 4845); bancada, nichos, fita, S1 e AC compatibilizados.'),
            ('R08', '01/12', 'Porta camarão adotada na entrada pelo hall; alternativa B retirada; parede nova indicada.'),
            ]
    for r, d, t in reversed(revs):
        txt((x0 + 1, yr), r, 1.4, 'PAPEL', just='BL', bold=True)
        txt((x0 + 9, yr), d, 1.4, 'PAPEL-FINO', just='BL')
        txt((x0 + 19, yr), t, 1.3, 'PAPEL-FINO', just='BL')
        yr += 3.2
    txt((x0 + 1, yr + 0.4), 'REVISÕES', 1.4, 'PAPEL', just='BL', bold=True)
    line((x0, yr - 0.6), (x1, yr - 0.6), 'PAPEL-FINO')

def vp_(x0, y0, x1, y1, center, esc, allow):
    return vp(x0, y0, x1, y1, list(center), esc, allow)

PLAN_C = (1000, 2930)          # centro da planta do Quarto 2
def planta_vp(allow, x1=168):
    return vp_(24, 14, x1, 272, PLAN_C, '1:25', allow)

# ---------------------------------------------------------------- pranchas
def q01():
    moldura('Q4-01', 'PLANTA DE LAYOUT, MARCENARIA E COTAS',
            'Antiga cozinha + MaxQuintal = um ambiente (2,04 × 4,97 até a porta, rente ao pilar). Parede nova fecha o vão para o quarto; NE-06 não executada. Base COMPAT-PB R00.', '1:25')
    viewports([planta_vp(PLANTA_BASE + MARC + ALTA + ['X-PORTA-TXT', 'Q4-OCULTO', 'Q4-TXT', 'Q4-COTA', 'Q4-CORTE', 'COTA'])])
    y = quadro(176, 272, 'MARCENARIA E MOBILIÁRIO', ['Item', 'Medidas', 'Notas'], [
        ['Bancada', '0,60 × 2,49 · tampo +0,75', 'da torre do AT-A até y 4790 (0,27 antes da porta)'],
        ['Nichos suspensos', '0,28 · 3 vãos ~0,83 · +1,25 a +2,25', 'R11: os 3 vãos até +2,25 (AC saiu da parede oeste)'],
        ['Nichos de livros (leste)', '0,25 · +1,00 a +1,95 · y 2300–4550', 'parede do banheiro; R11: topo +1,95 em toda a extensão (AC-Q4 acima, y 2400–3200)'],
        ['Torre técnica AT-A', '0,60 × 0,60 · piso ao forro +2,32', 'canto R 0,42; venezianas baixa e alta; porta de manutenção'],
        ['Sofá-cama casal', '2,00 × 0,90 · aberto 1,40', 'sob a J06; cama no comprimento do sofá'],
        ['Nicho de livros', '+1,10', 'parede nova, ao lado do sofá'],
        ['Armário do hall (CT-01)', '—', 'R12: sai do hall: o giro da 1ª folha e o pacote ocupam até y 5745. Rack e nobreak: novo lugar pela Elétrica'],
    ], [26, 34, 50], h=1.45)
    y = quadro(176, y - 2, 'PAREDES E PISO', ['Item', 'Especificação'], [
        ['Parede nova', 'drywall acústico, fecha o vão y 910–2184 da base'],
        ['NE-06', 'parede closet/cozinha: não executar'],
        ['Piso', 'monolítico Protécnica, cor Linho, contínuo com o hall e o living (decisão 02/12)'],
        ['Porta do hall', 'camarão 3 folhas em y 5065, rente ao pilar; abre da esq. p/ a dir. (vista do hall); pacote na ombreira oeste · Q4-07'],
    ], [26, 84], h=1.45)
    nota(176, y - 2, 'Atenção', 'O aquecedor a gás AT-A fica dentro de um dormitório. A NBR 13103 exige aparelho de câmara estanque ou ventilação '
         'direta para o exterior; as venezianas da torre voltadas para o quarto não bastam. Validar com o instalador e o condomínio antes de fabricar a torre.', 110, h=1.5)

def q02():
    moldura('Q4-02', 'ILUMINAÇÃO E COMANDOS',
            'Pontos da IL-R07 (Lighting) sem alteração: 10 embutidos Stella STH8915PTO em duas linhas. Comandos da ELI-R01: Quarto 2 sem dimmer.', '1:25')
    viewports([planta_vp(PLANTA_BASE + ['Q4-MARC', 'Q4-TORRE', 'Q4-ILUM', 'Q4-ILUM-LED', 'Q4-CMD', 'Q4-TXT-ILUM'])])
    lin = []
    for r in DR.RES:
        if r['circ'] in ('K1D', 'K2D'):
            s = next(s_ for s_ in D.SPOTS if s_[0] == r['id'])
            lin.append([r['id'], r['circ'], r['func'], '%d · %d' % (r['src'][0], r['src'][1]), '+%s' % br((r['src'][2] + D.EMB) / 1000), '%d°' % D.inclinacao(s), '%d' % r['lux']])
    y = quadro(176, 272, 'LOCAÇÃO DOS SPOTS (x · y em mm, origem COMPAT-PB)', ['ID', 'Circ.', 'Mira', 'x · y', 'Forro', 'Incl.', 'lx'], lin, [8, 9, 40, 20, 10, 8, 8], h=1.35)
    cm = [list(c) for c in E.COMANDOS if c[0] in ('S1', 'S2')]
    y = quadro(176, y - 1, 'COMANDOS (ELI-R01) · Pial Plus+ · neutro na caixa', ['', 'Onde', 'Caixa', 'Alt.', 'Função'], cm, [8, 24, 14, 9, 48], h=1.35)
    y = quadro(176, y - 1, 'ESPECIFICAÇÃO', ['Item', 'Especificação'], [
        ['Embutido', 'Stella Spot Square MR16 STH8915PTO, preto, recuado e direcionável'],
        ['Lâmpada', 'GU10 LED 36° 2700K · IRC 90 nos 6 focos K1D; econômica nos 4 K2D'],
        ['Q4-L2', 'fita LED 2700K sob os nichos suspensos (+1,25); driver no topo do nicho (DRV-L2)'],
        ['Circuito', 'C03 · 127 V · 10 A · 1,5 mm² · ~100 W · DR'],
        ['Alimentação', 'EB-02 (K1D + Q4-L2) e EB-01 (K2D), caixas da base acima dos forros +2,46 / +2,32'],
    ], [20, 87], h=1.35)
    nota(176, y - 1, 'Notas', 'K4a fica a 12 cm da torre do AT-A: conferir recorte e acesso à porta de manutenção. Sem dimmer: as lâmpadas não precisam ser dimerizáveis.', 107, h=1.4)

def q03():
    moldura('Q4-03', 'ELÉTRICA, DADOS E AR-CONDICIONADO',
            'Pontos da ELI-R01 (2.4 Electrical) com o destino de cada caixa existente: manter, reaproveitar, desativar ou novo. AC-Q4 da ELI-R03: parede do banheiro, sopra p/ oeste.', '1:25')
    viewports([planta_vp(PLANTA_BASE + ['Q4-MARC', 'Q4-TORRE', 'X-ELE', 'X-ELE-TXT', 'X-AC', 'X-AC-ROTA', 'X-REDE', 'X-HID'])])
    lin = [[p['id'], p['cat'], E.STATUS[p['status']] and p['status'], '+%s' % br(p['h'] / 1000), p['funcao'], p['circ']] for p in PTS]
    y = quadro(176, 272, 'PONTOS DO QUARTO 2 E DO ARMÁRIO DO HALL (ELI-R01)', ['ID', 'Tipo', 'Destino', 'Alt.', 'Função', 'Circ.'], lin, [11, 9, 18, 9, 52, 8], h=1.25, rowh=3.0)
    ac = next(a for a in E.AC if a['id'] == 'AC-Q4')
    circs = [list(c) for c in E.CIRCUITOS if c[0] in ('C03', 'C07', 'C10', 'C11', ac['circ'])]
    y = quadro(176, y - 1, 'CIRCUITOS', ['', 'Descrição', 'V', 'A', 'mm²', 'Carga', 'Prot.'], circs, [8, 55, 7, 6, 7, 11, 8], h=1.25, rowh=3.0)
    nota(176, y - 1, 'Ar-condicionado AC-Q4 (R11 · ELI-R03)', 'Hi-wall %s BTU na parede do banheiro (x 1900–2140, y 2400–3200), +%s a +%s, soprando para oeste, sobre os nichos de livros (topo +1,95). Dreno: %s. '
         'Linhas sobem direto ao forro F1 e seguem ao tronco em x 1700, junto à J06; condensadora a definir com o condomínio. '
         'Tomadas da antiga bancada (T08, T09, BT-1, BT-2) ficam se a caixa estiver até +1,15; acima disso descem a +0,95.' % (ac['btu'], br(ac['h'][0] / 1000), br(ac['h'][1] / 1000), ac['dreno']), 107, h=1.35)

FORRO_C = (31150, 10380)
def q04():
    moldura('Q4-04', 'FORRO DE GESSO · PLANTA E CORTE',
            'F1 +2,46 (bancada, y 2184–5065; segue no hall pelo contorno original) e F2 +2,32 (MaxQuintal, y 100–2184); degrau de 140 mm em y 2184; contorno do piso original (R700) — cotas e corte B–B na Q4-09.', '1:25 · 1:50')
    viewports([planta_vp(PLANTA_BASE + ['Q4-TORRE', 'Q4-FORRO-CONTORNO', 'Q4-FORRO-F1', 'Q4-FORRO-F2', 'Q4-FORRO-TXT', 'Q4-FORRO-DEGRAU', 'Q4-ILUM']),
               vp_(176, 150, 286, 272, FORRO_C, '1:50', ['Q4-SECAO', 'Q4-FORRO-F1', 'Q4-FORRO-F2', 'Q4-FORRO-TXT', 'Q4-FORRO-DEGRAU', 'Q4-ELEV', 'Q4-ELEV-AUX'])])
    nota(176, 146, 'Corte longitudinal do forro (1:50)', 'Laje +2,62 · F1 +2,46 · F2 +2,32 · piso acabado +0,02. Os spots aparecem só como referência de recorte; '
         'locação na Q4-02. Conferir vigas, dutos e alçapões de inspeção (EB-01 pelo furo do K4a; EB-02 pelo K2a) antes da montagem.', 107, h=1.4)

ELEV_C = (11700, 7000)
def q05():
    moldura('Q4-05', 'ELEVAÇÃO OESTE · BANCADA, NICHOS E TORRE DO AQUECEDOR',
            'Vista de leste. Nichos suspensos sobre a bancada (3 vãos até +2,25; o AC-Q4 foi para a parede do banheiro na R11); fita Q4-L2 sob os nichos; torre AT-A do piso ao forro.', '1:25')
    allow = ['Q4-ELEV', 'Q4-ELEV-AUX', 'Q4-MARC', 'Q4-MOV', 'Q4-TORRE', 'Q4-VENT', 'Q4-OCULTO', 'Q4-TXT', 'Q4-COTA', 'Q4-AC', 'Q4-ELE', 'Q4-TXT-ELE', 'Q4-ILUM-LED', 'Q4-TXT-ILUM']
    viewports([vp_(24, 150, 286, 272, ELEV_C, '1:25', allow),
               vp_(24, 14, 84, 140, (16215, 6900), '1:25', allow)])
    nota(92, 140, 'Torre técnica (1:25, à esquerda)', 'Gabinete 0,60 × 0,60 do piso ao forro F2 (+2,32), canto arredondado R 0,42 voltado para o quarto. Veneziana baixa (+0,10 a +0,55, entrada) '
         'e alta (+1,90 a +2,26, saída); porta de manutenção entre as duas. Respeitar os afastamentos do manual do aquecedor; tomada T-AQ dentro da torre.', 160, h=1.45)
    nota(92, 105, 'Bancada e nichos', 'Tampo +0,75, 0,60 de profundidade. Nichos 0,28 em 3 vãos iguais (+1,25 a +2,25). O AC-Q4 saiu desta parede na R11 (ELI-R03). '
         'Tomadas da bancada a +0,95 (ou caixas existentes até +1,15). Fixação e espessuras a definir com o marceneiro.', 160, h=1.45)

def q06():
    moldura('Q4-06', 'CORTES · TRANSVERSAL E LONGITUDINAL',
            'Corte transversal pela bancada (2,04 entre paredes) e corte longitudinal com os dois forros e a posição dos spots.', '1:25')
    allow = ['Q4-CORTE', 'Q4-SECAO', 'Q4-ELEV', 'Q4-ELEV-AUX', 'Q4-MARC', 'Q4-TXT', 'Q4-COTA', 'Q4-ILUM', 'Q4-TXT-ILUM', 'Q4-AC', 'Q4-TXT-ELE', 'Q4-FORRO-F1', 'Q4-FORRO-F2', 'Q4-FORRO-TXT', 'Q4-FORRO-DEGRAU']
    viewports([vp_(24, 140, 130, 272, (11790, 3870), '1:25', allow),
               vp_(24, 14, 286, 134, (11700, -2175), '1:25', allow)])
    nota(136, 270, 'Leitura', 'Transversal: laje +2,62, forro F1 +2,46, bancada +0,75, nichos dos dois lados (leste até +1,95, com o AC-Q4 acima, +2,08 a +2,38). Longitudinal: F2 +2,32 no MaxQuintal e F1 +2,46 na bancada, '
         'degrau de 140 mm sobre a torre AT-A; pares de spots K1–K5 conforme IL-R07.', 150, h=1.5)

def q_porta(code, nome, plan_c, elev_c, alt, texto):
    moldura(code, nome, texto, '1:25')
    allow = PLANTA_BASE + ['Q4-MARC'] + alt
    viewports([vp_(24, 196, 176, 272, plan_c, '1:25', allow),
               vp_(24, 14, 200, 190, elev_c, '1:25', alt)])

def q07():
    q_porta('Q4-07', 'PORTA DO HALL · CAMARÃO 3 FOLHAS (ADOTADA)', (18500, 6500), (23850, 5750), ALTA,
            'Serralheria preta (perfil 50 mm) e vidro aramado 6–7 mm, travessa a +1,05. Abre da esquerda para a direita (vista do hall) e dobra para o hall junto à parede oeste. Sem trilho no piso.')
    nota(206, 186, 'Porta adotada (R12 · decisão 02/12)', 'Rente à face norte do pilar do banheiro (y 5065), do pilar até a parede oeste (antiga geladeira). Três folhas de ~0,68, passagem livre ~1,92, pacote aberto ~0,12 × 0,68 no hall, encostado na parede oeste. Trilho e carrinhos só no topo, presos na laje ou viga (não no forro); '
         'pivô inferior na ombreira oeste. A folha solta fecha junto à parede do banheiro (lado do S1). O giro da 1ª folha (R 0,68) vai até y 5745: o armário técnico CT-01 sai do hall. '
         'Peso estimado ~105 kg. Contra: folhas soltas embaixo vibram, dobradiças aparentes, veda pouco.', 80, h=1.45)

def q08():
    q_porta('Q4-08', 'PORTA DO HALL · ALTERNATIVA B · CORRER SOBRE A FOLHA FIXA', (18675, 2050), (23850, 2620), ALTB,
            'Serralheria preta (perfil 50 mm) e vidro aramado 6–7 mm, travessa a +1,05. A folha móvel corre da direita para a esquerda (vista do hall) e para sobre a fixa.')
    nota(206, 186, 'Alternativa B', 'Folha fixa ~1,05 encostada no pilar do banheiro e folha móvel ~1,04; passagem livre ~0,99. Trilho superior aparente na face do hall; '
         'guia inferior presa na folha fixa, sem trilho no piso. A favor: simples, leve, não invade o hall, veda melhor.', 80, h=1.45)

def q09():
    moldura('Q4-08', 'QUADROS · PONTOS DESATIVADOS, INTERFACES E PENDÊNCIAS', 'Resumo do que muda na antiga cozinha e do que precisa ser decidido antes da obra.', '—')
    y = quadro(25, 270, 'HIDRÁULICA E GÁS DA ANTIGA COZINHA', ['Ponto', 'Destino'], [
        ['HB-01 (cuba, base)', 'AF e AQ tamponados'],
        ['NE-08 (cuba, projeto)', 'não executar / tampar'],
        ['Gás do cooktop', 'tampão certificado; manter só a linha do AT-A'],
        ['HB-08 (máquina)', 'tampar'],
        ['HB-07 (ralo do terraço)', 'vedar sob o piso monolítico'],
        ['HB-01 esgoto', 'tamponado na R11: o dreno do AC-Q4 vai para a prumada AT-B do banheiro'],
        ['AT-A (aquecedor)', 'mantido na posição da base, dentro da torre técnica; chaminé até a J06 mantida'],
    ], [42, 88], h=1.45)
    y = quadro(25, y - 2, 'INTERFACES', ['Disciplina', 'O que este caderno usa'], [
        ['Iluminação', 'IL-R07 / caderno A3 MAXCASA (10 embutidos, K1D/K2D, Q4-L2)'],
        ['Elétrica', 'ELI-R01: comandos S1/S2 sem dimmer, pontos e circuitos C03/C07/C10/C11; AC-Q4 pela ELI-R03 (C14)'],
        ['Banheiro', 'parede leste do Quarto 2 = parede do banheiro (nichos atrás, tomadas T05/T06/T-NB/T-NU)'],
        ['Living / hall', 'porta camarão em y 5065 (rente ao pilar), pacote a oeste dobrando p/ o hall até y 5745; CT-01 sai do hall'],
    ], [24, 106], h=1.45)
    y = quadro(25, y - 2, 'COMPATIBILIZAÇÃO R09 A R12 · PORTA EM y 5065 · AC-Q4 NA PAREDE DO BANHEIRO', ['Item', 'Antes', 'R09 a R12', 'Interface'], [
        ['Porta camarão', 'R09–R11: y 4845', 'R12: y 5065, rente ao pilar; 3 folhas; pacote 0,12 × 0,68 na ombreira oeste, no hall (giro até y 5745)', 'Living / hall'],
        ['Bancada', 'até y 5065: cruzava a porta', 'termina em y 4790 (2,49 m); R12: porta 0,27 adiante', 'Marcenaria'],
        ['Nichos suspensos', 'até y 5065', '3 vãos de ~0,83 até y 4790; R11: os 3 até +2,25', 'Marcenaria'],
        ['AC-Q4', 'parede oeste, y 3990–4790 (R10)', 'R11: parede do banheiro, x 1900–2140, y 2400–3200, +2,08 a +2,38, sopra p/ oeste; dreno até a AT-B', 'Elétrica ELI-R03'],
        ['Nichos de livros leste', '+1,00 a +2,25', 'R11: topo +1,95 em toda a extensão (alinhado, AC acima)', 'Marcenaria'],
        ['S1', 'R09–R11: y 4700', 'R12: face oeste do pilar (x 2110, y 4960), +1,10, lado do quarto, oposto ao pacote', 'Elétrica / Iluminação'],
        ['DRV-L2', 'y 5000 (fora do cômodo)', 'topo do 3º nicho, y 4700, com tampa', 'Elétrica'],
        ['Fita Q4-L2', 'y 2320–5045', 'y 2320–4770 (~2,45 m)', 'Iluminação'],
        ['K1a / K1b (y 4615)', 'R09–R11: a 0,23 m da folha', 'R12: a 0,45 m da porta; trilho na laje/viga', 'Iluminação'],
        ['Forro F1 / contorno', 'segue no hall (R06)', 'forro contínuo; trilho fixado na laje/viga com reforço', 'Forro'],
        ['T05, BT-2, HB-01', 'junto ao fim da bancada', 'continuam no cômodo; conferir alturas em obra', 'Elétrica / Hidráulica'],
        ['CT-01 (armário)', 'R10–R11: y 5560–5867 (0,80 × 0,31)', 'R12: sai do hall (pacote e giro até y 5745); rack, switch e nobreak: novo lugar', 'Elétrica ELI-R03'],
        ['BT-3 / BT-4 / BT-5', 'parede oeste do hall', 'R12: as três ficam atrás do pacote (y 5084 / 5197 / 5623): desativar com tampa cega; TUE do rack vai com o CT-01', 'Elétrica ELI-R03'],
    ], [22, 30, 56, 22], h=1.3)
    pend = [['Gás', 'AT-A em dormitório: câmara estanque ou ventilação para fora (NBR 13103) — antes de tudo']]
    pend += [[a, b] for a, b in E.PENDENCIAS if any(k in b for k in ('AC-Q4', 'Quarto 2', 'T08', 'cozinha', 'condensadora'))]
    pend += [['Porta', 'camarão adotada (pacote a oeste): confirmar viga/laje para o trilho superior, ferragens, vidro aramado e pivô inferior'],
             ['CT-01', 'R12: definir com a Elétrica o novo lugar do rack, switch e nobreak (e da TUE)'],
             ['Marcenaria', 'medidas finais após demolição; materiais e fixações com o marceneiro'],
             ['Forro', 'levantar vigas e dutos; encontro do forro com a torre AT-A (116 mm da transição)']]
    quadro(165, 270, 'PENDÊNCIAS ANTES DE EXECUTAR', ['Tema', 'Pendência'], pend, [22, 118], h=1.45, rowh=4.2)

Q409_PLAN = (OX + 1450, 3060)
Q409_CORTE = (OX + 12010, 6895)
def forro_q409_model():
    """Q4-09: prancha Q4-08B da R06 (forro no contorno original) inserida em x + OX, com a porta da R12."""
    C('insert', name='*F06', file=FORRO06, at=[OX, 0])
    line((OX + 100, YP), (OX + 2140, YP), 'X-PORTA')
    txt((OX + 210, YP - 110), 'PORTA CAMARÃO R12 · y 5065 (rente ao pilar)', 60, 'X-PORTA-TXT', just='BL', bold=True)
    txt((OX + 210, YP + 60), 'hall · F1 +2460 segue no contorno original', 45, 'Q4-FORRO-TXT', just='BL')
    chain([(OX + 2240, y) for y in (100, 2184, YP, 5217, 5917)], OX + 2780, 'COTA', 'D25', False)
    xs = OX + 9000 + YP                                       # corte B–B: x = 9000 + y, piso em 5600
    line((xs, 5620), (xs, 8060), 'X-PORTA')
    txt((xs - 40, 6700), 'PORTA R12 (y 5065)', 55, 'X-PORTA-TXT', just='BR', rot=90)

def contorno_r06():
    from r12ents import load
    _, ents, _ = load(FORRO06)
    e = next(e for e in ents if e['L'] == 'Q4-FORRO-CONTORNO')
    return list(zip(e['xs'], e['ys']))

def q10():
    moldura('Q4-09', 'FORRO NO CONTORNO ORIGINAL · PLANTA COTADA E CORTE B–B',
            'Integração da prancha Q4-08B da R06: forro de gesso com o perímetro do antigo piso de porcelanato (11 vértices, curva R700 no hall). Porta da R12 (y 5065).', '1:25')
    allow = ['A-PAR-EXIST', 'A-ESQ', 'A-ABERTO', 'Q4-PAR-NOVA', 'Q4-FORRO-CONTORNO', 'Q4-FORRO-F1', 'Q4-FORRO-F2', 'Q4-FORRO-TXT',
             'Q4-FORRO-DEGRAU', 'Q4-OCULTO', 'Q4-TXT', 'Q4-COTA', 'Q4-CORTE', 'Q4-SECAO', 'X-PORTA', 'X-PORTA-TXT', 'COTA']
    viewports([vp_(24, 14, 158, 272, Q409_PLAN, '1:25', allow),
               vp_(164, 142, 408, 266, Q409_CORTE, '1:25', allow)])
    txt((166, 271.5), 'CORTE B–B · níveis do forro, degrau e porta (1:25)', 1.9, 'PAPEL', just='TL', bold=True)
    pts = contorno_r06()
    lin = [['V%d' % (i + 1), '%d' % round(x), '%d' % round(y)] for i, (x, y) in enumerate(pts)]
    y = quadro(164, 136, 'VÉRTICES DO CONTORNO (mm, origem COMPAT-PB)', ['', 'x', 'y'], lin, [10, 20, 20], h=1.35, rowh=3.1)
    y = nota(220, 136, 'Leitura', 'Mesmo perímetro da antiga área de porcelanato (Alternativo A, camada P-PORC), copiado na origem COMPAT-PB. '
             'Curva no hall R700 (Ø1400), tangente em (2140, 5217) e (1440, 5917). F1 +2460 sobre a bancada e o hall; F2 +2320 no MaxQuintal; '
             'degrau de 140 mm em y 2184. Laje de referência +2620; piso acabado +20.', 70, h=1.4)
    nota(220, y - 2, 'R12 (02/12)', 'A porta volta à face norte do pilar (y 5065), do pilar até a parede oeste; o forro F1 passa '
         'contínuo sobre a porta e o trilho fica preso na laje ou viga, com reforço. Spots: locação na Q4-02 (IL-R07). '
         'Piso do quarto e do hall: monolítico Protécnica Linho. Conferir o encontro do forro com a torre AT-A e o avanço no hall em obra.', 70, h=1.4)

def folhas():
    for c, f in zip(CODES, (q01, q02, q03, q04, q05, q06, q07, q09, q10)):
        sheet(c, f)

def main(out):
    cad.reset(); cad.SHEETS.clear()
    setup(); camadas()
    C('insert', name='*R06', file=BASE, at=[0, 0])
    eletrica_model(); cotas_planta(); porta_planta(); ajustes_r09(); forro_q409_model()
    # estudo da porta (Q4-07): giro da 1ª folha (R12: CT-01 saiu do hall), deslocados como a planta do estudo (x + 17300, y + 1245)
    pl([(17400 + 680, 6090), (17400, 6090 + 680)], 'ALT-A-Q4-OCULTO', False, bulges=[0.41421356, 0])
    txt((25560, 5200), 'parede oeste', 60, 'ALT-A-Q4-TXT-PA', just='BL', rot=90)
    txt((2330, 1050), 'PAREDE NOVA · drywall acústico (fecha o vão para o quarto)', 55, 'X-PAR-TXT', just='BL', rot=90)
    folhas(); build_sheets()
    C('layout.set', name='Model'); C('zoom', mode='extents')
    nome = 'MaxHaus81_Q4-R12_Quarto2_Caderno_A3_MAXCASA'
    dwg = os.path.join(out, nome + '.dwg')
    run(dwg)
    tmp = os.path.join(out, '_fontes', '_pdf')
    os.makedirs(tmp, exist_ok=True)
    n = exporta_pdf(dwg, CODES, os.path.join(out, nome + '.pdf'), tmp)
    print('folhas', n, 'comandos', len(cad.CMDS))

if __name__ == '__main__':
    main(sys.argv[1])
