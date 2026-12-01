"""Paleta Suvinil + Coral para a porta P02, comparada ao Gouache Bleu Nuit 15,5 BR Bold (Portobello).

Gera, na pasta acima de _fontes:
  Paleta_Suvinil_Porta_A3.pdf (+ PNG de cada folha), Paleta_Suvinil_Porta.csv, paleta.json

Cores Suvinil: lidas em 01/12/2026 nas páginas oficiais suvinil.com.br/cores/<slug> (campo RGB e NCS).
Revestimento: amostrado da textura oficial Portobello (BASE COLOR 4096 px) em 0.2. Assets.
"""
import csv, json, math
from pathlib import Path
from PIL import Image
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
import fitz

O = Path(__file__).resolve().parent.parent
MAIN = O.parent.parent  # 02.1. Mainfloor
TEX = MAIN / '0.2. Assets/Portobello/Gouache - Portobello/PORTOBELLO - Texturas'
TILE = TEX / 'PORTOBELLO - GOUACHE BLEU NUIT 15,5X15,5 BR BOLD - BASE COLOR.png'
TILE_MIX = TEX / 'PORTOBELLO - GOUACHE BLEU NUIT 15,5X15,5 BR BOLD MIX - BASE COLOR.png'

SUV = 'https://www.suvinil.com.br/cores/'
COR_URL = 'https://www.coral.com.br/pt/paletas-de-cor/'
PROPOSTAS = [
    dict(id='P1', marca='Suvinil', nome='Estrela Intensa', cod='R671', url=SUV + 'estrela-intensa-r671', rgb=(15, 63, 98), ncs='5932-R89B',
         leitura='A mais próxima encontrada nas duas marcas. Mesmo matiz azul-petróleo do Bleu Nuit e quase a mesma saturação; só um pouco mais clara que o tom central.',
         rec=True),
    dict(id='P2', marca='Suvinil', nome='Oceano Profundo', cod='R672', url=SUV + 'oceano-profundo-r672', rgb=(28, 72, 104), ncs='5833-R93B',
         leitura='Vizinha da P1, um degrau mais clara. Tom sobre tom: a porta se destaca sem sair da família do revestimento.'),
    dict(id='P3', marca='Coral', nome='Noite Ártica', cod='ID 1982093', url=COR_URL + 'noite-artica-1982093', rgb=(0x25, 0x48, 0x5C), ncs='',
         leitura='A melhor da Coral. Marinho levemente acinzentado e esverdeado; mais sóbria que a P1.'),
    dict(id='P4', marca='Coral', nome='Azul Mediterrâneo', cod='ID 1982187', url=COR_URL + 'azul-mediterraneo-1982187', rgb=(0x27, 0x4C, 0x68), ncs='',
         leitura='Coral, mais azul e um pouco mais clara que a Noite Ártica. Equivale à P2 da Suvinil.'),
    dict(id='P5', marca='Suvinil', nome='Sombra da Noite', cod='R679', url=SUV + 'sombra-da-noite-r679', rgb=(45, 50, 94), ncs='6031-R69B',
         leitura='Mais escura (L* 22), mas puxa para o índigo/violeta ao lado do Bleu Nuit esverdeado.'),
]
APOIO = [
    dict(papel='Bancada (referência)', nome='Linho Protécnica', cod='—', rgb=(247, 244, 231), ncs='', url=''),
    dict(papel='Batentes / forro (opção clara)', nome='Branco Neve', cod='Suvinil RM181', rgb=(253, 255, 248), ncs='', url=SUV + 'branco-neve-rm181'),
    dict(papel='Batentes / forro (off-white)', nome='Lençol de Linho', cod='Suvinil D502', rgb=(240, 234, 231), ncs='', url=SUV + 'lencol-de-linho-d502'),
    dict(papel='Rejunte (referência)', nome='Rejunte Cobalto (amostra)', cod='—', rgb=(106, 112, 122), ncs='', url=''),
    dict(papel='Azul-acinzentado de apoio', nome='Batalha Naval', cod='Suvinil N783', rgb=(90, 115, 129), ncs='5020-B10G', url=SUV + 'batalha-naval-n783'),
]
DESCARTADAS = [
    ('Suvinil Noite Intensa', 'R678', (52, 46, 75), 'violeta'),
    ('Suvinil Azul-marinho', 'R076', (60, 72, 92), 'acinzentada, pouco saturada'),
    ('Suvinil Índigo Blue', 'R085', (61, 65, 95), 'fundo violeta'),
    ('Suvinil Meia-noite', 'R399', (65, 69, 85), 'cinza-azulado neutro'),
    ('Suvinil Aventura do Oceano', 'R668', (0, 78, 98), 'esverdeada (petróleo)'),
    ('Coral Escrita Antiga', '1982153', (0x31, 0x46, 0x55), 'grafite-azulado'),
    ('Coral Azul Imponente', '1982400', (0x36, 0x4A, 0x55), 'acinzentada'),
    ('Coral Noite de Festa', '1982321', (0x3B, 0x49, 0x66), 'lilás acinzentado'),
]


