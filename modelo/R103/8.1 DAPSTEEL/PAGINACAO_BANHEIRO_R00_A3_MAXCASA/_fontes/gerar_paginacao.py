"""MaxHaus 81 · Banheiro do térreo · Paginação PG-R00 (01/12/2026) sobre o executivo final EB-R02.

Regra do usuário: em nenhuma peça o corte passa de 40% do azulejo → toda peça cortada fica com
≥ 60% da medida (Gouache Bleu Nuit 155 × 155 → ≥ 93 mm). Rejunte epóxi 2 mm → módulo 157 mm.
Fiadas contínuas em volta do banheiro; colunas otimizadas parede a parede.

Detalhes que tornam a regra possível (sem mexer na planta final):
- forro +2330: a última fiada sobe ~15 mm acima do forro (corte escondido);
- espelho fixado sobre o azulejo inteiro (sem faixa sem revestimento);
- guarnição de 50 mm na cor da porta (R671), face do banheiro, cobre o corte sobre a verga;
- nicho alinhado às juntas: 3 fiadas inteiras (+1048 a +1519).
Exceção que a geometria impõe: P5 (1432 mm) → peças de 87 mm nos dois cantos (56%).

Piso Confete WH 100 × 100: ralo linear de 900 encostado na AT-B (sem tira de 50), box em 2 peças,
piso seco 712 + 712 × 637 + 1000; plano de corte de 6 placas + 1 reserva.

Gera DWG (layouts A3, selo MAXCASA) + DXF + PDF via cadcraft-cli.
"""
import math, json, sys, os, subprocess, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadsheet import Doc, View, LAYERS
import cad as K

O = Path(__file__).resolve().parent.parent
NOME = 'MaxHaus81_Banheiro_Paginacao_PG-R00'
REV, DATA = 'PG-R00', '01/12/2026'
T, J = 155.0, 2.0
M = T + J
MIN = 0.6 * T                    # 93 mm
FORRO = 2330.0
SEL = 3.0                         # junta de selante entre piso e parede
F0 = 130.0                        # primeira fiada (84%): com o box a -25, chega a 155 junto ao ralo
GUARN = 70.0                      # guarnição da porta (face do banheiro)


# ------------------------------------------------------------------ fiadas (globais)
def fiadas():
    rows = [(SEL, SEL + F0)]
    z = SEL + F0 + J
    while z < FORRO:
        rows.append((z, z + T))
        z += M
    return rows


ROWS = fiadas()
NICHO = (ROWS[7][0], ROWS[9][1])          # fundo e topo do nicho coincidem com juntas (3 fiadas)


def colunas(W, segs):
    """offset das juntas que maximiza a menor peça nas bordas (segmentos com azulejo); desempate: simetria."""
    best = None
    for o2 in range(0, int(2 * M)):
        off = o2 / 2
        m, ok = 1e9, True
        for a, b in segs:
            js = [off + k * M for k in range(-30, 40) if a + 0.5 < off + k * M < b - 0.5]
            ed = [a] + [x for j in js for x in (j - J / 2, j + J / 2)] + [b]
            ps = [ed[i + 1] - ed[i] for i in range(0, len(ed), 2)]
            if any(p > T + 0.01 for p in ps): ok = False; break
            m = min(m, ps[0], ps[-1])
        if not ok: continue
        js = [off + k * M for k in range(-30, 40) if 0.5 < off + k * M < W - 0.5]
        ed = [0] + [x for j in js for x in (j - J / 2, j + J / 2)] + [W]
        cols = [(ed[i], ed[i + 1]) for i in range(0, len(ed), 2)]
        sim = abs((cols[0][1] - cols[0][0]) - (cols[-1][1] - cols[-1][0]))
        key = (round(m, 1), -sim)
        if best is None or key > best[0]: best = (key, off, cols)
    return best[0][0], best[2]


