"""Porta P02 R06 — proposta azul com visor circular aramado, nas medidas da planta base (COMPAT-PB R00).

Muda em relação à R04/R05: vão 0,70 (era 0,80), abertura PARA DENTRO do banheiro em sentido horário
(visto em planta), dobradiças no batente norte (lado da bacia), puxador também na face interna,
ferragens em níquel escovado, cor da paleta Suvinil de 01/12/2026, batedor/limitador antes de ~85°.

Coordenadas de planta: as do R100 / COMPAT-PB (mm; x oeste→leste, y sul→norte).
Gera: Pranchas_P02_R06_A3.pdf (+PNG), Especificacoes_R06.json, LEIA-ME.md (na pasta acima de _fontes).
"""
import json, math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, Color
import fitz

O = Path(__file__).resolve().parent.parent
PAL = json.loads((O.parent / '2026-12-01_Paleta_Porta_Suvinil_Coral/_fontes/paleta.json').read_text())
COR = next(p for p in PAL['propostas'] if p['id'] == 'P1')
RGB = COR['rgb']

# ------------------------------------------------------------ geometria
VAO_W, VAO_H = 700.0, 2103.0          # vão livre (CPB-04: 0,70; altura como R04)
PAREDE = 100.0                         # espessura da parede no vão (CPB-04)
F_W, F_H, F_E = 694.0, 2088.0, 40.0   # folha usinada: vão − 2×3 mm; 3 mm topo; 12 mm piso
FOLGA_LAT, FOLGA_SUP, FOLGA_INF = 3.0, 3.0, 12.0
VISOR_D, VISOR_CX, VISOR_CZ = 400.0, F_W / 2, 1550.0
PUX_L, PUX_Z0, PUX_Z1, PUX_BORDA = 300.0, 850.0, 1150.0, 65.5   # eixo a 65,5 mm da borda livre
TRANQ_Z = 820.0
DOBR_Z = [290.0, 1040.0, 1790.0]
HINGE = (3672.0, 4184.0)               # face interna da parede, batente norte
COMPL = [(3672, 3384), (3772, 3484)]   # complemento de parede de 0,10 (lado sul)
BACIA = dict(cx=3221, cy=4430, rx=173, ry=252)   # contorno estimado da bacia (CPB-04, ±10 cm)


def angulo_contato():
    hx, hy = HINGE
    for th10 in range(600, 901):
        th = math.radians(th10 / 10)
        for t in range(0, int(F_W) + 1, 5):
            x, y = hx - t * math.sin(th), hy - t * math.cos(th)
            if ((x - BACIA['cx']) / BACIA['rx']) ** 2 + ((y - BACIA['cy']) / BACIA['ry']) ** 2 <= 1:
                return th10 / 10
    return 90.0


CONTATO = angulo_contato()
PARADA = math.floor(CONTATO - 4)


# ------------------------------------------------------------ desenho
W, H = 420 * mm, 297 * mm
INK = HexColor('#1d2a36'); MUTED = HexColor('#5f6b75'); RED = HexColor('#b3261e'); NIQ = HexColor('#b9b6ad')
BLUE = Color(*(v / 255 for v in RGB))
tmp = O / 'Pranchas.tmp.pdf'
c = canvas.Canvas(str(tmp), pagesize=(W, H))


def T(x, y, s, size=9, bold=False, color=INK, center=False, right=False):
    c.setFillColor(color); f = 'Helvetica-Bold' if bold else 'Helvetica'; c.setFont(f, size)
    (c.drawCentredString if center else c.drawRightString if right else c.drawString)(x, y, s)