# ---------------------------------------------------------------- cor
def lab(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, rgb)
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    h = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * h(Y) - 16, 500 * (h(X) - h(Y)), 200 * (h(Y) - h(Z))


def de00(c1, c2):
    L1, a1, b1 = lab(c1); L2, a2, b2 = lab(c2)
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1 = math.degrees(math.atan2(b1, a1p)) % 360; h2 = math.degrees(math.atan2(b2, a2p)) % 360
    dL, dC, dh = L2 - L1, C2p - C1p, h2 - h1
    if dh > 180: dh -= 360
    if dh < -180: dh += 360
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lb, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    hb = (h1 + h2 + 360) / 2 if abs(h1 - h2) > 180 else (h1 + h2) / 2
    T = 1 - .17 * math.cos(math.radians(hb - 30)) + .24 * math.cos(math.radians(2 * hb)) + .32 * math.cos(math.radians(3 * hb + 6)) - .2 * math.cos(math.radians(4 * hb - 63))
    SL = 1 + .015 * (Lb - 50) ** 2 / math.sqrt(20 + (Lb - 50) ** 2); SC = 1 + .045 * Cbp; SH = 1 + .015 * Cbp * T
    dt = 30 * math.exp(-((hb - 275) / 25) ** 2); RC = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    RT = -math.sin(math.radians(2 * dt)) * RC
    return math.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH))


hexa = lambda c: '#%02X%02X%02X' % tuple(c)
col = lambda c: Color(c[0] / 255, c[1] / 255, c[2] / 255)


# ---------------------------------------------------------------- revestimento
def amostrar(path):
    a = np.asarray(Image.open(path).convert('RGB')).reshape(-1, 3).astype(float)
    L = a.mean(1); out = {}
    for nome, p in [('escuro', 5), ('nucleo', 50), ('claro', 95)]:
        lo, hi = np.percentile(L, max(p - 3, 0)), np.percentile(L, min(p + 3, 100))
        out[nome] = tuple(int(round(v)) for v in a[(L >= lo) & (L <= hi)].mean(0))
    return out