FACES = [
    dict(id='P3', nome='P3 · PAREDE DA BANCADA (oeste)', vista='vista de leste · sul à esquerda', W=1661.0, segs=[(0, 1661)],
         fant=[('rect', (20, 740), (1661, 880), 'bancada Linho +880'), ('rect', (20, 200), (1661, 240), 'prateleira Tauari'),
               ('rect', (40, 1340), (1640, 2240), 'espelho 1600 × 900 sobre o azulejo')]),
    dict(id='P5', nome='P5 · PAREDE DO VASO (norte)', vista='vista de sul · oeste à esquerda', W=1432.0, segs=[(0, 1432)],
         fant=[('rect', (791, 0), (1181, 780), 'bacia'), ('rect', (709, 990), (1259, 1360), 'toalheiro Aiello'),
               ('rect', (0, 740), (400, 880), 'bancada')]),
    dict(id='P4', nome='P4 · PAREDE DA PORTA (leste)', vista='vista de oeste · norte à esquerda', W=2561.0,
         segs=[(0, 661), (1361, 2561), (0, 2561)], porta=(661.0, 1361.0, 2110.0),
         fant=[('rect', (105, 600), (255, 700), 'papeleira +650'), ('line', (1645, 0), (1645, 2100), 'vidro do box')]),
    dict(id='P1', nome='P1 · FUNDO DO BOX (sul)', vista='vista de norte · leste à esquerda', W=1176.0, segs=[(0, 1176)], nicho=True, fant=[]),
    dict(id='P2', nome='P2 · FACE DA AT-B NO BOX', vista='vista de leste · sul à esquerda', W=900.0, segs=[(0, 900)],
         fant=[('rect', (628, 1060), (658, 1140), 'comando +1100')]),
    dict(id='P6', nome='P6 · RETORNO DA AT-B', vista='vista de norte', W=256.0, segs=[(0, 256)], fant=[]),
]
for f in FACES:
    f['min'], f['cols'] = colunas(f['W'], f['segs'])


def pecas(f):
    """lista de peças (u0,u1,z0,z1, tipo) com tipo ∈ inteira | corte | excecao; z acima do forro é escondido."""
    out = []
    for (u0, u1) in f['cols']:
        for (z0, z1) in ROWS:
            if 'porta' in f:
                a, b, h = f['porta']
                if u1 > a and u0 < b and z0 < h:
                    partes = [(u0, min(u1, a)), (max(u0, b), u1)]
                    for p0, p1 in partes:
                        if p1 - p0 > 0.5:
                            w_ = p1 - p0
                            tp = 'excecao' if w_ < MIN - 0.5 else ('corte' if (w_ < T - 0.5 or z1 - z0 < T - 0.5) else 'inteira')
                            out.append((p0, p1, z0, z1, tp))
                    if z1 > h:
                        out.append((max(u0, a), min(u1, b), h, z1, 'oculta'))
                    continue
            if f.get('nicho') and z0 >= NICHO[0] - 0.1 and z1 <= NICHO[1] + 0.1:
                continue
            w, hgt = u1 - u0, min(z1, FORRO) - z0
            if hgt <= 0: continue
            cortada = w < T - 0.5 or (z1 - z0) < T - 0.5
            exc = w < MIN - 0.5 or (z1 <= FORRO and (z1 - z0) < MIN - 0.5)
            out.append((u0, u1, z0, z1, 'excecao' if exc else ('corte' if cortada else 'inteira')))
    return out


# peças sobre a porta: a fiada que cruza a verga é cortada atrás da guarnição (escondida)
def resumo():
    tot = dict(inteira=0, corte=0, excecao=0)
    por = {}
    for f in FACES:
        c = dict(inteira=0, corte=0, excecao=0)
        for p in pecas(f): c['corte' if p[4] == 'oculta' else p[4]] += 1
        por[f['id']] = c
        for k in c: tot[k] += c[k]
    # nicho: fundo 3 fiadas × colunas da P1; base/teto 118 × colunas; laterais 118 × 3
    p1 = next(f for f in FACES if f['id'] == 'P1')
    nc = len(p1['cols'])
    nicho = dict(fundo=3 * nc, base_teto=2 * nc, laterais=6)
    por['N'] = dict(inteira=3 * sum(1 for a, b in p1['cols'] if b - a > T - 0.5), corte=3 * sum(1 for a, b in p1['cols'] if b - a <= T - 0.5) + 2 * nc + 6, excecao=0)
    for k in por['N']: tot[k] += por['N'][k]
    return por, tot


POR, TOT = resumo()
N_AZ = TOT['inteira'] + TOT['corte'] + TOT['excecao']
COMPRA = math.ceil(N_AZ * 1.10)
CAIXAS = math.ceil(COMPRA / 35)