def cab(titulo, sub):
    T(18 * mm, 280 * mm, 'MAXHAUS 81 | PORTA P02 | ' + titulo, 15, True)
    T(18 * mm, 272.5 * mm, sub, 9, color=MUTED)
    c.setStrokeColor(HexColor('#c9cfd4')); c.setLineWidth(.4); c.line(18 * mm, 16 * mm, 402 * mm, 16 * mm)
    T(18 * mm, 10.5 * mm, 'R06 · 01/12/2026 · base: planta da incorporadora (COMPAT-PB R00, CPB-04) · cotas em mm · estudo para fabricação: conferir vão em obra antes de cortar', 8, color=MUTED)
    T(402 * mm, 10.5 * mm, 'substitui R04/R05 (vão 0,80, abertura para fora)', 8, color=MUTED, right=True)


def cota_h(x0, x1, y, s, sc, off=6):
    c.setStrokeColor(MUTED); c.setLineWidth(.3)
    c.line(x0, y, x1, y); c.line(x0, y - 1.5 * mm, x0, y + 1.5 * mm); c.line(x1, y - 1.5 * mm, x1, y + 1.5 * mm)
    T((x0 + x1) / 2, y + 1.5 * mm, s, 8, center=True, color=MUTED)


def cota_v(x, y0, y1, s):
    c.setStrokeColor(MUTED); c.setLineWidth(.3)
    c.line(x, y0, x, y1); c.line(x - 1.5 * mm, y0, x + 1.5 * mm, y0); c.line(x - 1.5 * mm, y1, x + 1.5 * mm, y1)
    c.saveState(); c.translate(x - 2 * mm, (y0 + y1) / 2); c.rotate(90); T(0, 0, s, 8, center=True, color=MUTED); c.restoreState()


def elevacao(x, y, sc, face):
    """face 'ext' = vista do hall (leste→oeste): norte à direita. 'int' = vista do banheiro: norte à esquerda."""
    norte_dir = face == 'ext'
    X = lambda u: x + u * sc
    Z = lambda v: y + v * sc
    # vão e piso
    c.setStrokeColor(HexColor('#9aa4a6')); c.setLineWidth(.5)
    c.rect(X(-FOLGA_LAT), Z(0), VAO_W * sc, VAO_H * sc)
    c.setLineWidth(1.2); c.setStrokeColor(INK); c.line(X(-120), Z(0), X(F_W + 120), Z(0))
    # folha
    c.setFillColor(BLUE); c.setStrokeColor(HexColor('#0b1620')); c.setLineWidth(.5)
    c.rect(X(0), Z(FOLGA_INF), F_W * sc, F_H * sc, fill=1)
    # visor
    r = VISOR_D / 2
    c.setFillColor(HexColor('#d8e0df')); c.setStrokeColor(NIQ); c.setLineWidth(1)
    c.circle(X(VISOR_CX), Z(VISOR_CZ), r * sc, fill=1)
    p = c.beginPath(); p.circle(X(VISOR_CX), Z(VISOR_CZ), r * sc)
    c.saveState(); c.clipPath(p, stroke=0, fill=0); c.setLineWidth(.15); c.setStrokeColor(HexColor('#8d979a'))
    k = -r
    while k <= r:
        c.line(X(VISOR_CX + k), Z(VISOR_CZ - r), X(VISOR_CX + k), Z(VISOR_CZ + r))
        c.line(X(VISOR_CX - r), Z(VISOR_CZ + k), X(VISOR_CX + r), Z(VISOR_CZ + k)); k += 12.5
    c.restoreState()
    # lado das dobradiças e borda livre
    borda_dobr = F_W if norte_dir else 0.0
    borda_livre = F_W - borda_dobr
    c.setFillColor(NIQ)
    for z in DOBR_Z:
        u = borda_dobr - (6 if norte_dir else -6)
        c.rect(X(min(u, borda_dobr)) - (0 if not norte_dir else 0), Z(z - 40), 6 * sc, 80 * sc, fill=1, stroke=0)
    ux = borda_livre + (PUX_BORDA if borda_livre == 0 else -PUX_BORDA)
    c.roundRect(X(ux - 10), Z(PUX_Z0), 20 * sc, PUX_L * sc, 3 * sc, fill=1, stroke=0)
    if face == 'int':
        c.circle(X(ux), Z(TRANQ_Z - 90), 22 * sc, fill=1, stroke=0)
        T(X(ux) + (6 * mm if borda_livre == 0 else -6 * mm), Z(TRANQ_Z - 95), 'tranqueta', 7, color=MUTED, right=borda_livre != 0)
    # cotas
    cota_h(X(0), X(F_W), Z(-60), '%d' % F_W, sc)
    cota_h(X(-FOLGA_LAT), X(F_W + FOLGA_LAT), Z(-170), 'vão %d' % VAO_W, sc)
    cota_v(X(-140) if norte_dir else X(F_W + 160), Z(FOLGA_INF), Z(FOLGA_INF + F_H), '%d' % F_H)
    cota_v(X(-240) if norte_dir else X(F_W + 260), Z(0), Z(VISOR_CZ), 'eixo visor %d' % VISOR_CZ)
    xa = X(F_W + 60) if norte_dir else X(-60)
    T(xa, Z(VISOR_CZ), 'Ø%d' % VISOR_D, 8, color=MUTED, right=not norte_dir)
    T(xa, Z(PUX_Z0 + 150), 'puxador %d · eixo %d' % (PUX_L, (PUX_Z0 + PUX_Z1) / 2), 8, color=MUTED, right=not norte_dir)
    T(xa, Z(DOBR_Z[1]), '3 dobradiças %s' % ('à direita' if norte_dir else 'à esquerda'), 8, color=MUTED, right=not norte_dir)
    T(X(F_W / 2), Z(-245), 'FACE EXTERNA · vista do hall (norte à direita)' if face == 'ext' else 'FACE INTERNA · vista do banheiro (norte à esquerda)', 9, True, center=True)
    T(X(F_W / 2), Z(-300), 'empurrar para abrir' if face == 'ext' else 'puxar para abrir · dobradiças aparentes deste lado', 8, color=MUTED, center=True)


