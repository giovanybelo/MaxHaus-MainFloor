"""MaxHaus 81 · Banheiro do térreo · Executivo EB-R00 (01/12/2026) sobre a planta base (COMPAT-PB R00).

Gera MaxHaus81_Banheiro_Executivo_EB-R00.dxf (folhas A3 no modelo) e o PDF A3 vetorial em escala.
Coordenadas: as da COMPAT-PB / R100 em mm (x oeste→leste, y sul→norte). Piso pronto = ±0.

Fontes: COMPAT-PB R00 (CPB-04: geometria, pontos HB/EB da base ±10 cm), R100 (posições de louças e
metais, convertidas: x_cad = x_skp·1000 + 3927, y_cad = y_skp·1000 + 4630), memorial final 28/11,
executivo E5 (níveis, impermeabilização, alturas), porta P02 R07, Estudo 02 da cozinha (rota do duto).
"""
import math, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadsheet import Doc, View
from dxfmini import read_entities, bbox

O = Path(__file__).resolve().parent.parent
MAIN = O.parent.parent
CPB = MAIN / '3.1. Bath/2026-12-01_Compat_Planta_Base/MaxHaus81_MainFloor_COMPAT-PB_R00.dxf'
R07 = json.loads((MAIN / '3.1. Bath/2026-12-01_Porta_P02_R07/Especificacoes_R07.json').read_text())
REV, DATA = 'R02', '01/12/2026'
NOME = 'MaxHaus81_Banheiro_Executivo_EB-R02_FINAL'

# ------------------------------------------------------------------ geometria (mm)
XW, XE, YS, YN = 2240, 3672, 2284, 4845           # faces acabadas do banheiro
FORRO, LAJE = 2330, 2620
WALLS = [((2140, 2184), (2240, 5065)), ((2140, 2184), (3772, 2284)), ((2140, 4845), (3772, 5065)),
         ((3672, 2184), (3772, 3384)), ((3672, 4184), (3772, 5065))]
COMPL = ((3672, 3384), (3772, 3484))
VAO = (3484, 4184)
AT = ((2240, 2284), (2496, 3184))
BANC = ((2240, 3204), (2640, 4845))
CUBA = (2446, 4021, 150, 190)                    # centro, semi-eixo x, semi-eixo y
BICA_Y, COMANDO_Y, H_BICA = 4021, 4161, 1150
VASO = (3226, 4419, 175, 250)
CAIXA_VASO = ((3031, 4669), (3421, 4845))
TOALH = ((2949, 4750), (3499, 4845))
PAPEL = ((3592, 4590), (3672, 4740))
GLASS_Y = 3200
RALO_LIN = ((2546, 2384), (2636, 3104))
CHUV = (2907, 2749)
COM_CHUV = (2496, 2927)
HB = {'HB-03': (3255, 4419), 'HB-04': (2458, 3851), 'HB-05': (2657, 2857), 'HB-06': (2771, 3680)}
EB = {'EB-04': (2942, 3652), 'EB-05': (2464, 3862)}
R2 = (2771, 3680)                                  # grelha oculta 100 × 100 sobre a caixa sifonada da base (HB-06)
EX01 = (3056, 3534)
ZB = FORRO - 20                                    # face dos spots, recuada 20 mm (IL-R07)
B1 = [('B1a', (2956, 2744), 'IP65', 'box'), ('B1b', (2800, 3650), 'STH8915BR', 'frente da bancada sul'),
      ('B1c', (2800, 4400), 'STH8915BR', 'frente da bancada norte'), ('B1d', (3350, 4025), 'STH8915BR', 'bacia e porta P02')]
FITAS = [('F1', 2240), ('F2', 1340)]
FONTE_B2 = (2330, 4330)
ELE = [('EB-04', 'LUZ', (2942, 3652), 2620, 'MANTER', 'teto: alimenta B1 e EX01', 'C02'),
       ('EB-05', 'LUZ', (2464, 3862), 2240, 'MANTER', 'parede do espelho: fitas B2', 'C02'),
       ('S-B', 'CMD', (3800, 3330), 1100, 'REAPROVEITAR', 'fora: B1 dimmer 611039 + EX01', 'C02'),
       ('S-B2', 'CMD', (2380, 4815), 1100, 'REAPROVEITAR', 'dentro: B2 dimmer 611039', 'C02'),
       ('T17', 'TOM', (2265, 4659), 1100, 'MANTER', 'TUG do lavatório, IP44', 'C08'),
       ('T-BS', 'TOM', (2265, 3501), 1100, 'CONFERIR', 'TUG do secador, se existir', 'C08'),
       ('T20', 'TUE', (3226, 4815), 600, 'NOVO', 'TUE do toalheiro, atrás da bacia', 'C09'),
       ('EX01', 'TUE', (3056, 3534), 2330, 'MANTER', 'exaustor no forro, temporizador', 'C02'),
       ('HX', 'TOM', (3530, 3889), 1100, 'CONFERIR', 'símbolo da base sem legenda: tampa cega', '—')]
STATUS_COR = {'MANTER': 'E-PONTO', 'REAPROVEITAR': 'L-LUM', 'NOVO': 'NE-TAG', 'CONFERIR': 'E-CONFERIR'}
T17, T20 = (XW, 4659), (3226, YN)
AC_ROTAS = [('AC-S', [(3672, 3106), (2240, 3106)]), ('AC-Q1', [(3672, 2620), (2240, 2620)])]
NICHO = (2496, 3672, 1098, 1498, 118)
ESPELHO = (3224, 4824, 1340, 2240)
HINGE = (3772, 4184)                               # face do hall, batente norte (R07)
FOLHA = 694
PRUMADAS = [('E-2 Ø100', (2368, 2470)), ('V-2 Ø100', (2368, 2660)), ('P-2 Ø75', (2368, 2850)), ('EE-2', (2368, 3040))]

d = Doc()
CARIMBO_TXT = 'MaxHaus 81 I · João Baldinato 109 · Banheiro do térreo'


# ------------------------------------------------------------------ folha, carimbo
def folha(code, title, sub, scale, legenda=None):
    s = d.sheet(code, title, sub, scale)
    P = lambda x, y: d.P(s, x, y)
    if legenda:
        y = 268
        d.text(s, P(305, y), 'LEGENDA', 2.6, bold=True); y -= 6
        for L, t in legenda:
            if L:
                d.line(s, P(305, y + 0.8), P(318, y + 0.8), L)
            d.text(s, P(321, y), t, 2.0); y -= 4.6
        s['ylegend'] = y
    return s


def notas(s, x, y, linhas, w=105, h=2.0, titulo=None):
    if titulo:
        d.text(s, d.P(s, x, y), titulo, 2.6, bold=True); y -= 5.5
    for t in linhas:
        words, line = t.split(), ''
        for wd in words:
            cand = (line + ' ' + wd).strip()
            if len(cand) * h * 0.60 > w:
                d.text(s, d.P(s, x, y), line, h); y -= h * 1.6; line = '   ' + wd
            else:
                line = cand
        d.text(s, d.P(s, x, y), line, h); y -= h * 2.0
    return y


def tabela(s, x, y, cols, rows, h=2.0, titulo=None):
    if titulo:
        d.text(s, d.P(s, x, y), titulo, 2.6, bold=True); y -= 5.5
    xs = [x]
    for w in cols: xs.append(xs[-1] + w)
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            d.text(s, d.P(s, xs[j] + 1, y), str(t), h, bold=(i == 0))
        y -= h * 1.75
        if i == 0: d.line(s, d.P(s, x, y + h * 1.35), d.P(s, xs[-1], y + h * 1.35), 'FOLHA-FINO')
    return y