# ------------------------------------------------------------------ piso
XW, XE, YS, YN, GLASS = 2240.0, 3672.0, 2284.0, 4845.0, 3200.0
FOLGA, JP = 3.0, 2.0
RALO = (2496.0, 2586.0, YS + 8, GLASS - 8)          # ralo linear 900 encostado na AT-B
PISO = []
# piso seco: 2 colunas de 712, linhas 637 (sul) + 1000 (norte)
cx = [XW + FOLGA, XW + FOLGA + 712, XW + FOLGA + 712 + JP, XE - FOLGA]
cy = [GLASS + 4, YN - FOLGA - 1000 - JP, YN - FOLGA - 1000, YN - FOLGA]
for i, (x0, x1) in enumerate(((cx[0], cx[1]), (cx[2], cx[3]))):
    PISO.append(('S%d' % (i + 1), x0, x1, cy[0], cy[1]))
    PISO.append(('S%d' % (i + 3), x0, x1, cy[2], cy[3]))
# box: 2 peças entre o ralo e a parede leste
bx0, bx1 = RALO[1] + FOLGA, XE - FOLGA
bm = (bx1 - bx0 - JP) / 2
PISO.append(('B1', bx0, bx0 + bm, YS + FOLGA, GLASS - 4))
PISO.append(('B2', bx0 + bm + JP, bx1, YS + FOLGA, GLASS - 4))
PISO.append(('V1', XE, 3748.0, 3484.0 + FOLGA, 4184.0 - FOLGA))          # soleira no vão (sob a folha)

# ================================================================== desenho
d = Doc()
OBRA = 'MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor'
END = 'Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP'
CLIENTE = 'Giovany Belo do Nascimento'
PROJ = 'Paginação do banheiro · PG-R00 · final'
REVS = [('PG-R00', '01/12', 'Paginação final: paredes Gouache 155 com corte ≤ 40% e piso Confete 100 × 100 (sobre o EB-R02).')]


def folha(code, title, sub, scale, legenda=None):
    s = d.sheet(code, title, sub, scale)
    if legenda:
        y = 268
        d.text(s, d.P(s, 305, y), 'LEGENDA', 2.6, bold=True); y -= 6
        for L, t, fill in legenda:
            if fill:
                v_ = View(d, s, (0, 0), (305, y - 0.6)); k = s['scale']
                v_.poly_fill([(0, 0), (13 * k, 0), (13 * k, 3 * k), (0, 3 * k)], L)
            else:
                d.line(s, d.P(s, 305, y + 0.8), d.P(s, 318, y + 0.8), L)
            d.text(s, d.P(s, 321, y), t, 2.0); y -= 5.0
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