# ---- Folha 1: elevações
cab('R06 · ELEVAÇÕES 1:10', 'Proposta azul com visor circular aramado · folha %d × %d × %d · abre para dentro do banheiro, sentido horário · cor: Suvinil %s %s (P1 da paleta)' % (F_W, F_H, F_E, COR['nome'], COR['cod']))
sc = mm / 10
elevacao(70 * mm, 56 * mm, sc, 'ext')
elevacao(250 * mm, 56 * mm, sc, 'int')
c.setFillColor(BLUE); c.rect(360 * mm, 230 * mm, 40 * mm, 12 * mm, fill=1, stroke=0)
T(360 * mm, 225 * mm, 'Suvinil %s · %s' % (COR['cod'], COR['nome']), 8, True)
T(360 * mm, 221 * mm, 'RGB %s · %s · NCS S %s' % (','.join(map(str, RGB)), COR['hex'], COR['ncs']), 7.5, color=MUTED)
T(360 * mm, 217 * mm, 'outras opções: P2 Suvinil R672, P3 Coral Noite Ártica, P4 Coral Azul Mediterrâneo', 7.5, color=MUTED)
c.showPage()

# ---- Folha 2: planta
cab('R06 · PLANTA DO VÃO E GIRO 1:10', 'Dobradiças no batente norte (lado da bacia) · giro horário visto de cima · complemento de parede de 0,10 no lado sul · batedor antes do contato com a bacia')
s2 = mm / 10
ox, oy = 250 * mm, 60 * mm
P = lambda x, y: (ox + (x - HINGE[0]) * s2, oy + (y - 3384) * s2)
# paredes (leste do banheiro)
c.setFillColor(HexColor('#3a3a3a'))
for y0, y1 in [(3384 - 400, 3384), (4184, 4184 + 500)]:
    a, b = P(3672, y0), P(3772, y1); c.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], fill=1, stroke=0)