# ------------------------------------------------------------------ desenho-base da planta
def ellipse_pts(cx, cy, a, b, n=48):
    return [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def planta(v, louca=True, porta=True, mobil=True, vidro=True, piso=False):
    for a, b in WALLS:
        v.poly_fill([a, (b[0], a[1]), b, (a[0], b[1])], 'A-PAREDE-POCHE'); v.rect(a, b, 'A-PAREDE')
    v.rect(*COMPL, 'A-PAREDE-NOVA')
    v.poly_fill([COMPL[0], (COMPL[1][0], COMPL[0][1]), COMPL[1], (COMPL[0][0], COMPL[1][1])], 'A-PAREDE-NOVA')
    v.rect(*AT, 'A-AT')
    v.line(AT[0], AT[1], 'A-AT'); v.line((AT[0][0], AT[1][1]), (AT[1][0], AT[0][1]), 'A-AT')
    v.text((2368, 3110), 'AT-B', 2.0, 'TXT-NOTA', 'C')
    if vidro:
        v.rect((2250, GLASS_Y - 4), (2984, GLASS_Y + 6), 'A-VIDRO')
        v.rect((2940, GLASS_Y + 10), (3662, GLASS_Y + 20), 'A-VIDRO')
    if mobil:
        v.rect(*BANC, 'A-MOBIL')
        v.text((2440, 4600), 'BANCADA LINHO', 1.8, 'TXT-NOTA', 'C', rot=90)
    if louca:
        v.pl(ellipse_pts(*CUBA), 'A-LOUCA', True)
        v.pl(ellipse_pts(*VASO), 'A-LOUCA', True); v.rect(*CAIXA_VASO, 'A-LOUCA')
        v.rect(*TOALH, 'A-LOUCA'); v.rect(*PAPEL, 'A-LOUCA')
        v.rect(*RALO_LIN, 'A-LOUCA'); v.circle(CHUV, 102, 'A-OCULTO')
        v.rect((R2[0] - 50, R2[1] - 50), (R2[0] + 50, R2[1] + 50), 'A-LOUCA')
    if porta:
        hx, hy = HINGE; th = math.radians(90)          # aberta a 90°, para o hall (anti-horário)
        pts = []
        for t, off in ((0, 0), (FOLHA, 0), (FOLHA, 40), (0, 40)):
            pts.append((hx + t * math.sin(th) - off * math.cos(th), hy - t * math.cos(th) - off * math.sin(th)))
        v.pl(pts, 'A-PORTA', True)
        v.arc(HINGE, FOLHA, 270, 360, 'A-PORTA')


def vista_planta(s, at, window=((1950, 2050), (4100, 5200))):
    return View(d, s, window[0], at)


# ================================================================== EB-00 capa
s = folha('EB-00', 'Capa · índice · legenda geral', 'Banheiro do térreo · executivo novo sobre a planta base da incorporadora (COMPAT-PB R00)', 20)
rows = [('Folha', 'Conteúdo', 'Escala')] + [
    ('EB-01', 'Planta base × projeto: o que muda (NE), demolir e construir', '1:15'),
    ('EB-02', 'Planta de layout cotada (arquitetura, louças, metais, porta R07)', '1:15'),
    ('EB-03', 'Planta de piso: níveis, caimentos, ralos, impermeabilização, paginação', '1:15'),
    ('EB-04', 'Planta de forro e iluminação (IL-R07: B1 + fitas B2)', '1:15'),
    ('EB-05', 'Fachos de luz: planta e cortes A-A e B-B', '1:20'),
    ('EB-06', 'Hidráulica: água fria, quente e misturada (planta)', '1:15'),
    ('EB-07', 'Hidráulica: esgoto, ralos e ventilação (planta)', '1:15'),
    ('EB-08', 'Tubulações em vista frontal: P3 (bancada) e P2 (área técnica/box)', '1:20'),
    ('EB-09', 'Tubulações em vista frontal: P5 (vaso), P4 (porta) e P1 (fundo do box)', '1:20'),
    ('EB-10', 'Elétrica: pontos, comandos e circuitos (ELI-R01)', '1:15'),
    ('EB-11', 'Elétrica em vista frontal: alturas das caixas', '1:20'),
    ('EB-12', 'Exaustão: rota do duto até a fachada (J06) e corte do plenum', '1:30 / 1:5'),
]
tabela(s, 30, 250, [20, 150, 25], rows, 2.6, 'ÍNDICE DAS FOLHAS')
notas(s, 30, 165, [
    'Padrão: caderno A3 MAXCASA da IL-R07. Iluminação conforme a IL-R07 aprovada (4 spots B1 4000K + fitas B2 2700K no espelho); elétrica conforme a ELI-R01 (comandos S-B/S-B2 com dimmer 611039, tomadas T17/T-BS/T20, circuitos C02, C08 e C09).',
    'Base: planta da incorporadora (MaxHaus 1.1, HID-0007 rev.04, EL-006 rev.09) compatibilizada na COMPAT-PB R00 de 01/12/2026. A planta base prevalece; o que o projeto faz diferente é nova execução (NE).',
    'Pé-direito 2,62 m laje a laje; piso acabado +0,02 (aqui tratado como ±0). Forro do banho a +2,33 (base), substitui o +2,50 do E5: a paginação das paredes (Proposta B R1, até +2498) precisa ser refeita até +2330.',
    'Acabamentos (memorial 28/11): Gouache Bleu Nuit 15,5 × 15,5 BR Bold, rejunte epóxi Cobalto; bancada monolítica Linho 1640 × 400, topo +880, saia 140; prateleira Tauari +200; metais níquel escovado; piso Confete WH 100 × 100.',
    'Porta P02 R07: 0,70 × 2,10, abre para FORA (hall), sentido anti-horário, dobradiças no batente norte na face do hall; cor Suvinil Estrela Intensa R671. Ver 3.1. Bath/2026-12-01_Porta_P02_R07.',
    'Emissão FINAL (R02): este caderno substitui o E5, o EB-R00 e o EB-R01. Medidas continuam sujeitas à conferência em obra depois da demolição.',
    'Pontos da base (HB/EB) foram transferidos por escala dos PDFs, com erro de ±10 cm. Nada é furado ou cortado antes do levantamento em obra depois da demolição.',
    'Instalações, impermeabilização e estrutura exigem responsável técnico com ART. Este caderno define intenção, posições e alturas; não é projeto de instalações assinado.',
], w=255, h=2.4, titulo='NOTAS GERAIS')
leg = [('A-PAREDE', 'parede existente (poché cinza)'), ('A-PAREDE-NOVA', 'parede nova (NE)'), ('BASE-ARQ', 'planta base onde difere'),
       ('H-AF', 'água fria'), ('H-AQ', 'água quente'), ('H-MIST', 'água misturada (chuveiro)'), ('H-ESG', 'esgoto / ralos'),
       ('H-VENT', 'ventilação'), ('E-PONTO', 'ponto elétrico'), ('E-CIRC', 'eletroduto / circuito'), ('L-LUM', 'luminária'),
       ('L-FACHO', 'facho de luz 36°'), ('X-DUTO', 'duto de exaustão'), ('P-IMPER', 'limite de impermeabilização'),
       ('P-CAIMENTO', 'caimento / nível'), ('NE-TAG', 'nova execução (NE)')]
y = 250
d.text(s, d.P(s, 305, y), 'LEGENDA GERAL', 2.6, bold=True); y -= 6
for L, t in leg:
    d.line(s, d.P(s, 305, y + 0.8), d.P(s, 320, y + 0.8), L); d.text(s, d.P(s, 323, y), t, 2.1); y -= 5

# ================================================================== EB-01 base × projeto
s = folha('EB-01', 'Planta base × projeto · o que muda', 'Planta base tracejada em magenta sobre o projeto; NE = nova execução; pontos HB/EB da base com erro de ±10 cm', 15,
          [('A-PAREDE', 'parede existente'), ('A-PAREDE-NOVA', 'parede nova'), ('BASE-ARQ', 'base onde difere'), ('BASE-PONTO', 'ponto da base (HB/EB)'), ('NE-TAG', 'nova execução')])
v = vista_planta(s, (25, 40))
planta(v)
cpb = read_entities(CPB)
for e in cpb:
    L = e['g'].get('8', [''])[0]
    if L != 'BASE-ARQ': continue
    b = bbox(e)
    if not b or b[0] < 1900 or b[2] > 4200 or b[1] < 2000 or b[3] > 5200: continue
    if e['type'] == 'LWPOLYLINE':
        v.pl([(p[0], p[1]) for p in e['pts']], 'BASE-ARQ', e['g'].get('70', ['0'])[0].strip() in ('1', '129'))
v.text((3800, 3700), 'base: vão P02 ~0,68', 2.0, 'BASE-PONTO')
for k, p in HB.items():
    v.circle(p, 60, 'BASE-PONTO'); v.text((p[0] + 75, p[1] - 20), k, 2.0, 'BASE-PONTO')
for k, p in EB.items():
    v.circle(p, 90, 'BASE-PONTO'); v.line((p[0] - 90, p[1]), (p[0] + 90, p[1]), 'BASE-PONTO'); v.line((p[0], p[1] - 90), (p[0], p[1] + 90), 'BASE-PONTO')
    v.text((p[0] + 105, p[1] - 20), k, 2.0, 'BASE-PONTO')
for nome, p in PRUMADAS: v.circle(p, 45, 'BASE-PONTO')
v.text((2120, 2500), 'HB-02 prumadas', 1.8, 'BASE-PONTO', 'R')
ne = [('NE-04', (3720, 3434), 'complemento 100 + porta 0,70 abrindo para o hall (base: para dentro)'),
      ('NE-07', (2591, 2744), 'ralo linear 720 × 90 no box'),
      ('NE-09', (2446, 4021), 'lavatório: sifão 170 mm ao norte do HB-04'),
      ('NE-10', (2496, 2927), 'comando do chuveiro na face da AT-B'),
      ('NE-11', (CHUV[0], CHUV[1]), 'chuveiro de teto (ponto novo no forro)'),
      ('NE-12', (2240, 4100), 'ramal AF/AQ da pia na parede P3'),
      ('NE-13', (T20[0], T20[1] - 40), 'T20 toalheiro 127 V (ponto novo)'),
      ('NE-14', (2600, NICHO[1] - 10), 'nicho 1170 × 400 na parede sul (ver nota)')]
for i, (tag, p, t) in enumerate(ne):
    v.circle(p, 35, 'NE-TAG')
yy = 215
d.text(s, d.P(s, 175, yy + 8), 'NOVAS EXECUÇÕES DESTE BANHEIRO', 2.6, bold=True)
for tag, p, t in ne:
    d.text(s, d.P(s, 175, yy), tag, 2.2, 'NE-TAG', bold=True); d.text(s, d.P(s, 192, yy), t, 2.1); yy -= 5
notas(s, 175, 165, [
    'Mantidos da base: posição do vaso (HB-03), da caixa sifonada (HB-06, recebe a grelha oculta R2) e do esgoto do lavatório (HB-04); prumadas da AT-B (E-2, V-2, P-2, EE-2) sem intervenção.',
    'R2 sai da posição de estudo do R100 (ao lado do vaso) e vai para o ralo da base (HB-06): menos rasgo no contrapiso.',
    'Demolir: revestimentos de parede e piso, contrapiso até a laje onde houver correção de caimento, forro existente. Não tocar na laje nem nas prumadas da AT-B.',
    'Construir: complemento de parede 100 (NE-04) antes da porta; nicho exige parede sul com profundidade ≥ 150 (hoje 100): compatibilizar com as paredes novas do closet (NE-06) ou reduzir o nicho a 80 de fundo.',
], w=120, h=2.1, titulo='O QUE SE MANTÉM E O QUE MUDA')

# ================================================================== EB-02 layout cotado
s = folha('EB-02', 'Planta de layout cotada', 'Faces acabadas; bancada monolítica Linho; porta P02 R07 abrindo para fora, para o hall (giro anti-horário)', 15,
          [('A-PAREDE', 'parede existente'), ('A-PAREDE-NOVA', 'complemento NE-04'), ('A-PORTA', 'porta P02 R07'), ('A-VIDRO', 'box: fixo + correr'), ('A-OCULTO', 'projeção (forro/espelho)')])
v = vista_planta(s, (25, 40))
planta(v)
v.line((XW + 8, ESPELHO[0]), (XW + 8, ESPELHO[1]), 'A-OCULTO')
v.dim((XW, YS), (XE, YS), -330, '1432')
v.dim((XW, YS), (XW, YN), -380, '2561')
v.dim((XE, VAO[0]), (XE, VAO[1]), 260, 'vão 700')
v.dim((XE, VAO[1]), (XE, YN), 260, '661')
v.dim((XE, COMPL[0][1]), (XE, COMPL[1][1]), 420, '100')
v.dim((XE, YS), (XE, GLASS_Y), 420, '916 box')
v.dim((XW, YN), (BANC[1][0], YN), 330, '400')
v.dim((BANC[1][0], BANC[0][1]), (BANC[1][0], YN), 180, '1640 bancada')
v.dim((XW, YS), (AT[1][0], YS), -170, '256')
v.dim((AT[1][0], YS), (AT[1][0], AT[1][1]), 120, '900 AT-B')
v.dim((XW, VASO[1]), (VASO[0], VASO[1]), -40, '986 eixo vaso')
v.dim((XW, BICA_Y), (CUBA[0], BICA_Y), 260, '206')
v.text((CUBA[0], BICA_Y + 230), 'cuba Ametista 16', 1.8, 'TXT-NOTA', 'C')
v.text((3226, 4130), 'bacia (modelo a definir)', 1.8, 'TXT-NOTA', 'C')
v.text((3224, 4700), 'toalheiro Aiello 550', 1.8, 'TXT-NOTA', 'C')
v.text((2900, 2560), 'BOX', 3.0, 'TXT', 'C', bold=True)
v.text((3150, 3900), 'BANHEIRO 3,67 m²', 3.0, 'TXT', 'C', bold=True)
v.text((3950, 3150), 'HALL / SALA', 2.4, 'TXT-NOTA')
v.text((4150, 3700), 'giro para o hall', 1.8, 'A-PORTA', 'C')
tabela(s, 175, 230, [26, 92], [
    ('Item', 'Especificação (memorial 28/11 + R07)'),
    ('Bancada', 'monolítico Linho Protécnica 1640 × 400, topo +880, saia 140'),
    ('Prateleira', 'Tauari 40 mm, base a +200, sem gabinete'),
    ('Cuba', 'Ametista 16 de apoio, eixo a 206 da P3 e y 4021'),
    ('Metais pia', 'bica Heritage 21 cm + monocomando, níquel escovado'),
    ('Espelho', '1600 × 900, base +1340, topo +2240'),
    ('Bacia', 'modelo a definir; esgoto no HB-03 da base'),
    ('Toalheiro', 'Aiello Unique Solo 550 × 370 × 95, 127 V'),
    ('Papeleira', 'Bracci B09074 BN na P4, eixo +650'),
    ('Box', '1420: fixo (lado chuveiro) + correr; vidro a 916 do fundo'),
    ('Chuveiro', 'Bracci Aria B09052 BN de teto; comando B09048 BN'),
    ('Ralos', 'linear 720 × 90 no box + R2 oculto 100 × 100'),
    ('Porta', 'P02 R07 0,70 × 2,10, para fora (hall), anti-horário'),
], 2.0, 'QUADRO DE PEÇAS')

# ================================================================== EB-03 piso
s = folha('EB-03', 'Planta de piso · níveis, caimentos e impermeabilização', 'Porcelanato Confete WH 100 × 100 sem soleira; perfil inox 3 mm no vão; níveis com ±0 no piso pronto da sala', 15,
          [('P-PISO', 'junta do porcelanato'), ('P-CAIMENTO', 'caimento e nível'), ('P-IMPER', 'limite da impermeabilização'), ('A-LOUCA', 'ralos')])
v = vista_planta(s, (25, 40))
planta(v, louca=False, mobil=False, porta=False)
v.rect(*RALO_LIN, 'A-LOUCA'); v.rect((R2[0] - 50, R2[1] - 50), (R2[0] + 50, R2[1] + 50), 'A-LOUCA')
# paginação: colunas 424 + 1000, linhas 909 (box) | 633 + 1000
xs = [XW + 3, XW + 427, XW + 429, XE - 3]
ys = [YS + 3, GLASS_Y - 2, GLASS_Y + 6, 3839, 3841, YN - 3]
for x0, x1 in ((xs[0], xs[1]), (xs[2], xs[3])):
    for y0, y1 in ((ys[0], ys[1]), (ys[2], ys[3]), (ys[4], ys[5])):
        v.rect((x0, y0), (x1, y1), 'P-PISO')
v.rect((XE, VAO[0]), (3748, VAO[1]), 'P-PISO')
v.line((3748, VAO[0]), (3748, VAO[1]), 'A-PORTA'); v.text((3760, VAO[0] + 40), 'perfil inox 3', 1.6, 'TXT-NOTA', rot=90)
for tag, p in (('S1', (2453, 4340)), ('S2', (2453, 3520)), ('S3', (3150, 4340)), ('S4', (3150, 3520)), ('B1', (2453, 2740)), ('B2', (3150, 2560))):
    v.text(p, tag, 2.2, 'P-PISO', 'C')
# níveis
for p, t in (((3400, 3950), '±0'), ((3600, 3300), '-3'), ((2591, 2744), '-25 R1'), ((3500, 3230), '-10'), ((R2[0] + 90, R2[1] - 120), '-6 R2')):
    v.text(p, t, 2.2, 'P-CAIMENTO', 'C', bold=True)
for a, b in (((3550, 2750), (2700, 2750)), ((3100, 2500), (2700, 2600)), ((3400, 4500), (2850, 3760)), ((3550, 3600), (2850, 3680))):
    v.line(a, b, 'P-CAIMENTO')
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for sg in (1, -1): v.line(b, (b[0] - 70 * math.cos(ang + sg * 0.4), b[1] - 70 * math.sin(ang + sg * 0.4)), 'P-CAIMENTO')
v.pl([(XW - 30, YS - 30), (XE + 30, YS - 30), (XE + 30, VAO[0]), (XE + 330, VAO[0]), (XE + 330, VAO[1]), (XE + 30, VAO[1]), (XE + 30, YN + 30), (XW - 30, YN + 30)], 'P-IMPER', True)
v.text((XE + 340, VAO[1] + 40), 'I1 avança 300 além da porta', 1.8, 'P-IMPER')
tabela(s, 175, 230, [32, 86], [
    ('Ponto', 'Nível / regra'),
    ('Sala e piso seco', '±0 (mesmo nível do monolítico, sem soleira)'),
    ('Linha do box', '-10 (contenção mínima)'),
    ('Ralo linear R1', 'borda a -25; caimento ~1,5% para R1'),
    ('Piso seco', '0,5% para R2 (≈ -6 na grelha)'),
    ('Base sob argamassa', '-14 + impermeabilização e proteção'),
], 2.0, 'NÍVEIS')
tabela(s, 175, 185, [14, 104], [
    ('ID', 'Impermeabilização (sistema e consumo pelo RT)'),
    ('I1', 'todo o piso, sob a bancada e o vão; +300 além da porta'),
    ('I2', 'box e face da AT-B: do piso ao forro (+2330)'),
    ('I3', 'rodapé de 300 nas paredes fora do box'),
    ('I4', 'nicho inteiro, base com caimento para o box'),
    ('I5', 'flanges dos ralos R1/R2 e passagens de tubo, com tela'),
    ('I6', 'parede da bancada atrás da cuba: +700 a +1400'),
    ('', 'teste de estanqueidade de 72 h antes de revestir'),
], 2.0, 'IMPERMEABILIZAÇÃO')
notas(s, 175, 118, ['Paginação Confete 1000 × 1000: colunas 424 + 1000, linhas 909 (box) | 633 + 1000; 7 envelopes em 5 placas + 1 de reserva. Recortar o box nas quebras de caimento; não empenar placa de 1 m.',
                    'Vão da porta: tira de 76 × 700 até o perfil inox (antes 94 × 794).'], w=118, h=2.0, titulo='PISO')

# ================================================================== EB-04 forro
s = folha('EB-04', 'Planta de forro e iluminação', 'Forro +2330 · iluminação da IL-R07 aprovada: 4 spots B1 4000K (36°) e fitas B2 2700K no espelho · exaustor EX01 · linhas de AC da ELI-R01 no plenum', 15,
          [('F-FORRO', 'forro de gesso +2330'), ('L-LUM', 'B1 · embutido GU10 4000K 36°'), ('L-FITA', 'B2 · fita LED 2700K'), ('X-EXAUST', 'exaustor EX01'), ('X-DUTO', 'duto Ø100'), ('X-AC', 'linha de AC (ELI-R01)'), ('A-OCULTO', 'projeção do piso / alçapão')])
v = vista_planta(s, (25, 40))
planta(v, louca=False, porta=False, vidro=False, mobil=False)
v.rect((XW, YS), (XE, YN), 'F-FORRO')
v.rect(*BANC, 'A-OCULTO'); v.line((2240, GLASS_Y), (XE, GLASS_Y), 'A-OCULTO')
for sid, p, tipo, funcao in B1:
    if tipo == 'IP65':
        v.circle(p, 45, 'L-LUM'); v.circle(p, 25, 'L-LUM')
    else:
        v.rect((p[0] - 40, p[1] - 40), (p[0] + 40, p[1] + 40), 'L-LUM'); v.circle(p, 25, 'L-LUM')
    v.line((p[0] - 85, p[1]), (p[0] + 85, p[1]), 'L-LUM'); v.line((p[0], p[1] - 85), (p[0], p[1] + 85), 'L-LUM')
    v.text((p[0] + 80, p[1] + 50), sid, 2.4, 'L-LUM', bold=True)
v.line((XW + 14, ESPELHO[0]), (XW + 14, ESPELHO[1]), 'L-FITA'); v.line((XW + 34, ESPELHO[0]), (XW + 34, ESPELHO[1]), 'L-FITA')
v.text((XW + 70, 3300), 'F1 +2240 / F2 +1340 · fitas LED 2700K, 1600 (B2)', 1.9, 'L-FITA', rot=90)
v.rect((FONTE_B2[0] - 60, FONTE_B2[1] - 40), (FONTE_B2[0] + 60, FONTE_B2[1] + 40), 'L-FITA')
v.text((FONTE_B2[0] + 80, FONTE_B2[1] - 15), 'fonte 24 V B2 (no forro, com acesso)', 1.7, 'L-FITA')
v.rect((EX01[0] - 90, EX01[1] - 90), (EX01[0] + 90, EX01[1] + 90), 'X-EXAUST'); v.circle(EX01, 50, 'X-EXAUST')
v.text((EX01[0] + 110, EX01[1] - 150), 'EX01 · grelha 180', 1.9, 'X-EXAUST')
v.pl([EX01, (XW - 100, EX01[1])], 'X-DUTO')
v.rect((3160, 3220), (3560, 3460), 'A-OCULTO'); v.text((3360, 3240), 'alçapão 400 × 240', 1.6, 'TXT-NOTA', 'C')
for nm, r in AC_ROTAS:
    v.pl(r, 'X-AC'); v.text((r[0][0] + 40, r[0][1] + 25), nm, 1.7, 'X-AC')
v.circle(CHUV, 102, 'A-OCULTO'); v.text((CHUV[0] - 120, CHUV[1] - 170), 'chuveiro de teto', 1.6, 'TXT-NOTA', 'C')
# locação (cadeias de cotas)
xs_ = sorted({XW, 2800, 2956, 3350, XE})
for a, b in zip(xs_, xs_[1:]): v.dim((a, YN), (b, YN), 260)
ys_ = sorted({YS, 2744, 3650, 4025, 4400, YN})
for a, b in zip(ys_, ys_[1:]): v.dim((XE, a), (XE, b), 330)
tabela(s, 175, 232, [12, 74, 22, 14], [
    ('ID', 'Luminária (IL-R07)', 'x · y', 'Cor'),
    ('B1a', 'embutido IP65 GU10 redondo · box', '2956 · 2744', '4000K'),
    ('B1b', 'Stella STH8915BR 80×80 · bancada sul', '2800 · 3650', '4000K'),
    ('B1c', 'Stella STH8915BR 80×80 · bancada norte', '2800 · 4400', '4000K'),
    ('B1d', 'Stella STH8915BR 80×80 · bacia e porta', '3350 · 4025', '4000K'),
    ('F1', 'fita LED 24 V · topo do espelho +2240', '1600 mm', '2700K'),
    ('F2', 'fita LED 24 V · base do espelho +1340', '1600 mm', '2700K'),
    ('EX01', 'exaustor ≥ 100 m³/h a 50 Pa, Ø100', '3056 · 3534', '—'),
], 2.0, 'EQUIPAMENTOS NO FORRO')
notas(s, 175, 178, [
    'Lâmpadas GU10 4000K 36° dimerizáveis, IRC ≥ 90 (sem driver externo). Sem nenhum item FAS. Face recuada 20 mm (+2310). B1: dimmer 611039 no S-B (fora); B2: dimmer 611039 no S-B2 (dentro) e fonte 24 V ~60 W TRIAC no forro.',
    'Corte no gesso: 80 × 80 para os STH8915BR (substitui os furos Ø53/Ø34 do R100); B1a conforme o embutido IP65 comprado.',
    'Plenum: laje +2620 − forro +2330 = 290 mm. Cabem o duto Ø100 do EX01, as linhas AC-S e AC-Q1 e a fonte das fitas. Altura de embutir dos spots ≤ 100 mm.',
    'Compatibilizar no plenum: spots B1, EX01, duto, linhas de AC e alimentação do chuveiro de teto. Alçapão junto ao EX01 para manutenção.',
], w=118, h=2.0, titulo='NOTAS')

# ================================================================== EB-05 fachos
s = folha('EB-05', 'Fachos de luz · planta e cortes', 'Spots B1 4000K, 36° (±18°), verticais, face a +2310 · manchas no piso (contínua) e no tampo +880 (tracejada) · fitas B2 no espelho', 20,
          [('L-LUM', 'spot B1'), ('L-FACHO', 'facho 36° (limite)'), ('L-FACHO-AUX', 'mancha no tampo / projeção'), ('L-FITA', 'fita B2'), ('A-CORTE', 'elemento cortado'), ('A-VISTA', 'elemento em vista')])
v = View(d, s, (1950, 2050), (30, 70))
planta(v, porta=False)
HALF = math.radians(18)


def mancha(p, z_plane, n=64):
    r = math.tan(HALF) * (ZB - z_plane)
    return [(p[0] + r * math.cos(2 * math.pi * i / n), p[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


for sid, p, tipo, funcao in B1:
    v.pl(mancha(p, -15 if sid == 'B1a' else 0), 'L-FACHO', True)
    if sid in ('B1b', 'B1c'):
        v.pl(mancha(p, 880), 'L-FACHO-AUX', True)
    v.circle(p, 40, 'L-LUM'); v.text((p[0] + 60, p[1] + 50), sid, 2.2, 'L-LUM', bold=True)
v.line((XW + 14, ESPELHO[0]), (XW + 14, ESPELHO[1]), 'L-FITA')
v.line((1990, 4025), (3950, 4025), 'L-FACHO-AUX'); v.text((1990, 4050), 'A', 2.6, 'TXT', bold=True); v.text((3920, 4050), 'A', 2.6, 'TXT', bold=True)
v.line((1990, 2744), (3950, 2744), 'L-FACHO-AUX'); v.text((1990, 2770), 'B', 2.6, 'TXT', bold=True); v.text((3920, 2770), 'B', 2.6, 'TXT', bold=True)
d.text(s, d.P(s, 30, 63), 'PLANTA 1:20 · manchas a partir de +2310', 2.2, bold=True)


def cone(v, x0, banc, L):
    for sg in (-1, 1):
        a = sg * HALF; best = None
        cands = [(0, (XW, XE))] + ([(880, (XW, 2640))] if banc else [])
        for zp, (xa, xb) in cands:
            x = x0 + math.tan(a) * (ZB - zp)
            if xa <= x <= xb:
                t = ZB - zp
                if best is None or t < best[0]: best = (t, (x, zp))
        for xw in (XW, XE):
            if (xw - x0) * sg > 0:
                dz = abs(xw - x0) / math.tan(HALF)
                if ZB - dz >= 0 and (best is None or dz < best[0]): best = (dz, (xw, ZB - dz))
        v.line((x0, ZB), best[1], L)
    v.line((x0, ZB), (x0, 0), 'L-FACHO-AUX')
    v.rect((x0 - 30, ZB), (x0 + 30, FORRO + 60), 'L-LUM')


def base_corte(v, y_cut):
    v.poly_fill([(2140, 0), (2240, 0), (2240, LAJE), (2140, LAJE)], 'A-PAREDE-POCHE'); v.rect((2140, 0), (2240, LAJE), 'A-CORTE')
    if VAO[0] < y_cut < VAO[1]:
        v.rect((3672, 2110), (3772, LAJE), 'A-CORTE'); v.text((3722, 1000), 'vão P02', 1.8, 'TXT-NOTA', 'C', rot=90)
    else:
        v.poly_fill([(3672, 0), (3772, 0), (3772, LAJE), (3672, LAJE)], 'A-PAREDE-POCHE'); v.rect((3672, 0), (3772, LAJE), 'A-CORTE')
    v.line((2140, 0), (3772, 0), 'A-CORTE'); v.rect((2140, LAJE), (3772, LAJE + 120), 'F-LAJE')
    v.line((2240, FORRO), (3672, FORRO), 'F-FORRO'); v.line((2240, FORRO + 13), (3672, FORRO + 13), 'F-FORRO')
    v.text((3660, FORRO + 30), 'forro +2330', 1.8, 'TXT-NOTA', 'R'); v.text((3660, LAJE + 30), 'laje +2620', 1.8, 'TXT-NOTA', 'R')


va = View(d, s, (2050, -200), (120, 40))
base_corte(va, 4025)
va.rect((2240, 740), (2640, 880), 'A-CORTE'); va.rect((2240, 200), (2640, 240), 'A-CORTE')
va.rect((2296, 880), (2596, 1030), 'A-CORTE'); va.text((2446, 1060), 'cuba', 1.6, 'TXT-NOTA', 'C')
va.rect((2240, 1340), (2250, 2240), 'A-VISTA'); va.text((2280, 1800), 'espelho', 1.8, 'TXT-NOTA', rot=90)
for fid, z in FITAS:
    va.rect((2250, z - 10), (2270, z + 10), 'L-FITA'); va.text((2120, z - 20), '%s +%d' % (fid, z), 1.6, 'L-FITA', 'R')
va.rect((3051, 0), (3401, 400), 'A-VISTA'); va.text((3226, 450), 'bacia (vista)', 1.6, 'TXT-NOTA', 'C')
cone(va, 3350, False, 'L-FACHO'); va.text((3390, ZB - 140), 'B1d', 2.0, 'L-LUM', bold=True)
cone(va, 2800, True, 'L-FACHO-AUX'); va.text((2840, ZB - 140), 'B1b/B1c (projeção)', 1.8, 'L-LUM')
va.text((2120, 860), '+880', 1.6, 'COTA', 'R')
d.text(s, d.P(s, 120, 30), 'CORTE A-A 1:20 · y = 4025, para o norte', 2.2, bold=True)
vb = View(d, s, (2050, -200), (203, 40))
base_corte(vb, 2744)
vb.rect((2240, 0), (2496, FORRO), 'A-AT'); vb.text((2368, 1200), 'AT-B', 2.0, 'TXT-NOTA', 'C', rot=90)
vb.rect((2546, -25), (2636, 0), 'A-CORTE'); vb.text((2591, -90), 'R1 -25', 1.6, 'P-CAIMENTO', 'C')
vb.line((2496, -20), (3672, -10), 'P-CAIMENTO')
vb.circle((CHUV[0], FORRO - 60), 100, 'A-VISTA'); vb.text((CHUV[0], FORRO - 260), 'chuveiro', 1.6, 'TXT-NOTA', 'C')
vb.rect((2496, 1060), (2530, 1140), 'A-VISTA'); vb.text((2540, 1100), 'comando +1100', 1.6, 'TXT-NOTA')
vb.rect((2496, 1098), (3672, 1498), 'A-VISTA'); vb.text((3300, 1520), 'nicho (fundo, em vista)', 1.6, 'TXT-NOTA', 'C')
cone(vb, 2956, False, 'L-FACHO'); vb.text((2996, ZB - 140), 'B1a IP65', 2.0, 'L-LUM', bold=True)
d.text(s, d.P(s, 203, 30), 'CORTE B-B 1:20 · y = 2744, para o norte', 2.2, bold=True)
notas(s, 305, 225, [
    'B1b e B1c ficam 160 à frente da bancada: a mancha cobre o tampo (Ø ≈ %d) e o rosto de quem usa a pia, sem sombra da cabeça no espelho.' % round(2 * math.tan(HALF) * (ZB - 880)),
    'B1a (IP65) a 49 do eixo do chuveiro: mancha Ø ≈ %d no piso do box, cobre o box inteiro (1176 × 916).' % round(2 * math.tan(HALF) * ZB),
    'B1d ilumina a bacia e a entrada pela P02.',
    'Fitas B2 (2700K) em cima e embaixo do espelho dão luz quente e difusa para o rosto; B1 (4000K) é a luz de tarefa e limpeza.',
    'Iluminâncias e cenas: ver caderno IL-R07 (IL-02 e IL-04).',
], w=96, h=2.0, titulo='LEITURA DOS FACHOS')

# ================================================================== EB-06 água
s = folha('EB-06', 'Hidráulica · água fria, quente e misturada', 'Traçado de intenção sobre a base; alimentação a partir da AT-B (AF e AQ do aquecedor AT-A); rede embutida a levantar após a demolição', 15,
          [('H-AF', 'água fria (AF)'), ('H-AQ', 'água quente (AQ)'), ('H-MIST', 'misturada do chuveiro (no forro)'), ('H-PONTO', 'ponto de utilização'), ('BASE-PONTO', 'ponto da base')])
v = vista_planta(s, (25, 40))
planta(v, porta=False)
v.circle((2300, 2980), 22, 'H-AF'); v.circle((2350, 2980), 22, 'H-AQ')
v.text((2120, 2985), 'descidas AF/AQ', 1.8, 'TXT-NOTA', 'R')
v.pl([(2300, 2980), (2300, 2927), (2496, 2927)], 'H-AF'); v.pl([(2350, 2980), (2350, 2945), (2496, 2945)], 'H-AQ')
v.pl([(2496, 2936), (2560, 2936), (CHUV[0], CHUV[1])], 'H-MIST')
v.pl([(2300, 2980), (2300, 3190), (2205, 3190), (2205, BICA_Y + 70)], 'H-AF')
v.pl([(2350, 2980), (2350, 3210), (2180, 3210), (2180, BICA_Y + 70)], 'H-AQ')
v.circle((2240, BICA_Y), 25, 'H-PONTO'); v.circle((2240, COMANDO_Y), 25, 'H-PONTO')
v.text((2290, BICA_Y + 10), 'bica +1150', 1.8, 'TXT-NOTA'); v.text((2290, COMANDO_Y + 10), 'monocomando +1150', 1.8, 'TXT-NOTA')
v.circle((3076, YN), 25, 'H-PONTO'); v.text((3076, YN - 110), 'AF bacia +200', 1.8, 'TXT-NOTA', 'C')
v.pl([(3076, YN + 120), (3076, YN)], 'H-AF'); v.text((3100, YN + 140), 'alimentação da base (HB-03)', 1.6, 'BASE-PONTO')
v.circle(COM_CHUV, 30, 'H-PONTO'); v.text((2600, 3020), 'comando chuveiro +1100', 1.8, 'TXT-NOTA')
v.rect((2300, 3060), (2470, 3150), 'H-PONTO'); v.text((2385, 3165), 'RG', 1.6, 'TXT', 'C')
for k in ('HB-04', 'HB-05', 'HB-03'):
    v.circle(HB[k], 60, 'BASE-PONTO'); v.text((HB[k][0] + 70, HB[k][1] + 40), k, 1.6, 'BASE-PONTO')
tabela(s, 175, 232, [26, 92], [
    ('Ramal', 'Definição'),
    ('Chuveiro', 'AF e AQ da AT-B ao comando B09048 (+1100) na face P2'),
    ('', 'misturada sobe na AT-B e corre no forro até o chuveiro de teto'),
    ('Pia', 'AF e AQ saem da AT-B pela P6 e correm embutidos na P3 a +1150'),
    ('', 'até o corpo do monocomando (y 4161) e a bica (y 4021): ≈ 1,0 m'),
    ('Bacia', 'AF existente (HB-03); engate a +200, 150 à esquerda do eixo'),
    ('Registros', 'RG-AF e RG-AQ na AT-B, atrás de tampa de inspeção estanque'),
    ('Tubos', 'AF PVC soldável 25; AQ CPVC ou PPR 22 (igual à rede existente)'),
    ('Isolamento', 'polietileno expandido em todo o AQ'),
    ('Teste', 'pressão com o rasgo aberto ≥ 6 h; depois revestir'),
], 2.0, 'RAMAIS DE ÁGUA')
notas(s, 175, 150, ['AQ à esquerda de quem usa a pia; AF à direita.', 'O ramal da pia corre na P3 por trás do espelho: marcar a faixa e não furar entre +1100 e +1250 ao fixar o espelho.',
                    'Antes de abrir a AT-B (prumada do condomínio), confirmar com o síndico; só a face de acesso é aberta.'], w=118, h=2.0, titulo='NOTAS')

# ================================================================== EB-07 esgoto
s = folha('EB-07', 'Hidráulica · esgoto, ralos e ventilação', 'Mantém as passagens da base na laje (HB-03, HB-04, HB-06); ralo linear novo ligado à caixa sifonada da base', 15,
          [('H-ESG', 'esgoto (DN indicado)'), ('H-VENT', 'ventilação'), ('BASE-PONTO', 'passagem da base na laje'), ('P-CAIMENTO', 'sentido do escoamento')])
v = vista_planta(s, (25, 40))
planta(v, porta=False)
for nome, p in PRUMADAS:
    v.circle(p, 50 if '100' in nome else 38, 'H-ESG' if nome.startswith('E') else 'H-VENT'); v.text((p[0] - 70, p[1] - 15), nome, 1.6, 'TXT-NOTA', 'R')
v.circle(HB['HB-03'], 55, 'H-ESG'); v.text((HB['HB-03'][0] + 80, HB['HB-03'][1] - 160), 'esgoto bacia DN100 (HB-03, existente)', 1.8, 'TXT-NOTA')
v.pl([(XW, BICA_Y), (2215, BICA_Y), (2215, HB['HB-04'][1]), HB['HB-04']], 'H-ESG'); v.circle(HB['HB-04'], 30, 'H-ESG')
v.text((2480, 3780), 'lavatório DN40 → HB-04', 1.8, 'TXT-NOTA')
v.rect((R2[0] - 60, R2[1] - 60), (R2[0] + 60, R2[1] + 60), 'H-ESG'); v.text((R2[0] + 80, R2[1] + 20), 'CS DN100 + R2 (HB-06)', 1.8, 'TXT-NOTA')
v.pl([(2591, 2744), (2650, 3260), (R2[0] - 40, R2[1] - 60)], 'H-ESG')
v.text((2690, 3020), 'R1 → CS · DN50 · i ≥ 1%', 1.8, 'TXT-NOTA', rot=80)
tabela(s, 175, 232, [26, 92], [
    ('Peça', 'Ligação'),
    ('Bacia', 'DN100 no HB-03 da base; anel novo; bacia com saída compatível'),
    ('', '(eixo a ~430 da parede acabada; confirmar com o modelo)'),
    ('Lavatório', 'sifão aparente níquel → parede +600 (y 4021) → DN40 até HB-04'),
    ('R1 box', 'ralo linear 720 × 90 com sifão, DN50 até a caixa sifonada'),
    ('', 'percurso ≈ 1,0 m no contrapiso, i ≥ 1% (≈ 70 mm de altura)'),
    ('R2', 'grelha oculta 100 × 100 sobre a caixa sifonada da base'),
    ('Prumadas', 'E-2, V-2, P-2, EE-2 na AT-B: sem intervenção'),
], 2.0, 'LIGAÇÕES DE ESGOTO')
notas(s, 175, 168, [
    'Antes de definir R1 → CS: abrir o piso e medir a caixa sifonada (HB-06), a profundidade disponível no contrapiso e o sentido das saídas existentes.',
    'Se não houver altura para o DN50 até a CS, alternativa B: R1 ligado direto à prumada E-2 da AT-B (a 50 mm do ralo), com sifão no ralo. Exige autorização do condomínio.',
    'Não cortar a laje: o apartamento de baixo recebe as tubulações pelo forro dele.',
], w=118, h=2.0, titulo='ATENÇÃO')

# ================================================================== vistas frontais (tubulações e elétrica)
def elev(v, x0, x1, nome, itens, revest=True, forro=True):
    """x0..x1: extensão da parede na vista (mm, eixo horizontal local), z de 0 a laje."""
    v.line((x0 - 150, 0), (x1 + 150, 0), 'A-CORTE')
    v.rect((x0, 0), (x1, FORRO), 'A-VISTA')
    v.rect((x0 - 100, 0), (x0, LAJE), 'A-CORTE'); v.rect((x1, 0), (x1 + 100, LAJE), 'A-CORTE')
    v.rect((x0 - 100, LAJE), (x1 + 100, LAJE + 120), 'F-LAJE')
    v.line((x0, FORRO + 13), (x1, FORRO + 13), 'F-FORRO')
    if revest:
        z = 157
        while z < FORRO:
            v.line((x0, z), (x1, z), 'A-REVEST'); z += 157
    for z in (0, 880, 1100, 1150, FORRO):
        pass
    v.text((x0 - 130, FORRO - 20), '+2330', 1.6, 'COTA', 'R')
    v.text(((x0 + x1) / 2, -170), nome, 2.4, 'TXT', 'C', bold=True)
    for it in itens: it(v)


def ponto(v, p, L, t, side='R'):
    v.circle(p, 30, L); v.text((p[0] + (50 if side == 'R' else -50), p[1] - 15), t, 1.8, 'TXT-NOTA', 'L' if side == 'R' else 'R')


s = folha('EB-08', 'Tubulações em vista frontal · P3 e P2', 'Vistas de frente para cada parede, com tubos embutidos (linhas coloridas) e alturas dos pontos; revestimento 155 em cinza', 20,
          [('H-AF', 'água fria'), ('H-AQ', 'água quente'), ('H-MIST', 'misturada'), ('H-ESG', 'esgoto'), ('E-CIRC', 'eletroduto'), ('A-VISTA', 'peças em vista')])
# P3: parede oeste vista de leste; eixo horizontal = y (sul à esquerda)
v = View(d, s, (3000, -300), (25, 40))
x0, x1 = 3184, 4845
def p3_itens(v):
    v.rect((3204, 740), (4845, 880), 'A-VISTA'); v.rect((3204, 200), (4845, 240), 'A-VISTA')
    v.rect((ESPELHO[0], ESPELHO[2]), (ESPELHO[1], ESPELHO[3]), 'A-VISTA'); v.text((4041, 1790), 'ESPELHO 1600 × 900', 2.0, 'TXT-NOTA', 'C')
    v.rect((3870, 880), (4170, 1030), 'A-VISTA')
    v.line((3184, 1180), (BICA_Y + 50, 1180), 'H-AQ'); v.line((3184, 1120), (BICA_Y + 50, 1120), 'H-AF')
    v.line((BICA_Y + 50, 1120), (COMANDO_Y, 1120), 'H-AF'); v.line((BICA_Y + 50, 1180), (COMANDO_Y, 1180), 'H-AQ')
    ponto(v, (BICA_Y, H_BICA), 'H-PONTO', 'bica +1150', 'L'); ponto(v, (COMANDO_Y, H_BICA), 'H-PONTO', 'monocomando +1150')
    v.pl([(BICA_Y, 600), (BICA_Y, 0)], 'H-ESG'); ponto(v, (BICA_Y, 600), 'H-ESG', 'esgoto pia +600')
    v.rect((T17[1] - 40, 1060), (T17[1] + 40, 1140), 'E-PONTO'); v.text((T17[1], 990), 'T17 +1100', 1.6, 'TXT-NOTA', 'C')
    for fid, z in FITAS: v.rect((ESPELHO[0], z - 8), (ESPELHO[1], z + 8), 'L-FITA')
    v.text((4024, 2270), 'F1 fita LED +2240', 1.6, 'L-FITA', 'C'); v.text((4024, 1290), 'F2 fita LED +1340', 1.6, 'L-FITA', 'C')
    v.pl([(EB['EB-05'][1], 2290), (EB['EB-05'][1], FORRO + 60)], 'E-CIRC')
    v.text((3300, 1250), 'AF/AQ da AT-B (ver EB-06)', 1.6, 'TXT-NOTA')
    v.line((3200, 0), (3200, 2100), 'A-VIDRO'); v.text((3215, 1950), 'vidro', 1.6, 'TXT-NOTA', rot=90)
    v.text((x0 - 130, 860), '+880', 1.6, 'COTA', 'R'); v.text((x0 - 130, 1320), '+1340', 1.6, 'COTA', 'R'); v.text((x0 - 130, 2220), '+2240', 1.6, 'COTA', 'R')
elev(v, x0, x1, 'P3 · PAREDE DA BANCADA (oeste) · sul à esquerda', [p3_itens])
# P2: face da AT-B no box (x = 2496), vista de leste; eixo = y
v = View(d, s, (2000, -300), (160, 40))
x0, x1 = 2284, 3184
def p2_itens(v):
    v.pl([(2980, LAJE - 50), (2980, 1100)], 'H-AF'); v.pl([(2945, LAJE - 50), (2945, 1100)], 'H-AQ')
    v.pl([(COM_CHUV[1], 1100), (COM_CHUV[1], FORRO + 80)], 'H-MIST')
    ponto(v, (COM_CHUV[1], 1100), 'H-PONTO', 'comando B09048 +1100', 'L')
    v.rect((2380, 2384 - 2384), (3104, 25), 'A-VISTA'); v.text((2744, 60), 'ralo linear R1 (à frente)', 1.6, 'TXT-NOTA', 'C')
    v.rect((2830, 1400), (3030, 1600), 'H-PONTO'); v.text((2930, 1620), 'inspeção RG', 1.6, 'TXT-NOTA', 'C')
    v.text((3170, FORRO + 120), 'misturada segue no forro ao chuveiro', 1.6, 'TXT-NOTA', 'R')
elev(v, x0, x1, 'P2 · FACE DA AT-B NO BOX · sul à esquerda', [p2_itens])
notas(s, 300, 160, ['Alturas a partir do piso pronto (±0).', 'Comandos e bica pela peça comprada: confirmar o corpo de embutir antes de fechar a parede.',
                    'Faixa de tubos na P3 entre +1100 e +1200: não furar para fixar o espelho.'], w=96, h=2.0, titulo='NOTAS')

s = folha('EB-09', 'Tubulações em vista frontal · P5, P4 e P1', 'Parede do vaso (norte), da porta (leste) e fundo do box com o nicho (sul)', 20,
          [('H-AF', 'água fria'), ('H-ESG', 'esgoto'), ('E-PONTO', 'ponto elétrico'), ('A-PORTA', 'porta P02'), ('A-VISTA', 'peças em vista')])
v = View(d, s, (2000, -300), (20, 150))
x0, x1 = XW, XE
def p5_itens(v):
    v.rect((3031, 0), (3421, 780), 'A-VISTA'); v.text((3226, 820), 'bacia + caixa (a definir)', 1.6, 'TXT-NOTA', 'C')
    v.rect((2949, 990), (3499, 1360), 'A-VISTA'); v.text((3224, 1380), 'toalheiro Aiello 550 × 370', 1.6, 'TXT-NOTA', 'C')
    ponto(v, (3076, 200), 'H-AF', 'AF bacia +200', 'L'); v.pl([(3076, 200), (3076, -60)], 'H-AF')
    v.rect((3186, 560), (3266, 640), 'E-PONTO'); v.text((3290, 580), 'T20 TUE +600 (atrás da bacia)', 1.6, 'TXT-NOTA')
    v.rect((2240, 740), (2640, 880), 'A-VISTA'); v.text((2440, 900), 'bancada (corte)', 1.6, 'TXT-NOTA', 'C')
elev(v, x0, x1, 'P5 · PAREDE DO VASO (norte) · oeste à esquerda', [p5_itens])
# P4: leste, vista de oeste; norte à esquerda → u = YN - y
v = View(d, s, (-200, -300), (110, 150))
def p4_itens(v):
    u = lambda y: YN - y
    v.rect((u(VAO[1]), 0), (u(VAO[0]), 2110), 'A-PORTA'); v.text(((u(VAO[1]) + u(VAO[0])) / 2, 1050), 'P02 0,70 × 2,10', 1.8, 'A-PORTA', 'C')
    v.circle(((u(VAO[1]) + u(VAO[0])) / 2, 1550), 200, 'A-PORTA')
    v.rect((u(COMPL[1][1]), 0), (u(COMPL[0][1]), 2150), 'A-PAREDE-NOVA'); v.text((u(3434), 2200), 'NE-04', 1.6, 'NE-TAG', 'C')
    v.rect((u(4740), 600), (u(4590), 700), 'A-VISTA'); v.text((u(4665), 730), 'papeleira +650', 1.6, 'TXT-NOTA', 'C')
    v.line((u(GLASS_Y), 0), (u(GLASS_Y), 2100), 'A-VIDRO')
    v.rect((u(3370), 1060), (u(3290), 1140), 'E-PONTO'); v.text((u(3330), 1170), 'S-B pelo hall +1100', 1.6, 'TXT-NOTA', 'C')
elev(v, 0, YN - YS, 'P4 · PAREDE DA PORTA (leste) · norte à esquerda', [p4_itens])
# P1: sul, vista de norte; leste à esquerda → u = XE - x
v = View(d, s, (-200, -300), (20, 20))
def p1_itens(v):
    u = lambda x: XE - x
    v.rect((u(3672), NICHO[2]), (u(2496), NICHO[3]), 'A-VISTA'); v.text((u(3084), 1300), 'NICHO 1170 × 400 (+1098 a +1498)', 1.8, 'TXT-NOTA', 'C')
    v.rect((u(2496), 0), (u(2240), FORRO), 'A-AT'); v.text((u(2368), 1200), 'AT-B', 1.8, 'TXT-NOTA', 'C', rot=90)
    v.circle((u(CHUV[0]), FORRO - 60), 100, 'A-VISTA'); v.text((u(CHUV[0]), FORRO - 220), 'chuveiro (projeção)', 1.6, 'TXT-NOTA', 'C')
    v.line((u(2546), 0), (u(2636), 0), 'H-ESG')
elev(v, 0, XE - XW, 'P1 · FUNDO DO BOX (sul) · leste à esquerda', [p1_itens])
notas(s, 300, 200, ['Nicho de 1170 × 400 com 118 de fundo: a parede sul tem 100. Executar a parede do closet (NE-06) com espessura que comporte o nicho ou reduzir o fundo.',
                    'Bacia não definida: o ponto de AF a +200 e o esgoto (HB-03) são conferidos com a ficha da peça escolhida.'], w=96, h=2.0, titulo='NOTAS')

# ================================================================== EB-10 elétrica
s = folha('EB-10', 'Elétrica · pontos, comandos e circuitos', 'Conforme ELI-R01: cada ponto da base com destino (manter, reaproveitar, conferir, novo); comandos com dimmer 611039; circuitos C02, C08 e C09 com DR 30 mA', 15,
          [('E-PONTO', 'MANTER'), ('L-LUM', 'REAPROVEITAR / luminária B1'), ('NE-TAG', 'NOVO'), ('E-CONFERIR', 'CONFERIR'), ('E-CIRC', 'eletroduto'), ('L-FITA', 'fitas B2'), ('X-EXAUST', 'exaustor')])
v = vista_planta(s, (25, 40))
planta(v, porta=True)
for sid, p, tipo, funcao in B1:
    v.circle(p, 45, 'L-LUM'); v.text((p[0] + 60, p[1] + 40), sid, 1.9, 'L-LUM', bold=True)
    v.pl([(2942, 3652), (p[0], 3652), p], 'E-CIRC')
v.line((XW + 14, ESPELHO[0]), (XW + 14, ESPELHO[1]), 'L-FITA')
v.pl([(2464, 3862), (2464, 4330), FONTE_B2], 'E-CIRC')
v.pl([(2942, 3652), (2942, EX01[1]), EX01], 'E-CIRC')
v.pl([(3800, 3330), (3720, 3330), (3720, 3652), (2942, 3652)], 'E-CIRC')
v.pl([(2380, 4815), (2380, 4600), (2464, 4330)], 'E-CIRC')
for eid, tipo, p, h, st, func, circ in ELE:
    L = STATUS_COR.get(st, 'E-PONTO')
    if tipo == 'LUZ':
        v.circle(p, 80, L); v.line((p[0] - 110, p[1]), (p[0] + 110, p[1]), L); v.line((p[0], p[1] - 110), (p[0], p[1] + 110), L)
    elif tipo == 'CMD':
        v.circle(p, 55, L); v.text((p[0], p[1] - 25), 'S', 2.0, L, 'C', bold=True)
    elif tipo == 'TOM':
        v.pl([(p[0] - 45, p[1] - 40), (p[0] + 45, p[1] - 40), (p[0], p[1] + 40)], L, True)
    else:
        v.rect((p[0] - 45, p[1] - 45), (p[0] + 45, p[1] + 45), L)
    dx = 90 if p[0] < 3500 else -90
    v.text((p[0] + dx, p[1] + 70), '%s +%d' % (eid, h), 1.7, L, 'L' if dx > 0 else 'R', bold=True)
tabela(s, 175, 236, [14, 62, 12, 12, 22], [
    ('ID', 'Função (ELI-R01)', 'h', 'Circ.', 'Destino'),
] + [(e[0], e[5], '+%d' % e[3], e[6], e[4].lower()) for e in ELE], 1.8, 'PONTOS DO BANHEIRO')
tabela(s, 175, 150, [14, 72, 14, 22], [
    ('Circ.', 'Cargas', 'Seção', 'Proteção'),
    ('C02', 'iluminação quarto + banheiro (B1, B2, EX01), 127 V, 10 A', '1,5', 'DR 30 mA'),
    ('C08', 'TUG do banheiro (T17, T-BS), 127 V, 20 A', '2,5', 'DR 30 mA'),
    ('C09', 'TUE do toalheiro (T20)', '2,5', 'DR 30 mA'),
], 1.8, 'CIRCUITOS')
notas(s, 175, 118, ['S-B (fora, +1100): B1 dimmer 611039 em 2 módulos + EX01 interruptor, com temporizador no exaustor. S-B2 (dentro, +1100): B2 dimmer 611039 das fitas.',
                    'Tomadas fora do volume do box e a ≥ 600 mm da cuba. HX: tampa cega. Bitolas e disjuntores pelo eletricista, após o levantamento do quadro.'], w=118, h=1.9, titulo='NOTAS')

# ================================================================== EB-11 elétrica em vista
s = folha('EB-11', 'Elétrica em vista frontal · alturas das caixas', 'Alturas a partir do piso pronto (ELI-R01); eletrodutos embutidos em tracejado; fitas B2 no espelho', 20,
          [('E-PONTO', 'caixa / tomada'), ('E-CONFERIR', 'conferir em obra'), ('E-CIRC', 'eletroduto'), ('L-FITA', 'fita B2'), ('A-VISTA', 'peças em vista')])
v = View(d, s, (3000, -300), (25, 40))
def e3(v):
    v.rect((3204, 740), (4845, 880), 'A-VISTA'); v.rect((ESPELHO[0], ESPELHO[2]), (ESPELHO[1], ESPELHO[3]), 'A-VISTA')
    for y_, nm, L in ((4659, 'T17 +1100', 'E-PONTO'), (3501, 'T-BS +1100 (conferir)', 'E-CONFERIR')):
        v.rect((y_ - 40, 1060), (y_ + 40, 1140), L); v.text((y_, 1170), nm, 1.7, L, 'C')
        v.pl([(y_, 1060), (y_, 300)], 'E-CIRC')
    for fid, z in FITAS:
        v.rect((ESPELHO[0], z - 10), (ESPELHO[1], z + 10), 'L-FITA')
    v.text((4024, 2275), 'F1 +2240', 1.7, 'L-FITA', 'C'); v.text((4024, 1290), 'F2 +1340', 1.7, 'L-FITA', 'C')
    v.rect((3822, 2200), (3902, 2280), 'E-PONTO'); v.text((3862, 2310), 'EB-05 +2240', 1.6, 'E-PONTO', 'C')
    v.pl([(3862, 2280), (3862, FORRO + 60)], 'E-CIRC')
elev(v, 3184, 4845, 'P3 · BANCADA (oeste) · sul à esquerda', [e3])
v = View(d, s, (2000, -300), (160, 40))
def e5(v):
    v.rect((2949, 990), (3499, 1360), 'A-VISTA'); v.rect((3031, 0), (3421, 780), 'A-VISTA'); v.rect((2240, 740), (2640, 880), 'A-VISTA')
    v.rect((3186, 560), (3266, 640), 'NE-TAG'); v.text((3226, 470), 'T20 TUE +600 (novo)', 1.7, 'NE-TAG', 'C')
    v.pl([(3226, 640), (3226, 300)], 'E-CIRC')
    v.circle((2380, 1100), 45, 'L-LUM'); v.text((2380, 1180), 'S-B2 +1100', 1.7, 'L-LUM', 'C')
    v.pl([(2380, 1145), (2380, FORRO + 60)], 'E-CIRC')
elev(v, XW, XE, 'P5 · VASO (norte) · oeste à esquerda', [e5])
notas(s, 300, 200, ['S-B fica do lado de fora, na face do hall, a +1100 (y 3330), no lado da fechadura.',
                    'T20 a +600 atrás da bacia (ELI-R01): conferir com o gabarito do toalheiro Aiello de fio oculto antes de chumbar.',
                    'HX (base, sem legenda): tampa cega.'], w=96, h=2.0, titulo='NOTAS')

# ================================================================== EB-12 exaustão
s = folha('EB-12', 'Exaustão · rota do duto e corte do plenum', 'EX01 no forro do banho → duto Ø100 pelo plenum → atravessa a P3 para a cozinha → desce pelo forro da cozinha até a fachada (J06)', 30,
          [('X-DUTO', 'duto Ø100'), ('X-DUTO-EIXO', 'eixo do duto'), ('X-EXAUST', 'exaustor / terminal'), ('A-CONTEXTO', 'planta (contexto)'), ('F-FORRO', 'forro / laje')])
v = View(d, s, (300, -400), (20, 25))
for e in cpb:
    L = e['g'].get('8', [''])[0]
    if not L.startswith(('A-PAR', 'A-ESQ', 'A-AT', 'A-LOUCA', 'A-PORTA')) or L == 'A-PORTA-NOVA': continue
    b = bbox(e)
    if not b or b[0] < 300 or b[2] > 4300 or b[1] < -400 or b[3] > 5200: continue
    if e['type'] == 'LWPOLYLINE':
        v.pl([(p[0], p[1]) for p in e['pts']], 'A-CONTEXTO', e['g'].get('70', ['0'])[0].strip() in ('1', '129'))
    elif e['type'] == 'LINE':
        g = e['g']; v.line((float(g['10'][0]), float(g['20'][0])), (float(g['11'][0]), float(g['21'][0])), 'A-CONTEXTO')
rota = [EX01, (2000, EX01[1]), (2000, 100)]
for a, b in zip(rota, rota[1:]):
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); ox, oy = -dy / n * 50, dx / n * 50
    v.line((a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy), 'X-DUTO'); v.line((a[0] - ox, a[1] - oy), (b[0] - ox, b[1] - oy), 'X-DUTO')
v.pl(rota, 'X-DUTO-EIXO')
for nm, r in AC_ROTAS:
    v.pl(r, 'X-AC'); v.text((r[0][0] + 40, r[0][1] + 30), nm + ' (ELI-R01)', 1.8, 'X-AC')
v.rect((EX01[0] - 90, EX01[1] - 90), (EX01[0] + 90, EX01[1] + 90), 'X-EXAUST')
v.text((EX01[0] + 120, EX01[1] + 80), 'EX01 (banho, forro +2330)', 2.2, 'X-EXAUST')
v.rect((1950, 40), (2050, 140), 'X-EXAUST'); v.text((2080, 60), 'terminal na J06 (fachada) · grelha com anti-retorno', 2.2, 'X-EXAUST')
v.text((2050, 2200), 'trecho na cozinha: forro +2460, útil ≈ 107 mm', 2.0, 'TXT-NOTA', rot=90)
v.text((2700, 4000), 'BANHEIRO', 2.6, 'TXT', 'C', bold=True); v.text((1100, 2500), 'COZINHA', 2.6, 'TXT', 'C', bold=True)
L_total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(rota, rota[1:])) / 1000
# corte do plenum 1:5
vd = View(d, s, (-50, 2250), (175, 175), detail_scale=5)
vd.rect((-50, LAJE), (600, LAJE + 40), 'F-LAJE'); vd.text((560, LAJE + 50), 'laje +2620', 2.0, 'TXT-NOTA', 'R')
vd.rect((-50, FORRO), (600, FORRO + 12.5), 'F-FORRO'); vd.rect((-50, FORRO + 12.5), (600, FORRO + 32), 'F-FORRO')
vd.text((560, FORRO - 20), 'gesso 12,5 + perfil ~20 · forro +2330', 2.0, 'TXT-NOTA', 'R')
vd.circle((250, FORRO + 32 + 10 + 50), 50, 'X-DUTO'); vd.text((320, FORRO + 92), 'duto Ø100', 2.0, 'X-DUTO')
vd.line((250, LAJE), (250, FORRO + 142), 'X-DUTO-EIXO'); vd.text((262, LAJE - 60), 'pendural', 1.8, 'TXT-NOTA')
vd.dim((-30, FORRO), (-30, LAJE), 0, '290 plenum')
vd.dim((560, FORRO + 32), (560, LAJE), 0, '≈ 258 útil')
d.text(s, d.P(s, 175, 165), 'CORTE DO PLENUM DO BANHO · 1:5', 2.4, bold=True)
vaz = 3.67 * 2.33 * 10
tabela(s, 175, 150, [40, 78], [
    ('Item', 'Valor'),
    ('Volume do banho', '3,67 m² × 2,33 m = %.1f m³' % (3.67 * 2.33)),
    ('Vazão de projeto', '10 trocas/h ≈ %d m³/h' % round(vaz)),
    ('Duto', 'Ø100 rígido/semirrígido, L ≈ %.1f m, 2 curvas' % L_total),
    ('Velocidade', '≈ 3,2 m/s a 90 m³/h'),
    ('Perda no duto', '≈ 26 Pa (Estudo 02) + grelha e curvas'),
    ('Exaustor', '≥ 100 m³/h a 50 Pa, baixo ruído'),
    ('Terminal', 'J06: furo na verga ou painel com grelha'),
], 2.0, 'DIMENSIONAMENTO')
notas(s, 300, 150, [
    'Rota da cozinha (Estudo 02, 28/11): paralela ao duto da coifa, sem cruzar nem empilhar; ≥ 10 cm dos spots.',
    'Saída na fachada depende de estrutura (verga de 16 cm) e de aprovação do condomínio.',
    'Com forro do banho a +2330 cabe o Ø100 (antes, a +2500, só 110 × 54).',
    'Não ligar à chaminé do aquecedor a gás nem à prumada V-2.',
    'Linhas AC-S e AC-Q1 (ELI-R01) cruzam o plenum do banho em y 3106 e 2620: passar o duto ao lado, sem esmagar o isolamento.',
], w=96, h=2.0, titulo='NOTAS')

# ------------------------------------------------------------------ gravar (cadcraft-cli, layouts A3, selo MAXCASA)
import os, subprocess, shutil
import cad as K
from cadsheet import LAYERS
OBRA = 'MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor'
END = 'Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP'
CLIENTE = 'Giovany Belo do Nascimento'
PROJ = 'Projeto executivo do banheiro · EB-R02 · FINAL'
CODES = [s_['code'] for s_ in d.sheets]
ESCALAS = {'EB-00': 'sem escala', 'EB-12': '1:30 · 1:5'}
REVS = [('R02', '01/12', 'FINAL. Porta P02 R07: abre para fora (hall), anti-horário, dobradiças na face do hall.'),
        ('R01', '01/12', 'Padronizado com a IL-R07 MAXCASA e a ELI-R01: B1 4000K, fitas B2, comandos, tomadas.'),
        ('R00', '01/12', 'Primeira emissão sobre a planta base (COMPAT-PB R00).')]


def selo(code, titulo, escala):
    x0, x1, y0, yt = 290, 410, 10, 76
    K.rect(x0, y0, x1, yt, 'PAPEL-GROSSO')
    K.fillrect(x0, yt - 11, x1, yt, 'PAPEL-COR', '18,18,18')
    K.txt((x0 + 4, yt - 5.5), 'MAXCASA', 6.0, 'PAPEL-GROSSO', just='ML', color='255,255,255', bold=True)
    K.txt((x1 - 3, yt - 5.5), 'EXECUTIVO FINAL', 1.9, 'PAPEL', just='MR', color='250,200,60', bold=True)
    y = yt - 11
    for k, v_ in [('OBRA', OBRA), ('ENDEREÇO', END), ('CLIENTE', CLIENTE), ('PROJETO', PROJ), ('CONTEÚDO', titulo)]:
        K.line((x0, y), (x1, y), 'PAPEL-FINO')
        K.txt((x0 + 2, y - 1.4), k, 1.35, 'PAPEL-FINO', just='TL', color='120,120,120')
        K.mt((x0 + 2, y - 3.4), v_, 1.75, x1 - x0 - 4, 'PAPEL', just='TL', bold=(k == 'CONTEÚDO'))
        y -= 7.4 if k != 'CONTEÚDO' else 8.6
    K.line((x0, y), (x1, y), 'PAPEL-FINO')
    cols = [(x0, 'PRANCHA', '%s  (%d/%d)' % (code, CODES.index(code) + 1, len(CODES))), (x0 + 36, 'ESCALA', escala),
            (x0 + 66, 'DATA', DATA), (x0 + 92, 'REVISÃO', REV)]
    for i, (xx, k, v_) in enumerate(cols):
        if i: K.line((xx, y), (xx, y0), 'PAPEL-FINO')
        K.txt((xx + 2, y - 1.4), k, 1.35, 'PAPEL-FINO', just='TL', color='120,120,120')
        K.txt((xx + 2, y - 4.2), v_, 2.2 if i == 0 else 1.9, 'PAPEL', just='TL', bold=True)
    K.txt((x0 + 2, y0 + 2.2), 'Cotas em mm · ±0 piso pronto · pontos da base ±10 cm · instalações com ART', 1.3, 'PAPEL-FINO', just='BL')
    yr = yt + 1.5
    for r, dd, t in reversed(REVS):
        K.txt((x0 + 1, yr), r, 1.4, 'PAPEL', just='BL', bold=True)
        K.txt((x0 + 9, yr), dd, 1.4, 'PAPEL-FINO', just='BL')
        K.txt((x0 + 19, yr), t, 1.3, 'PAPEL-FINO', just='BL')
        yr += 3.2
    K.txt((x0 + 1, yr + 0.4), 'REVISÕES', 1.4, 'PAPEL', just='BL', bold=True)
    K.line((x0, yr - 0.6), (x1, yr - 0.6), 'PAPEL-FINO')


def prancha(s_):
    def fn():
        sc = s_['scale']; ox, oy = s_['origin']
        K.viewports([K.vp(20.3, 10.3, 409.7, 286.7, [ox + 215 * sc, oy + 148.5 * sc], '1:%d' % sc)])
        K.rect(20, 10, 410, 287, 'PAPEL-GROSSO'); K.rect(10, 5, 415, 292, 'PAPEL-FINO')
        K.txt((25, 282), s_['title'].upper(), 4.2, 'PAPEL-GROSSO', just='TL', bold=True)
        K.txt((25, 276.5), s_['sub'], 1.8, 'PAPEL-FINO', just='TL')
        selo(s_['code'], s_['title'], ESCALAS.get(s_['code'], '1:%d' % s_['scale']))
    return fn


K.reset(); K.SHEETS.clear(); K.setup()
LT = {'DASHED': 'DASHED', 'CENTER': 'CENTER', 'CONTINUOUS': 'Continuous'}
for n_, (aci, lt, lw, rgb) in LAYERS.items():
    K.layer(n_, '%d,%d,%d' % rgb, round(max(lw, 0.05), 2), LT[lt])
JUST = {'L': 'BL', 'C': 'BC', 'R': 'BR'}
for _, kind, L, dd in d.items:
    if kind == 'line':
        if math.hypot(dd['b'][0] - dd['a'][0], dd['b'][1] - dd['a'][1]) > 0.3: K.line(dd['a'], dd['b'], L)
    elif kind == 'pl':
        K.pl(dd['pts'], L, dd['closed'])
    elif kind == 'circle':
        K.circ(dd['c'], dd['r'], L)
    elif kind == 'arc':
        K.arc(dd['c'], dd['r'], dd['a0'], dd['a1'], L)
    elif kind == 'fill':
        K.fillpoly(dd['pts'], L, color='%d,%d,%d' % LAYERS[L][3], order='back')
    elif kind == 'text':
        K.txt(dd['p'], dd['t'], dd['h'], L, just=JUST[dd['align']], rot=dd['rot'], bold=dd['bold'])
for s_ in d.sheets:
    K.sheet(s_['code'], prancha(s_))
K.build_sheets()
K.C('layout.set', name='Model'); K.C('zoom', mode='extents')
dwg = str(O / (NOME + '.dwg'))
K.run(dwg)
tmp = O / '_fontes' / '_pdf'; tmp.mkdir(exist_ok=True)
n = K.exporta_pdf(dwg, CODES, str(O / (NOME + '_A3.pdf')), str(tmp))
subprocess.run([K.CLI, 'convert', dwg, str(O / (NOME + '.dxf'))], check=True, capture_output=True)
shutil.rmtree(tmp, ignore_errors=True)
json.dump(dict(folhas=[dict(code=s_['code'], title=s_['title'], scale=s_['scale'], origin=s_['origin']) for s_ in d.sheets]),
          open(O / '_fontes' / 'folhas.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(d.items), 'entidades', n, 'folhas', NOME)