def elevacao(s, f, at):
    v = View(d, s, (-250, -260), at)
    W = f['W']
    for (u0, u1, z0, z1, tp) in pecas(f):
        zt = min(z1, FORRO)
        if tp in ('corte', 'excecao'):
            v.poly_fill([(u0, z0), (u1, z0), (u1, zt), (u0, zt)], 'PG-EXCECAO-F' if tp == 'excecao' else 'PG-CORTE-F')
        v.rect((u0, z0), (u1, zt), 'PG-CORTE' if tp != 'inteira' else 'PG-INTEIRA')
        if tp == 'oculta': v.rect((u0, z0), (u1, zt), 'PG-OCULTO')
    v.rect((0, 0), (W, FORRO), 'PG-ABERT')
    v.line((-120, FORRO), (W + 120, FORRO), 'F-FORRO'); v.text((W + 130, FORRO - 15), 'forro +2330', 1.6, 'TXT-NOTA')
    v.line((-120, 0), (W + 120, 0), 'A-CORTE')
    if 'porta' in f:
        a, b, h = f['porta']
        g = GUARN
        for pts in ([(a - g, 0), (a, 0), (a, h), (a - g, h + g)], [(b, 0), (b + g, 0), (b + g, h + g), (b, h)], [(a - g, h + g), (a, h), (b, h), (b + g, h + g)]):
            v.poly_fill(pts, 'PG-GUARN')
        v.rect((a, 0), (b, h), 'PG-ABERT')
        v.text(((a + b) / 2, 1100), 'P02 0,70 × 2,10', 2.0, 'TXT', 'C', bold=True)
        v.text(((a + b) / 2, 980), 'guarnição %d R671' % GUARN, 1.7, 'TXT-NOTA', 'C')
    if f.get('nicho'):
        v.rect((0, NICHO[0]), (W, NICHO[1]), 'PG-ABERT')
        v.text((W / 2, (NICHO[0] + NICHO[1]) / 2 + 20), 'NICHO %d × %d' % (W, NICHO[1] - NICHO[0]), 2.0, 'TXT', 'C', bold=True)
        v.text((W / 2, (NICHO[0] + NICHO[1]) / 2 - 60), '+%d a +%d · 3 fiadas inteiras' % (NICHO[0], NICHO[1]), 1.7, 'TXT-NOTA', 'C')
    for kind, a, b, t in f['fant']:
        if kind == 'rect': v.rect(a, b, 'A-OCULTO'); v.text(((a[0] + b[0]) / 2, b[1] + 25), t, 1.5, 'TXT-NOTA', 'C')
        else: v.line(a, b, 'A-OCULTO'); v.text((a[0] + 20, 1900), t, 1.5, 'TXT-NOTA', rot=90)
    # cotas: colunas (topo) e fiadas (esquerda)
    for (u0, u1) in f['cols']:
        v.text(((u0 + u1) / 2, ROWS[-1][1] + 50), '%d' % round(u1 - u0), 1.5, 'PG-CORTE' if u1 - u0 < T - 0.5 else 'COTA', 'C', rot=90 if W > 1300 else 0)
    for i, (z0, z1) in enumerate(ROWS):
        if i in (0, len(ROWS) - 1) or z0 in (NICHO[0],) or z1 in (NICHO[1],):
            v.text((-40, (z0 + min(z1, FORRO)) / 2 - 15), ('%d' % round(z1 - z0)) if i < len(ROWS) - 1 else '%d*' % round(FORRO - z0), 1.5, 'COTA', 'R')
    v.dim((0, 0), (W, 0), -150, '%d' % W)
    v.text((W / 2, -240), f['nome'], 2.4, 'TXT', 'C', bold=True)
    v.text((W / 2, -300), f['vista'] + ' · menor peça %d mm (%d%%)' % (round(f['min']), round(f['min'] / T * 100)), 1.7, 'TXT-NOTA', 'C')


LEG = [('PG-INTEIRA', 'peça inteira 155 × 155', False), ('PG-CORTE-F', 'peça cortada (≥ 93 mm, corte ≤ 40%)', True),
       ('PG-EXCECAO-F', 'exceção imposta pela medida (P5)', True), ('PG-OCULTO', 'acima do forro (escondido)', False),
       ('PG-GUARN', 'guarnição 70 mm R671 (porta)', True), ('A-OCULTO', 'peças da obra em projeção', False)]