tile = amostrar(TILE)
tile_mix = amostrar(TILE_MIX)
crop = Image.open(TILE).convert('RGB')
w = crop.size[0]
crop = crop.crop((0, 0, w // 2, w // 2)).resize((900, 900), Image.LANCZOS)  # ~2 x 2 peças
crop_path = O / '_fontes' / 'amostra_bleu_nuit.jpg'
crop.save(crop_path, quality=90)

for p in PROPOSTAS:
    p['hex'] = hexa(p['rgb'])
    p['L'] = round(lab(p['rgb'])[0])
    p['de_nucleo'] = round(de00(tile['nucleo'], p['rgb']), 1)
    p['de_claro'] = round(de00(tile['claro'], p['rgb']), 1)
for a in APOIO:
    a['hex'] = hexa(a['rgb'])

# ---------------------------------------------------------------- PDF
W, H = 420 * mm, 297 * mm
pdf = O / 'Paleta_Porta_Suvinil_Coral_A3.pdf'
tmp = O / 'Paleta.tmp.pdf'
c = canvas.Canvas(str(tmp), pagesize=(W, H))
INK = HexColor('#1d2a36'); MUTED = HexColor('#5f6b75'); RULE = HexColor('#c9cfd4')


def txt(x, y, s, size=9, bold=False, color=INK, font=None):
    c.setFillColor(color); c.setFont(font or ('Helvetica-Bold' if bold else 'Helvetica'), size); c.drawString(x, y, s)


def wrap(x, y, s, width, size=8.5, lead=11, color=INK):
    c.setFont('Helvetica', size); c.setFillColor(color)
    words, line = s.split(), ''
    for wd in words:
        t = (line + ' ' + wd).strip()
        if c.stringWidth(t, 'Helvetica', size) > width:
            c.drawString(x, y, line); y -= lead; line = wd
        else:
            line = t
    if line: c.drawString(x, y, line); y -= lead
    return y


def porta(x, y, h, rgb, fundo=True, fw=None):
    """Mini elevação da porta P02 R06 (694 x 2088) sobre o revestimento, altura h."""
    s = h / 2088
    if fundo:
        c.drawImage(ImageReader(str(crop_path)), x - 30 * s * 10, y - 4 * mm, width=694 * s + 60 * s * 10, height=h + 8 * mm, mask=None)
    c.setFillColor(col(rgb)); c.setStrokeColor(HexColor('#0b1620')); c.setLineWidth(.4)
    c.rect(x, y, 694 * s, h, fill=1, stroke=1)
    c.setFillColor(HexColor('#d8e0df')); c.setStrokeColor(HexColor('#9aa4a6'))
    cx, cy, r = x + 347 * s, y + 1550 * s, 200 * s
    c.circle(cx, cy, r, fill=1, stroke=1)
    p = c.beginPath(); p.circle(cx, cy, r)
    c.saveState(); c.clipPath(p, stroke=0, fill=0); c.setLineWidth(.12); c.setStrokeColor(HexColor('#8d979a'))
    step = 12.5 * s * 2
    k = -r
    while k <= r:
        c.line(cx + k, cy - r, cx + k, cy + r); c.line(cx - r, cy + k, cx + r, cy + k); k += step
    c.restoreState()
    c.setFillColor(HexColor('#b9b6ad'))  # níquel escovado
    c.rect(x + 40 * s, y + 850 * s, 18 * s, 300 * s, fill=1, stroke=0)


# Folha 1 ------------------------------------------------------------------
txt(18 * mm, 280 * mm, 'PORTA P02  ·  PALETA SUVINIL E CORAL PRÓXIMA AO GOUACHE BLEU NUIT BOLD', 17, True)
txt(18 * mm, 273 * mm, 'MaxHaus 81 · banheiro do térreo · 01/12/2026 · rev. 2: Suvinil e Coral, cores lidas nos sites oficiais; revestimento amostrado da textura oficial Portobello', 9, color=MUTED)

# revestimento
x0, y0 = 18 * mm, 150 * mm
c.drawImage(ImageReader(str(crop_path)), x0, y0, width=100 * mm, height=100 * mm)
txt(x0, y0 + 104 * mm, 'REVESTIMENTO · Portobello Gouache Bleu Nuit 15,5 × 15,5 BR Bold', 10, True)
sy = y0 - 22 * mm
for i, (k, rot) in enumerate([('escuro', 'tom escuro (5%)'), ('nucleo', 'tom central (50%)'), ('claro', 'tom claro (95%)')]):
    xx = x0 + i * 34 * mm
    c.setFillColor(col(tile[k])); c.rect(xx, sy, 32 * mm, 16 * mm, fill=1, stroke=0)
    txt(xx, sy - 5 * mm, rot, 8, True)
    txt(xx, sy - 9.5 * mm, '%s · L* %d' % (hexa(tile[k]), round(lab(tile[k])[0])), 8, color=MUTED)
wrap(x0, sy - 17 * mm, 'Peça esmaltada brilhante com variação de tom ("Bold"). O azul é muito escuro (L* 8 a 19) e levemente esverdeado. '
     'A mais próxima de catálogo é a Suvinil Estrela Intensa R671 (L* 25). Para igualar de verdade, a loja pode ler a cor de uma peça real '
     'com espectrofotômetro e formular a tinta sob medida (ver folha 2).', 100 * mm, 8.5, 11)

# propostas
px = 135 * mm
txt(px, 254 * mm, 'PROPOSTAS PARA A PORTA (esmalte acetinado) · quanto menor o ΔE00, mais próxima', 10, True)
cw = 53 * mm
for i, p in enumerate(PROPOSTAS):
    x = px + i * (cw + 2 * mm)
    yb = 120 * mm
    porta(x + 15 * mm, yb + 14 * mm, 100 * mm, p['rgb'])
    if p.get('rec'):
        c.setFillColor(HexColor('#1f6f43')); c.roundRect(x + 2 * mm, yb + 122 * mm, 34 * mm, 6 * mm, 2, fill=1, stroke=0)
        txt(x + 4 * mm, yb + 124 * mm, 'RECOMENDADA', 8, True, HexColor('#ffffff'))
    c.setFillColor(col(p['rgb'])); c.rect(x, yb - 4 * mm, cw - 2 * mm, 12 * mm, fill=1, stroke=0)
    txt(x + 2 * mm, yb + 1 * mm, '%s  %s' % (p['id'], p['nome']), 9, True, HexColor('#ffffff'))
    yy = yb - 10 * mm
    txt(x, yy, '%s %s' % (p['marca'], p['cod']) + (' · NCS S ' + p['ncs'] if p['ncs'] else ''), 8, True); yy -= 4.5 * mm
    txt(x, yy, 'RGB %s · %s · L* %d' % (','.join(map(str, p['rgb'])), p['hex'], p['L']), 7.8, color=MUTED); yy -= 4.5 * mm
    txt(x, yy, 'ΔE00: %.1f central · %.1f claro' % (p['de_nucleo'], p['de_claro']), 7.8, font='Helvetica', color=MUTED); yy -= 6 * mm
    wrap(x, yy, p['leitura'], cw - 4 * mm, 8.3, 10.5)

# apoio
ay = 52 * mm
txt(px, ay + 8 * mm, 'CORES DE APOIO', 10, True)
aw = 54 * mm
for i, a in enumerate(APOIO):
    x = px + i * (aw + 2 * mm)
    c.setFillColor(col(a['rgb'])); c.setStrokeColor(RULE); c.rect(x, ay - 14 * mm, aw - 2 * mm, 18 * mm, fill=1, stroke=1)
    txt(x, ay - 19 * mm, a['papel'], 7.5, color=MUTED)
    txt(x, ay - 23.5 * mm, a['nome'] + ('  ·  ' + a['cod'] if a['cod'] != '—' else ''), 8.5, True)
    txt(x, ay - 27.5 * mm, 'RGB %s · %s' % (','.join(map(str, a['rgb'])), a['hex']), 8, color=MUTED)

c.setStrokeColor(RULE); c.line(18 * mm, 16 * mm, 402 * mm, 16 * mm)
txt(18 * mm, 11 * mm, 'Cores na tela e no papel são aproximadas. Antes de decidir: comprar o "Teste Sua Cor" (200 ml) das finalistas, pintar uma placa de MDF de 30 × 30 cm e olhar ao lado de uma peça real, sob luz 2700 K.', 8, color=MUTED)
txt(18 * mm, 7 * mm, 'Fontes: suvinil.com.br/cores/<cor> (RGB/NCS) e coral.com.br/pt/paletas-de-cor/<cor> (HEX), lidos em 01/12/2026. ΔE00 calculado em sRGB/D65. Revestimento: média dos pixels da textura oficial, sem efeito do brilho da peça.', 8, color=MUTED)
c.showPage()

# Folha 2 ------------------------------------------------------------------
txt(18 * mm, 280 * mm, 'PORTA P02  ·  COMPARAÇÃO LADO A LADO E ESPECIFICAÇÃO DA PINTURA', 17, True)
txt(18 * mm, 273 * mm, 'Faixas pintadas sobre a amostra do revestimento · candidatas descartadas · produto recomendado', 9, color=MUTED)
# faixas sobre o revestimento
c.drawImage(ImageReader(str(crop_path)), 18 * mm, 160 * mm, width=200 * mm, height=100 * mm)
for i, p in enumerate(PROPOSTAS):
    c.setFillColor(col(p['rgb'])); c.rect(26 * mm + i * 38 * mm, 170 * mm, 30 * mm, 80 * mm, fill=1, stroke=0)
    txt(26 * mm + i * 38 * mm, 164 * mm, '%s %s' % (p['id'], p['nome']), 7.5, True, HexColor('#ffffff'))
# descartadas
txt(232 * mm, 254 * mm, 'TAMBÉM AVALIADAS E DESCARTADAS', 10, True)
yy = 246 * mm
for nome, cod, rgb, motivo in DESCARTADAS:
    c.setFillColor(col(rgb)); c.rect(232 * mm, yy - 2 * mm, 14 * mm, 8 * mm, fill=1, stroke=0)
    txt(250 * mm, yy + 2.5 * mm, '%s · %s · %s' % (nome, cod, hexa(rgb)), 8.2, True)
    txt(250 * mm, yy - 1.5 * mm, '%s · ΔE00 %.1f' % (motivo, de00(tile['nucleo'], rgb)), 8, color=MUTED)
    yy -= 11 * mm
# especificação
ey = 140 * mm
txt(18 * mm, ey, 'ESPECIFICAÇÃO DA PINTURA DA PORTA', 11, True); ey -= 8 * mm
spec = [
    'Produto: esmalte acetinado base água da marca escolhida (Suvinil: Esmalte Cor & Proteção Acetinado Base Água, listado nas páginas das cores; Coral: linha de esmaltes base água para madeira). Confirmar na loja que a cor sai no sistema tintométrico daquele produto.',
    'Por que acetinado: o revestimento é brilhante; o acetinado diferencia a porta sem refletir como a parede e esconde melhor as marcas de uso. Base água: pouco cheiro e secagem rápida dentro de casa.',
    'Preparação (folha em MDF hidrorresistente): lixar grão 220 a 320, limpar o pó, fundo/seladora para madeira e MDF indicada pela Suvinil, 2 a 3 demãos de esmalte com rolo de espuma ou pistola, lixa 400 entre demãos.',
    'Selar topo e base da folha (área molhada): a mesma seladora e o esmalte também nas bordas superior e inferior, antes de instalar.',
    'Quantidade: folha 0,694 × 2,088 m, duas faces + bordas ≈ 3,1 m² por demão. 3 demãos ≈ 9,3 m²: uma embalagem de 0,8 L cobre com folga; para a mesma cor nos batentes, comprar 2 × 0,8 L do mesmo lote.',
    'Alternativa de marcenaria: laca PU acetinada com a cor acertada por espectrofotômetro a partir da amostra escolhida ou de uma peça real do Gouache.',
]
for s in spec:
    ey = wrap(18 * mm, ey, '•  ' + s, 200 * mm, 9, 12) - 2 * mm
txt(232 * mm, 140 * mm, 'COMO CONSEGUIR AS PALETAS E A COR', 11, True)
ey2 = 132 * mm
for s_ in ['Leque digital: Suvinil (site e app, mais de 2.000 cores) e Coral (site, "Paletas de Cores" e "Coleções de Cores"). Bom para pré-seleção, mas a tela distorce azuis escuros.',
          'Leque físico: pedir numa loja de tintas com sistema tintométrico Suvinil ou Coral (costumam ter o leque para consulta no balcão) ou no SAC/canal profissional das marcas. Arquiteto/especificador tem atendimento próprio: vale pedir o kit pelo escritório.',
          'Amostras: Suvinil "Teste Sua Cor" (200 ml); Coral também tem amostras/pequenas embalagens na loja. Pintar uma placa 30 × 30 cm de cada finalista.',
          'Cor sob medida (o jeito de igualar ao Gouache): levar uma peça real do Bleu Nuit a uma loja com espectrofotômetro; a loja lê a cor e formula a tinta no sistema da marca. Pedir acabamento acetinado e conferir a primeira lata ao lado da peça.',
          'Recomendação: testar P1 (Suvinil R671) contra a cor sob medida lida da peça, e decidir na obra sob luz 2700 K.']:
    ey2 = wrap(232 * mm, ey2, '•  ' + s_, 170 * mm, 9, 12) - 2 * mm
c.setStrokeColor(RULE); c.line(18 * mm, 16 * mm, 402 * mm, 16 * mm)
txt(18 * mm, 11 * mm, 'Links das cores no arquivo Paleta_Porta_Suvinil_Coral.csv. Estudo de cor; não substitui amostra física.', 8, color=MUTED)
c.showPage(); c.save()
tmp.replace(pdf)

d = fitz.open(pdf)
for i, pg in enumerate(d):
    pg.get_pixmap(matrix=fitz.Matrix(1.6, 1.6)).save(str(O / ('Paleta_Porta_Suvinil_Coral_A3_%d.png' % (i + 1))))

with open(O / 'Paleta_Porta_Suvinil_Coral.csv', 'w', newline='', encoding='utf-8') as f:
    wcsv = csv.writer(f, delimiter=';')
    wcsv.writerow(['Grupo', 'ID', 'Nome', 'Marca_Codigo', 'NCS', 'RGB', 'HEX', 'L*', 'dE00_vs_tom_central', 'dE00_vs_tom_claro', 'URL', 'Leitura'])
    for p in PROPOSTAS:
        wcsv.writerow(['Proposta porta', p['id'], p['nome'], p['marca'] + ' ' + p['cod'], ('S ' + p['ncs']) if p['ncs'] else '', ','.join(map(str, p['rgb'])), p['hex'], p['L'], p['de_nucleo'], p['de_claro'], p['url'], p['leitura']])
    for a in APOIO:
        wcsv.writerow(['Apoio', '', a['nome'], a['cod'], a['ncs'], ','.join(map(str, a['rgb'])), a['hex'], round(lab(a['rgb'])[0]), '', '', a['url'], a['papel']])
    for nome, cod, rgb, motivo in DESCARTADAS:
        wcsv.writerow(['Descartada', '', nome, cod, '', ','.join(map(str, rgb)), hexa(rgb), round(lab(rgb)[0]), round(de00(tile['nucleo'], rgb), 1), '', '', motivo])
    for k, v in tile.items():
        wcsv.writerow(['Revestimento Bleu Nuit Bold', '', 'tom ' + k, '', '', ','.join(map(str, v)), hexa(v), round(lab(v)[0]), '', '', '', 'amostrado da textura oficial'])

json.dump(dict(revestimento=dict(bold=tile, bold_mix=tile_mix), propostas=PROPOSTAS, apoio=APOIO,
               descartadas=[dict(nome=n, cod=k, rgb=r, motivo=m) for n, k, r, m in DESCARTADAS]),
          open(O / '_fontes' / 'paleta.json', 'w'), ensure_ascii=False, indent=2)
print('ok', pdf)