a, b = P(*COMPL[0]), P(*COMPL[1])
c.setFillColor(HexColor('#c0392b')); c.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], fill=1, stroke=0)
T(b[0] + 12 * mm, a[1] + 2 * mm, 'complemento de parede 100 (novo, NE-04)', 8, color=RED)
# folha fechada (tracejada) e aberta no ângulo de parada
c.setDash(2, 2); c.setStrokeColor(MUTED)
a, b = P(3672, 3484), P(3712, 4184); c.rect(a[0], a[1], b[0] - a[0], b[1] - a[1])
c.setDash()
hx, hy = P(*HINGE)
th = math.radians(PARADA)
def leaf_pt(t, off):
    x = HINGE[0] - t * math.sin(th) + off * math.cos(th)
    y = HINGE[1] - t * math.cos(th) - off * math.sin(th)
    return P(x, y)
pts = [leaf_pt(0, 0), leaf_pt(F_W, 0), leaf_pt(F_W, F_E), leaf_pt(0, F_E)]
p = c.beginPath(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close()
c.setFillColor(BLUE); c.setStrokeColor(INK); c.drawPath(p, fill=1, stroke=1)
# arco de giro (horário: do sul para o oeste)
c.setStrokeColor(HexColor('#2f80c2')); c.setLineWidth(.6)
R = F_W * s2
c.arc(hx - R, hy - R, hx + R, hy + R, 180, 90)
T(hx - R * 0.75, hy - R * 0.75 - 4 * mm, 'giro horário', 8, color=HexColor('#2f80c2'))
# bacia estimada
c.setStrokeColor(HexColor('#7a7a7a')); c.setLineWidth(.5)
bx, by = P(BACIA['cx'], BACIA['cy'])
c.ellipse(bx - BACIA['rx'] * s2, by - BACIA['ry'] * s2, bx + BACIA['rx'] * s2, by + BACIA['ry'] * s2)
T(bx, by, 'bacia (posição estimada', 7.5, center=True, color=MUTED); T(bx, by - 3.5 * mm, 'da CPB-04, ±10 cm)', 7.5, center=True, color=MUTED)
# batedor
st = leaf_pt(F_W - 60, F_E + 25)
c.setFillColor(RED); c.circle(st[0], st[1], 1.6 * mm, fill=1, stroke=0)
T(st[0] - 3 * mm, st[1] - 9 * mm, 'batedor: parar a ~%d° (contato estimado a ~%.0f°)' % (PARADA, CONTATO), 8, color=RED, right=True)
# cotas e rótulos
x0, _ = P(3800, 0)
cota_v(x0 + 8 * mm, P(0, 3484)[1], P(0, 4184)[1], 'vão %d' % VAO_W)
cota_v(x0 + 8 * mm, P(0, 3384)[1], P(0, 3484)[1], '')
cota_h(P(3672, 0)[0], P(3772, 0)[0], P(0, 3384 - 450)[1], '%d' % PAREDE, s2)
T(P(3772, 0)[0] + 18 * mm, P(0, 3850)[1], 'HALL / SALA', 10, True, color=MUTED)
T(P(3300, 0)[0], P(0, 3700)[1], 'BANHEIRO', 10, True, color=MUTED, center=True)
T(hx + 14 * mm, hy + 3 * mm, 'dobradiças (batente norte)', 8, color=INK)
T(P(3700, 0)[0], P(0, 4184 + 560)[1], 'N ↑', 10, True, color=RED)
# notas laterais
ny = 255 * mm
for s in ['Giro como a planta base: folha abre para DENTRO do banheiro, girando no sentido horário visto de cima.',
          'O vão passa de 0,80 para 0,70; o complemento de 0,10 fica no lado sul (perto do box).',
          'A folha aberta encosta na bacia pouco antes de 90° (estimativa: %.0f°). Prever batedor para parar a ~%d°.' % (CONTATO, PARADA),
          'Batedor recomendado: limitador de abertura aéreo (no topo da folha) ou batedor de piso colado com PU, sem furar a impermeabilização do piso.',
          'Ajustar a posição do batedor com a bacia escolhida instalada.',
          'Folga inferior de 12 mm sobre o porcelanato (ventilação); o perfil de transição inox fica sob a folha fechada.']:
    c.setFont('Helvetica', 9); c.setFillColor(INK)
    words, line = ('• ' + s).split(), ''
    for wd in words:
        t = (line + ' ' + wd).strip()
        if c.stringWidth(t, 'Helvetica', 9) > 150 * mm:
            c.drawString(20 * mm, ny, line); ny -= 4.6 * mm; line = wd
        else:
            line = t
    c.drawString(20 * mm, ny, line); ny -= 7 * mm
c.showPage()

# ---- Folha 3: especificação
cab('R06 · ESPECIFICAÇÃO E ORIENTAÇÕES', 'O que muda em relação à R04/R05 e o que confirmar antes de fabricar')
linhas = [
    ('Vão livre', '%d × %d mm (CPB-04). Parede de %d mm no vão.' % (VAO_W, VAO_H, PAREDE)),
    ('Folha', '%d × %d × %d mm (folgas: 3 mm laterais e topo, 12 mm no piso). Quadro maciço 28 mm + faces MDF hidrorresistente 6 mm.' % (F_W, F_H, F_E)),
    ('Abertura', 'Para DENTRO do banheiro, giro horário visto em planta; dobradiças no batente norte (lado da bacia). Antes: para fora.'),
    ('Visor', 'Circular Ø%d, centro a %d mm da borda e eixo a %d mm do piso. Vidro aramado incolor 6 mm, corte Ø396, baguete duplo usinado 13 × 12 na cor da folha + gaxeta EPDM 2 mm.' % (VISOR_D, VISOR_CX, VISOR_CZ)),
    ('Cor', 'Suvinil %s %s (RGB %s, NCS S %s), Esmalte Cor & Proteção Acetinado Base Água, 2 a 3 demãos sobre fundo para MDF; topo e base selados. Alternativas: P2 Suvinil R672, P3 Coral Noite Ártica, P4 Coral Azul Mediterrâneo, ou cor sob medida lida de uma peça do Gouache (paleta de 01/12).' % (COR['cod'], COR['nome'], ','.join(map(str, RGB)), COR['ncs'])),
    ('Puxador externo', '%d mm, eixo a %.1f mm da borda livre (lado sul), de %d a %d mm do piso. Níquel escovado.' % (PUX_L, PUX_BORDA, PUX_Z0, PUX_Z1)),
    ('Puxador interno (NOVO)', 'Com a porta abrindo para dentro, quem está no banheiro precisa PUXAR: puxador de %d mm também na face interna, montado em par passante com o externo. Níquel escovado.' % PUX_L),
    ('Tranqueta', 'Interna, botão fixo, eixo a %d mm do piso; externo liso, sem cilindro. Fecho rolete regulável no batente sul. Níquel escovado.' % TRANQ_Z),
    ('Dobradiças', '3 un. 3½" × 3" com anéis, eixos a %s mm do piso, no batente norte. Níquel escovado (antes: inox).' % ' / '.join('%d' % z for z in DOBR_Z)),
    ('Batedor', 'Parar a folha a ~%d° (contato com a bacia estimado em ~%.0f°). Limitador aéreo ou batedor de piso colado, sem furar a impermeabilização.' % (PARADA, CONTATO)),
]
y = 250 * mm
for k, v in linhas:
    T(20 * mm, y, k, 9.5, True)
    c.setFont('Helvetica', 9.5); c.setFillColor(INK)
    words, line, yy = v.split(), '', y
    for wd in words:
        t = (line + ' ' + wd).strip()
        if c.stringWidth(t, 'Helvetica', 9.5) > 300 * mm:
            c.drawString(80 * mm, yy, line); yy -= 4.8 * mm; line = wd
        else:
            line = t
    c.drawString(80 * mm, yy, line); y = yy - 8 * mm
T(20 * mm, y - 2 * mm, 'CONFIRMAR ANTES DE FABRICAR', 11, True, color=RED); y -= 10 * mm
for s in ['Vão real em obra. A CPB-04 fixou 0,70 entre alvenarias, e esta folha segue a convenção da R04 (folha = vão − 6 mm, batente embutido). Se o fornecedor usar batente comum (≈ 30 a 35 mm por lado), a folha de 0,70 da planta base pede vão de ≈ 0,77 a 0,78: decidir isso ANTES de levantar o complemento de parede.',
          'Modelo da bacia (ainda não definido): muda o ângulo de contato e a posição do batedor.',
          'Cor final: testar a amostra de P1 (Suvinil R671) contra uma cor sob medida lida de uma peça real do Gouache.',
          'O SKP integrado (2026-11-27_R100) ainda mostra a porta antiga (0,80, abrindo para fora): atualizar o modelo é um passo separado.']:
    c.setFont('Helvetica', 9.5); c.setFillColor(INK)
    words, line = ('• ' + s).split(), ''
    for wd in words:
        t = (line + ' ' + wd).strip()
        if c.stringWidth(t, 'Helvetica', 9.5) > 370 * mm:
            c.drawString(20 * mm, y, line); y -= 4.8 * mm; line = wd
        else:
            line = t
    c.drawString(20 * mm, y, line); y -= 7 * mm
c.showPage(); c.save()
pdf = O / 'Pranchas_P02_R06_A3.pdf'; tmp.replace(pdf)
d = fitz.open(pdf)
for i, pg in enumerate(d):
    pg.get_pixmap(matrix=fitz.Matrix(1.6, 1.6)).save(str(O / ('Pranchas_P02_R06_A3_%d.png' % (i + 1))))

spec = dict(revisao='R06 - 2026-12-01 - planta base (COMPAT-PB R00)', substitui=['R04 (11/11)', 'R05 (12/11)'],
            vao_livre_mm=dict(largura=VAO_W, altura=VAO_H, parede=PAREDE),
            folha_mm=dict(largura=F_W, altura=F_H, espessura=F_E, folga_lateral=FOLGA_LAT, folga_superior=FOLGA_SUP, folga_inferior=FOLGA_INF),
            abertura=dict(sentido='para dentro do banheiro', giro='horario visto em planta', dobradicas='batente norte (lado da bacia)',
                          eixo_dobradicas_planta_mm=HINGE, complemento_parede_mm=COMPL,
                          contato_bacia_graus_estimado=CONTATO, batedor_parada_graus=PARADA),
            visor=dict(tipo='circular', diametro_mm=VISOR_D, centro_horizontal_mm=VISOR_CX, eixo_piso_mm=VISOR_CZ,
                       vidro='aramado incolor 6 mm, corte Ø396', fixacao='baguete duplo 13x12 na cor da folha + EPDM 2 mm'),
            ferragens=dict(acabamento='niquel escovado', puxador_externo_mm=PUX_L, puxador_interno_mm=PUX_L, puxador_z_mm=[PUX_Z0, PUX_Z1],
                           puxador_eixo_borda_livre_mm=PUX_BORDA, tranqueta_eixo_mm=TRANQ_Z, dobradicas=dict(qtd=3, medida='3.1/2 x 3 pol', eixos_mm=DOBR_Z)),
            cor=dict(fabricante='Suvinil', nome=COR['nome'], codigo=COR['cod'], rgb=RGB, hex=COR['hex'], ncs='S ' + COR['ncs'],
                     produto='Esmalte Suvinil Cor & Protecao Acetinado Base Agua', alternativas=['Suvinil R672 Oceano Profundo', 'Coral Noite Artica', 'Coral Azul Mediterraneo', 'sob medida por espectrofotometro']),
            pendencias=['vao real e tipo de batente (0,70 entre alvenarias x 0,77-0,78 com batente comum)', 'modelo da bacia', 'cor final por amostra fisica', 'atualizar SKP R100'])
(O / 'Especificacoes_R06.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2))
print('contato', CONTATO, 'parada', PARADA)