# ------------------------------------------------------------------ PG-00 capa
s = folha('PG-00', 'Paginação do banheiro · regra e índice', 'Gouache Bleu Nuit 15,5 × 15,5 BR Bold nas paredes, rejunte epóxi 2 mm · Confete WH 100 × 100 no piso · sobre o executivo final EB-R02', 20)
notas(s, 30, 262, [
    'REGRA: em nenhuma peça o corte passa de 40% do azulejo. Toda peça cortada fica com pelo menos 60% da medida: 93 mm no Gouache de 155.',
    'Módulo 157 mm (155 + junta 2). Fiadas contínuas em volta do banheiro: junta de selante de 3 mm no encontro com o piso, primeira fiada de %d mm (%d%%; no box chega a 155 junto ao ralo, a -25) e fiadas inteiras até o forro. Colunas calculadas parede a parede.' % (F0, round(F0 / T * 100)),
    'Para a regra valer sem mudar a planta final, a execução segue quatro detalhes:',
    '1) Forro +2330: a fiada do topo é inteira (+%d a +%d) e encosta no forro; não há tira sob o forro.' % (ROWS[-1][0], ROWS[-1][1]),
    '2) Espelho 1600 × 900 fixado sobre o azulejo inteiro (parede toda revestida); as fitas F1/F2 ficam no perfil do espelho.',
    '3) Porta P02: guarnição de 70 mm na cor R671 na face do banheiro; ela cobre o corte da fiada que cruza a verga (+2110), que sem ela seria uma tira de %d mm. Acima da guarnição a fiada é inteira.' % round(ROWS[-2][1] - 2110),
    '4) Nicho alinhado às juntas: 3 fiadas inteiras, de +%d a +%d (%d mm de altura, antes 400 entre +1098 e +1498).' % (NICHO[0], NICHO[1], NICHO[1] - NICHO[0]),
    'EXCEÇÃO: a P5 (parede do vaso) tem 1432 mm. Com junta de 2 mm, a melhor solução são peças de 87 mm nos dois cantos (56%, corte de 44%). Nenhum arranjo chega a 93. Atenua: assentar a P5 primeiro, entrando por trás das peças da P3 e da P4 nos cantos (≈ 97 mm físicos).',
    'PISO: Confete WH 100 × 100, junta 2, folga 3. Ralo linear de 900 encostado na AT-B (de parede a vidro), para não sobrar tira entre o ralo e a parede. Box em plano único caindo para o ralo: sem cortes diagonais.',
], w=255, h=2.4, titulo='REGRAS E DECISÕES DA PAGINAÇÃO')
tabela(s, 30, 120, [22, 150, 25], [('Folha', 'Conteúdo', 'Escala'),
    ('PG-01', 'Paredes P3 (bancada) e P5 (vaso)', '1:15'), ('PG-02', 'Parede P4 (porta)', '1:15'),
    ('PG-03', 'Box: P1 (fundo com nicho), P2 e P6 (área técnica) e peças do nicho', '1:15'),
    ('PG-04', 'Piso: paginação, níveis e plano de corte das placas', '1:20 · 1:50'),
    ('PG-05', 'Quantitativos e sequência de assentamento', '—')], 2.4, 'ÍNDICE')
tabela(s, 30, 70, [40, 30, 30, 30, 40], [('Resumo', 'inteiras', 'cortadas', 'exceção', 'compra (+10%)'),
    ('Gouache 155', TOT['inteira'], TOT['corte'], TOT['excecao'], '%d peças · %d caixas*' % (COMPRA, CAIXAS)),
    ('Confete 100', '—', '7 peças', '—', '6 placas + 1 reserva = 4 caixas de 2')], 2.4, 'QUANTIDADES')
d.text(s, d.P(s, 30, 38), '* caixa de 35 peças (0,84 m²): confirmar na loja. Cada peça cortada consome um azulejo: as sobras (< 62 mm) não servem.', 2.0, 'TXT-NOTA')

# ------------------------------------------------------------------ PG-01 P3 + P5
s = folha('PG-01', 'Paginação · P3 (bancada) e P5 (vaso)', 'Peças com a medida real das colunas (topo) e das fiadas de borda (esquerda) · fiada do topo inteira, encostada no forro', 15, LEG)
elevacao(s, FACES[0], (32, 52)); elevacao(s, FACES[1], (170, 52))
notas(s, 305, 180, ['P3: parede inteira revestida, inclusive atrás do espelho e da bancada. Furos do espelho e da prateleira nas juntas.',
                    'P5: exceção de 87 mm nos cantos (ver PG-00). Toalheiro e caixa T20: furar nas juntas.'], w=96, titulo='NOTAS')
# ------------------------------------------------------------------ PG-02 P4
s = folha('PG-02', 'Paginação · P4 (parede da porta)', 'Guarnição de 70 mm R671 no contorno do vão (face do banheiro) esconde o corte da verga · vidro do box em projeção', 15, LEG)
elevacao(s, FACES[2], (40, 52))
notas(s, 305, 180, ['Fiada que cruza a verga (+2110): cortada atrás da guarnição de 70; a fiada visível acima é inteira.',
                    'Batentes do vão (retornos de 100) pintados na cor da porta, como no executivo.'], w=96, titulo='NOTAS')
# ------------------------------------------------------------------ PG-03 box
s = folha('PG-03', 'Paginação · box: P1, P2, P6 e nicho', 'Fundo do box com nicho alinhado às juntas · faces da área técnica · quina externa da AT-B com perfil de canto níquel', 15, LEG)
elevacao(s, FACES[3], (32, 52)); elevacao(s, FACES[4], (140, 52)); elevacao(s, FACES[5], (230, 52))
p1 = FACES[3]
tabela(s, 305, 226, [24, 56, 12], [('Nicho', 'peças (L × A)', 'qtd'),
    ('fundo N1', ' / '.join('%d' % round(b - a) for a, b in p1['cols']) + ' × 155', 3 * len(p1['cols'])),
    ('base N4', 'colunas da P1 × 118', len(p1['cols'])), ('teto N5', 'colunas da P1 × 118', len(p1['cols'])),
    ('laterais N2/N3', '118 × 155', 6)], 1.8, 'NICHO · 118 DE FUNDO')
notas(s, 305, 190, ['Nicho de 118 de fundo: a parede sul tem 100 → executar o fundo com a parede do closet (NE-06) ou reduzir o fundo (manter as fiadas).',
                    'Base do nicho com caimento para o box. Quina externa da AT-B (P2/P6): perfil de canto em níquel escovado.',
                    'Fiada de baixo no box acompanha o caimento (-10 a -25): peça de 140 a 155, cortada inclinada.'], w=96, titulo='NOTAS')

# ------------------------------------------------------------------ PG-04 piso
s = folha('PG-04', 'Paginação do piso · Confete WH 100 × 100', 'Junta 2, folga 3 nas paredes · ralo linear 900 encostado na AT-B · box em plano único para o ralo · plano de corte de 6 placas', 20,
          [('PG-PECA', 'peça de porcelanato', False), ('PG-CORTE-F', 'peça do box (abaixo de 60%)', True), ('P-CAIMENTO', 'caimento e níveis', False), ('A-OCULTO', 'louças e bancada em projeção', False)])
v = View(d, s, (1950, 2050), (25, 40))
for a, b in [((2140, 2184), (2240, 5065)), ((2140, 2184), (3772, 2284)), ((2140, 4845), (3772, 5065)), ((3672, 2184), (3772, 3384)), ((3672, 3384), (3772, 3484)), ((3672, 4184), (3772, 5065))]:
    v.poly_fill([a, (b[0], a[1]), b, (a[0], b[1])], 'A-PAREDE-POCHE'); v.rect(a, b, 'A-PAREDE')
v.rect((2240, 2284), (2496, 3184), 'A-AT'); v.text((2368, 2700), 'AT-B', 2.0, 'TXT-NOTA', 'C', rot=90)
for nm, x0, x1, y0, y1 in PISO:
    if nm.startswith('B'): v.poly_fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'PG-CORTE-F')
    v.rect((x0, y0), (x1, y1), 'PG-PECA')
    v.text(((x0 + x1) / 2, (y0 + y1) / 2 + 30), nm, 2.6, 'TXT', 'C', bold=True)
    v.text(((x0 + x1) / 2, (y0 + y1) / 2 - 60), '%d × %d' % (round(x1 - x0), round(y1 - y0)), 1.8, 'TXT-NOTA', 'C', rot=90 if nm == 'V1' else 0)
v.rect((RALO[0], RALO[2]), (RALO[1], RALO[3]), 'H-ESG'); v.text(((RALO[0] + RALO[1]) / 2, 2750), 'RALO LINEAR 900 × 90', 1.7, 'H-ESG', 'C', rot=90)
v.line((2240, GLASS), (3672, GLASS), 'A-VIDRO'); v.text((3300, GLASS + 25), 'vidro do box', 1.6, 'TXT-NOTA')
v.rect((2721, 3630), (2821, 3730), 'H-ESG'); v.text((2771, 3540), 'R2', 1.7, 'H-ESG', 'C')
v.circle((3255, 4419), 55, 'A-OCULTO'); v.text((3255, 4300), 'esgoto bacia', 1.5, 'TXT-NOTA', 'C')
v.rect((2240, 3204), (2640, 4845), 'A-OCULTO')
v.line((3752, 3484), (3752, 4184), 'A-PORTA'); v.text((3790, 3500), 'perfil inox 3 (sob a folha)', 1.5, 'TXT-NOTA', rot=90)
for p, t in (((3300, 4600), '±0'), ((3550, 2350), '-10'), ((2640, 2350), '-25'), ((2900, 3700), '-6 R2')):
    v.text(p, t, 2.2, 'P-CAIMENTO', 'C', bold=True)
v.line((3550, 2750), (2700, 2750), 'P-CAIMENTO'); v.line((2700, 2750), (2760, 2780), 'P-CAIMENTO'); v.line((2700, 2750), (2760, 2720), 'P-CAIMENTO')
v.text((3100, 2790), '1,5% (plano único)', 1.6, 'P-CAIMENTO', 'C')
# plano de corte das placas (1:50)
vp = View(d, s, (0, 0), (175, 150), detail_scale=50)
placas = [[('S3', 712, 1000), ('V1', 76, 694)], [('S4', 712, 1000)], [('S1', 712, 636)], [('S2', 712, 636)], [('B1', 539, 909)], [('B2', 539, 909)], [('reserva', 0, 0)]]
for i, pl_ in enumerate(placas):
    ox, oy = (i % 4) * 1150, -(i // 4) * 1250
    vp.rect((ox, oy), (ox + 1000, oy + 1000), 'PG-INTEIRA')
    x = ox
    for nm, w, h in pl_:
        if w:
            vp.rect((x, oy), (x + w, oy + h), 'PG-PECA'); vp.text((x + w / 2, oy + h / 2), nm, 1.6, 'TXT', 'C', bold=True)
            x += w + 3
    vp.text((ox + 500, oy - 120), 'placa %d' % (i + 1) if i < 6 else 'placa 7 · reserva', 1.6, 'TXT-NOTA', 'C')
d.text(s, d.P(s, 175, 180), 'PLANO DE CORTE DAS PLACAS · 1:50', 2.4, bold=True)
tabela(s, 175, 112, [14, 36, 70], [('Peça', 'L × C', 'Onde'),
    ('S1/S2', '712 × %d' % round(cy[1] - cy[0]), 'piso seco, lado do box (%d%%)' % round((cy[1] - cy[0]) / 10)), ('S3/S4', '712 × 1000', 'piso seco, lado da bacia'),
    ('B1/B2', '%d × %d' % (round(bm), round(GLASS - 4 - YS - FOLGA)), 'box, entre o ralo e a parede leste'), ('V1', '76 × 694', 'soleira no vão, sob a folha (perfil inox)')], 1.9, 'PEÇAS')
notas(s, 175, 78, ['Box: a largura livre de 1086 entre o ralo e a parede leste não cabe em uma placa; a divisão simétrica dá %d (54%%), a melhor possível. É a única peça de piso abaixo de 60%%, fora a soleira V1.' % round(bm),
                   'Ralo linear: comprar com 900 (de parede a vidro). Com 720, sobram tiras de ~90 nas pontas.',
                   'R2 e o esgoto da bacia caem no meio das peças, longe das juntas.'], w=106, titulo='NOTAS')

# ------------------------------------------------------------------ PG-05 quantitativos
s = folha('PG-05', 'Quantitativos e sequência de assentamento', 'Contagem peça a peça desta paginação (inclui a fiada escondida acima do forro e o nicho)', 20)
linhas = [('Face', 'inteiras', 'cortadas', 'exceção', 'menor peça')]
for f in FACES:
    c = POR[f['id']]; linhas.append((f['id'], c['inteira'], c['corte'], c['excecao'], '%d mm' % round(f['min'])))
linhas.append(('Nicho', POR['N']['inteira'], POR['N']['corte'], 0, '118 mm'))
linhas.append(('TOTAL', TOT['inteira'], TOT['corte'], TOT['excecao'], ''))
tabela(s, 30, 255, [30, 25, 25, 25, 30], linhas, 2.4, 'GOUACHE BLEU NUIT 155 × 155 · PEÇAS')
tabela(s, 30, 190, [70, 100], [('Compra', 'Valor'),
    ('Azulejos na paginação', '%d (1 azulejo por peça; sobras < 62 mm não reaproveitam)' % N_AZ),
    ('+10% de perda', '%d peças' % COMPRA), ('Caixas de 35 (0,84 m²)', '%d caixas (conferir peças por caixa na loja)' % CAIXAS),
    ('Confete 100 × 100', '6 placas + 1 reserva = 7 → 4 caixas de 2'),
    ('Rejunte epóxi Cobalto', 'manter 6 kg (lista de compras)')], 2.2, 'COMPRA')
notas(s, 30, 140, [
    '1) Marcar no osso as fiadas a partir do piso pronto: selante de 3, primeira junta a +%d, demais a cada 157; conferir que a fiada do topo começa em +%d.' % (SEL + F0 + 1, ROWS[-1][0]),
    '2) Marcar as colunas de cada parede pelas medidas das folhas PG-01 a PG-03 (partir do eixo, não do canto).',
    '3) Assentar a P5 primeiro, entrando nos cantos; depois P3 e P4; por fim o box (P1, P2, P6) e o nicho.',
    '4) Fiada do topo inteira até +%d: o forro de gesso encosta nela.' % ROWS[-1][1],
    '5) Porta: guarnição de 70 R671 depois do rejunte. Espelho: fixar sobre o azulejo, com furos nas juntas.',
    '6) Piso: ralo linear de 900 encostado na AT-B; box em plano único; piso seco 0,5% para R2; perfil inox sob a folha.',
], w=255, h=2.3, titulo='SEQUÊNCIA')

# ------------------------------------------------------------------ gravar (cadcraft-cli, layouts A3, selo MAXCASA)
CODES = [s_['code'] for s_ in d.sheets]
ESCALAS = {'PG-00': 'sem escala', 'PG-04': '1:20 · 1:50', 'PG-05': 'sem escala'}


def selo(code, titulo, escala):
    x0, x1, y0, yt = 290, 410, 10, 76
    K.rect(x0, y0, x1, yt, 'PAPEL-GROSSO')
    K.fillrect(x0, yt - 11, x1, yt, 'PAPEL-COR', '18,18,18')
    K.txt((x0 + 4, yt - 5.5), 'MAXCASA', 6.0, 'PAPEL-GROSSO', just='ML', color='255,255,255', bold=True)
    K.txt((x1 - 3, yt - 5.5), 'PAGINAÇÃO FINAL', 1.9, 'PAPEL', just='MR', color='250,200,60', bold=True)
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
    K.txt((x0 + 2, y0 + 2.2), 'Cotas em mm · ±0 piso pronto · conferir no osso antes de cortar', 1.3, 'PAPEL-FINO', just='BL')
    yr = yt + 1.5
    for r, dd, t in reversed(REVS):
        K.txt((x0 + 1, yr), r, 1.4, 'PAPEL', just='BL', bold=True)
        K.txt((x0 + 13, yr), dd, 1.4, 'PAPEL-FINO', just='BL')
        K.txt((x0 + 22, yr), t, 1.25, 'PAPEL-FINO', just='BL')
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
    elif kind == 'pl': K.pl(dd['pts'], L, dd['closed'])
    elif kind == 'circle': K.circ(dd['c'], dd['r'], L)
    elif kind == 'arc': K.arc(dd['c'], dd['r'], dd['a0'], dd['a1'], L)
    elif kind == 'fill': K.fillpoly(dd['pts'], L, color='%d,%d,%d' % LAYERS[L][3], order='front' if L == 'PG-GUARN' else 'back')
    elif kind == 'text': K.txt(dd['p'], dd['t'], dd['h'], L, just=JUST[dd['align']], rot=dd['rot'], bold=dd['bold'])
for s_ in d.sheets: K.sheet(s_['code'], prancha(s_))
K.build_sheets(); K.C('layout.set', name='Model'); K.C('zoom', mode='extents')
dwg = str(O / (NOME + '.dwg')); K.run(dwg)
tmp = O / '_fontes' / '_pdf'; tmp.mkdir(exist_ok=True)
n = K.exporta_pdf(dwg, CODES, str(O / (NOME + '_A3.pdf')), str(tmp))
subprocess.run([K.CLI, 'convert', dwg, str(O / (NOME + '.dxf'))], check=True, capture_output=True)
shutil.rmtree(tmp, ignore_errors=True)
dados = dict(regra='corte <= 40% (peça >= 93 mm)', modulo=M, primeira_fiada=F0, selante=SEL, guarnicao=GUARN, forro=FORRO, nicho=NICHO, fiadas=ROWS,
             faces={f['id']: dict(W=f['W'], menor=f['min'], colunas=f['cols']) for f in FACES}, pecas=POR, total=TOT,
             compra=dict(azulejos=N_AZ, com_10=COMPRA, caixas_35=CAIXAS), piso=[dict(id=p[0], x0=p[1], x1=p[2], y0=p[3], y1=p[4]) for p in PISO])
json.dump(dados, open(O / 'Paginacao_dados.json', 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'folhas · faces', {f['id']: round(f['min']) for f in FACES}, 'nicho', NICHO, 'total', TOT, 'compra', COMPRA, CAIXAS)
