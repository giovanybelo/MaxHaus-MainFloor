# -*- coding: utf-8 -*-
"""Gera Abrir_IL-R07.html (página única, SVG embutido) + axonometria dos feixes.
Uso: /usr/bin/python3 pagina.py <pasta_saida>"""
import sys, os, math, html
from design import *

out = sys.argv[1]
F = os.path.join(out, '_fontes')
RES = build()

# ------------------------------------------------------------ axonometria (vista de sudoeste, sem teto)
def axo_svg():
    k = 0.055
    def pr(x, y, z):
        u = (x - y) * 0.866; w = (x + y) * 0.5 + z
        return u * k, -w * k
    allp = [pr(x, y, z) for x in (0, 7849) for y in (0, 9432) for z in (0, LAJE)]
    minx = min(p[0] for p in allp) - 20; maxx = max(p[0] for p in allp) + 20
    miny = min(p[1] for p in allp) - 20; maxy = max(p[1] for p in allp) + 20
    W, H = maxx - minx, maxy - miny
    S = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.0f %.0f %.0f %.0f" font-family="Helvetica,Arial,sans-serif">' % (minx, miny, W, H)]
    def poly(pts, fill, op, stroke='none', sw=0.4):
        S.append('<polygon points="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"/>' % (
            ' '.join('%.1f,%.1f' % pr(*p) for p in pts), fill, op, stroke, sw))
    poly([(0, 0, 0), (7849, 0, 0), (7849, 9432, 0), (0, 9432, 0)], '#f3f1ec', 1, '#bbb')
    # caixas: só paredes e mobiliário, faces superiores + faces voltadas ao observador (N e L ocultas)
    for b in sorted(BOX, key=lambda b: -(b[1] + b[3])):
        x0, x1, y0, y1, z0, z1, n, c = b
        col = '#d9d5cc' if c == 'W' else ('#c9b9a0' if c == 'F' else '#333')
        op = 0.9 if c == 'W' else 0.6
        zt = min(z1, 1250) if c == 'W' and (y0 < 200 or x0 < 200) else z1   # paredes sul/oeste cortadas
        poly([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], col, op, '#999', 0.3)
        poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, zt), (x0, y0, zt)], col, op * 0.85, '#999', 0.3)
        poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, zt), (x0, y0, zt)], col, op * 0.75, '#999', 0.3)
    x0, x1, y0, y1 = CLARABOIA
    poly([(x0, y0, LAJE), (x1, y0, LAJE), (x1, y1, LAJE), (x0, y1, LAJE)], '#7fb7d9', 0.25, '#4a8ab0', 0.6)
    for tid, cc, a, b, pecas, alim in TRILHOS:
        p, q = pr(a[0], a[1], LAJE - 17), pr(b[0], b[1], LAJE - 17)
        S.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="2.2"/>' % (p[0], p[1], q[0], q[1]))
    for r in sorted(RES, key=lambda r: -(r['src'][0] + r['src'][1])):
        c = '#%02x%02x%02x' % CIRC[r['circ']]['rgb']
        rays = r['rays']; s = r['src']
        for i in range(len(rays)):
            poly([s, rays[i], rays[(i + 1) % len(rays)]], c, 0.05)
        poly(rays, c, 0.35, c, 0.5)
        p = pr(*s); S.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="#111"/>' % p)
        S.append('<text x="%.1f" y="%.1f" font-size="7" fill="%s">%s</text>' % (p[0] + 3, p[1] - 3, c, r['id']))
    for pid_, pt, cc, (x, y), tipo in PLAFONS:
        for dx in (-75, 75):
            poly([(x + dx - 50, y - 50, LAJE - 120), (x + dx + 50, y - 50, LAJE - 120), (x + dx + 50, y + 50, LAJE - 120), (x + dx - 50, y + 50, LAJE - 120)], '#111', 1)
    z = ZETTELZ; zc = z['base'] + z['diam'] / 2
    p = pr(z['x'], z['y'], zc); S.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff3d6" stroke="#c83ca0" stroke-width="1"/>' % (p[0], p[1], 400 * k))
    S.append('<text x="%.1f" y="%.1f" font-size="8" fill="#c83ca0">Z1 Zettelz</text>' % (p[0] + 25, p[1]))
    S.append('</svg>')
    return '\n'.join(S)

open(os.path.join(F, 'axo.svg'), 'w', encoding='utf-8').write(axo_svg())

def inline(name):
    s = open(os.path.join(F, name), encoding='utf-8').read()
    return s

# ------------------------------------------------------------ preços (pesquisa 30/11 e 01/12/2026; à vista/Pix, sem frete)
def brl(v): return ('R$ {:,.2f}'.format(v)).replace(',', 'X').replace('.', ',').replace('X', '.')
NL = len([r for r in RES if r['src'][2] > 2000])
GU10 = [r for r in RES if not r['id'].startswith(('AQ', 'B1'))]
NECO = len([r for r in GU10 if r['id'] not in IRC90])
NB = 2 * len(PLAFONS)
W_LAMP = 7
NS = 2 * len(PLAFONS)
ITENS = [
    ('Plafon Stella Square Out MR16 preto direcionável (STH20915PTO) · %d pares' % len(PLAFONS), NS, 188.77, 'Eletrofanchini / Grupo Disagua R$ 188,77 à vista · Luz de Casa R$ 206,60'),
    ('Trilho de sobrepor 1,5 m preto Stella SD1015PTO (TR-T, sala de TV)', 2, 128.00, 'preço do branco R$ 111–128 · confirmar preto'),
    ('Conector I preto Stella SD1043PTO', 1, 29.90, 'Andra / André Iluminação'),
    ('Spot de trilho Stella Flow SD1940PTO preto', 4, 111.20, 'Luz de Casa / Mercado Livre R$ 99,90–111,20'),
    ('Lâmpada dicroica GU10 LED 7 W 2700K 36° dimerizável IRC 90 (Stella STH7535/27)', len(IRC90), 120.00, 'R$ 109–131 · estante, quadro, Ficus, buffet, painel da TV'),
    ('Lâmpada dicroica GU10 LED 6 W 2700K 36° dimerizável, econômica (Stella)', NECO, 57.00, 'Yamamura R$ 55–57 · entrada, sofá, office, cabeceira, MaxQuintal'),
    ('Pendente Zettelz Ø80 · frases em idiomas', 1, 1967.90, 'Popbox · confirmar altura do corpo ≤ ~85 cm'),
    ('Lâmpada E27 LED ~1500 lm 2700K dimerizável (Zettelz)', 1, 45.00, 'estimativa · conferir'),
    ('Arandela LED 3 W 3000K haste flexível preta c/ interruptor', 2, 99.90, 'MadeiraMadeira R$ 99,90 · Nordecor R$ 87–97'),
    ('Infra aparente: eletroduto/perfilado preto ~2,4 m + caixas + ligação curta entre as peças de cada par + gancho', 1, 200.00, 'estimativa de material'),
    ('Dimmer Pial Plus+ 611037 (LED 50 VA) + suporte e placa 4×2 · hall, office, cabeceira, Zettelz', 4, 140.00, 'estimativa R$ 120–170 por ponto'),
    ('Dimmer Pial Plus+ 611039 (universal, 2 módulos) + suporte e placa · estar/jantar, sala de TV, Quarto 2 (K1D e K2D)', 4, 260.00, 'estimativa · conferir preço'),
    ('Quarto 2 · embutido Stella Spot Square MR16 recuado direcionável preto (STH8915PTO), GU10', 10, 70.00, 'ESTIMATIVA · preço não encontrado publicado: cotar (Mercado Livre / lojas Stella)'),
    ('Banheiro · spot Halo NF (FAS TE.0401) 7 W 500 lm 36° IRC 90 · 4000K · furo 53 mm', 3, 370.00, 'preço FAS de referência · pedir a versão 4000K; alternativa Stella Round recuado 7 W IRC 90 (~R$ 205)'),
    ('Banheiro · spot Tiny (FAS TE.3959) 5,8 W 450 lm 36° IRC 90 · 4000K · IP65 · furo 34 mm (box)', 1, 525.00, 'preço FAS de referência · pedir a versão 4000K'),
    ('Banheiro · fita LED 24 V 2700K IRC 90 IP65 ~10 W/m (rolo 5 m, usa 3,2 m)', 1, 150.00, 'estimativa · COB ou SMD com IRC ≥ 90'),
    ('Banheiro · perfil de alumínio com difusor leitoso, 2 m', 2, 60.00, 'estimativa · cortar em 1,60 m'),
    ('Banheiro · fonte 24 V ~60 W (no forro, com acesso pelo alçapão)', 1, 120.00, 'estimativa'),
]
tot = sum(q * v for _, q, v, _ in ITENS)
TOT_R06 = 7350.10
rows = ''.join('<tr><td>%s</td><td class=n>%d</td><td class=n>%s</td><td class=n><b>%s</b></td><td>%s</td></tr>' % (html.escape(i), q, brl(v), brl(q * v), html.escape(f)) for i, q, v, f in ITENS)
inc = {r['id']: inclinacao(next(s for s in SPOTS if s[0] == r['id'])) for r in RES}
def lamp(r):
    if r['id'].startswith('AQ'): return 'LED integrado 3 W'
    if r['id'] in K4000: return 'LED integrado · <b>4000K</b> IRC 90' + (' · IP65' if r['id'] == 'B1a' else '')
    return ('IRC 90' if r['id'] in IRC90 else 'econômica') + (' · 24°' if r['ang'] == 24 else ' · 36°')
lum = ''.join('<tr><td><span class=dot style="background:#%02x%02x%02x"></span>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=n>%d°</td><td>%s</td><td class=n>%d lx</td></tr>' % (
    *CIRC[r['circ']]['rgb'], r['id'], r['circ'], html.escape(r['func']), lamp(r), inc[r['id']], html.escape(r['center_surf']), r['lux']) for r in RES)
carga = {}
for r in RES:
    carga[r['circ']] = carga.get(r['circ'], 0) + (3 if r['id'].startswith('AQ') else W_LAMP)
carga['L2D'] = 14
carga['B1'] = 27
carga['B2'] = 32
circ = ''.join('<tr><td><span class=dot style="background:#%02x%02x%02x"></span><b>%s</b></td><td>%s</td><td class=n>%d W</td><td>%s</td></tr>' % (
    *c['rgb'], k, html.escape(c['nome']), carga.get(k, 0), 'dimmer' if c['dim'] else 'liga/desliga na peça') for k, c in CIRC.items())
pts = ''.join('<tr><td>%s</td><td class=n>%d · %d</td><td>%s</td><td>%s</td></tr>' % (p, x, y, html.escape(d), f) for p, x, y, d, f in EXIST)
pts += ''.join('<tr><td style="color:#28a03c"><b>%s</b></td><td class=n>%d · %d</td><td>%s</td><td>planta base EL-006 rev.09 (±10 cm)</td></tr>' % (e, x, y, html.escape(d)) for e, x, y, d in BASE_EB)
pts += ''.join('<tr><td><b>%s</b></td><td class=n>%d · %d</td><td>%s</td><td>%s</td></tr>' % (n, x, y, html.escape(d), html.escape(o)) for n, x, y, d, r_, o in NOVOS)

H = """<!doctype html><html lang=pt-br><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>MaxHaus 81 · IL-R07 · iluminação sobre a planta base · Quarto 2 e banheiro</title>
<style>
:root{--ink:#1d1d1b;--mut:#6b6a66;--line:#e2dfd8;--bg:#faf9f6;--acc:#7a4a1c}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 -apple-system,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:1180px;margin:0 auto;padding:40px 28px 80px}h1{font-size:28px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:19px;margin:44px 0 10px;padding-top:14px;border-top:1px solid var(--line)}h3{font-size:15px;margin:22px 0 6px}
.sub{color:var(--mut);margin:0 0 22px}.tag{display:inline-block;font-size:12px;padding:2px 8px;border-radius:10px;background:#efe3d4;color:var(--acc);margin-right:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card b{display:block;font-size:22px}.card span{color:var(--mut);font-size:13px}
figure{margin:14px 0;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px;overflow:auto}figure svg{width:100%;height:auto;display:block}
figcaption{color:var(--mut);font-size:13px;padding:6px 4px 0}
table{border-collapse:collapse;width:100%;background:#fff;border:1px solid var(--line);font-size:13.5px}th,td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f4f2ed;font-weight:600}td.n{text-align:right;white-space:nowrap}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px;vertical-align:-1px}
.warn{background:#fff6e8;border:1px solid #f0d3a6;border-radius:10px;padding:12px 16px;margin:12px 0}.ok{background:#eef6ee;border:1px solid #cfe5cf;border-radius:10px;padding:12px 16px;margin:12px 0}
ul,ol{padding-left:20px}li{margin:4px 0}code{font-size:12.5px;background:#f1efea;padding:1px 5px;border-radius:4px}
</style></head><body><main>
<span class=tag>ESTUDO · não executivo</span><span class=tag>substitui a IL-R06</span><span class=tag>aguarda aprovação</span>
<h1>Iluminação sobre a planta base: entram o Quarto 2 e o banheiro (IL-R07)</h1>
<p class=sub>MaxHaus 81 · 01/12/2026 · base COMPAT-PB R00 (a planta base prevalece) + Kitchen Estudo 04 rev.4 · living, hall e quarto seguem a IL-R06 · referência visual: <a href="https://www.occamais.com/apartamento-g-a">Occa+ Residência WA</a></p>

<div class=grid>
<div class=card><b>%(ns)d Square Out</b><span>%(np)d pares fixos na laje, cada foco direcionável</span></div>
<div class=card><b>1 trilho</b><span>só na sala de TV · 4 spots Stella Flow</span></div>
<div class=card><b>10 embutidos</b><span>Quarto 2: duas linhas da porta do hall ao centro do MaxQuintal</span></div>
<div class=card><b>4 spots + 2 fitas</b><span>banheiro: teto branco 4000K, espelho quente 2700K</span></div>
<div class=card><b>%(tot)s</b><span>compra estimada da casa toda, com 8 dimmers (IL-R06: %(tot6)s)</span></div>
</div>

<h2>0 · O que mudou com a planta base</h2>
<ul>
<li><b>Quarto 2</b> (antiga cozinha + MaxQuintal, Kitchen Estudo 04 rev.4): <b>duas linhas de 5 embutidos</b>, da porta de serralheria do hall até o centro do MaxQuintal, onde fica o sofá-cama.
<ul>
<li>As linhas ficam a 30 cm de cada lado do eixo entre paredes (x 820 e x 1420), como na diretriz das fileiras centrais. Os pares estão a cada ~0,87 m: o primeiro a 0,45 m da porta e o último no centro do MaxQuintal.</li>
<li><b>Luminária:</b> Stella Spot Square MR16, embutido recuado e direcionável, preto (STH8915PTO). É quadrado como os Square Out e usa a mesma GU10 de 36° e 2700K da casa toda.</li>
<li><b>Mira:</b> a linha oeste ilumina a bancada (~330 lx no tampo) e a linha leste lava os nichos de livros (~395 lx), inclinada 27°. No MaxQuintal, um foco desce no sofá-cama e o outro mira o nicho +1,10, para não bater no rosto de quem deita.</li>
<li><b>Dois circuitos dimerizáveis:</b> K1D (bancada, 3 pares) e K2D (MaxQuintal, 2 pares). Dá para dormir com a bancada apagada, ou trabalhar com o sofá-cama escuro.</li>
<li><b>Alimentação:</b> pelos pontos de laje da base, EB-02 (bancada) e EB-01 (MaxQuintal), com eletroduto no forro (+2,46 e +2,32).</li>
</ul></li>
<li><b>Banheiro</b> (forro +2,33 da base): <b>4 spots de teto no mesmo modelo de antes, agora com luz branca de 4000K</b>.
<ul>
<li>1 Tiny IP65 no centro do box.</li>
<li>2 Halo na frente da bancada, flanqueando o espelho.</li>
<li>1 Halo entre a bacia e a porta P02.</li>
</ul>
Ligam juntos (B1), alimentados pelo ponto de teto EB-04 da base.</li>
<li><b>Espelho:</b> fitas LED quentes, de 2700K, em cima (+2,24) e embaixo (+1,34), com 1,60 m cada, no ponto que já existe na parede (EB-05). Circuito próprio, B2. A fonte de 24 V fica no forro, com acesso.</li>
<li><b>Sala de TV:</b> o ponto EB-08 da planta base cai exatamente sobre a linha do trilho TR-T. Se ele existir na laje, o trilho é alimentado direto dele e o ponto novo PN-T (descida pela divisória + 0,74 m aparente) sai.</li>
<li><b>Living, hall e quarto:</b> sem mudança em relação à IL-R06.</li>
</ul>
<figure>%(planta_r07)s<figcaption>Quarto 2 e banheiro. Quadrado = embutido Stella. Círculo = spot do banheiro. Cruz verde = ponto de luz da planta base (EB). Traços laranja = fitas do espelho. Tracejado cinza = eletroduto no forro.</figcaption></figure>

<h2>1 · Decisões já tomadas</h2>
<ul>
<li><b>Luminária de teto:</b> Stella Square Out preto (STH20915PTO), em <b>pares</b> nos 5 pontos de teto. Cada cubo de 10 cm tem um foco, e as peças de cada par ficam a 15 cm de eixo a eixo, ligadas por um trecho curto.</li>
<li><b>Sala de TV:</b> 1 trilho Stella com 4 spots Flow, da mesma marca e com o mesmo preto (<b>confirmado</b>).</li>
<li><b>Zettelz Ø80 sobre a mesa</b>, com base a +1,65. Antes de comprar, confirmar com a Popbox que o corpo tem no máximo ~85 cm de altura.</li>
<li><b>Lâmpadas:</b> todas dicroica GU10 de <b>36°</b>, 2700K, dimerizáveis e da mesma marca. São IRC 90 nos %(n90)d focos que iluminam material ou arte e econômicas nos %(neco)d restantes. Os focos de 24° saíram (ver seção 6).</li>
<li><b>Office:</b> mesa na parede sul, à esquerda da TV (confirmado).</li>
<li><b>Madeira em tom noz (Ipê/Tauari), só no painel da sala de TV:</b> reflete só ~15–20%% da luz, contra ~35%% de uma madeira clara. Os dois focos do painel (T1a, T2a) usam IRC 90 e 500 lm para o veio não ficar apagado.</li>
<li><b>Persianas:</b> também passam para o tom noz (Ipê/Tauari).</li>
<li><b>Parede sul do quarto (TV):</b> só tijolos, sem o painel baixo de madeira.</li>
<li><b>Quarto sem painel de madeira:</b> a cabeceira encosta na divisória pintada. O par P-Q2 lava essa parede como luz geral indireta, e as 2 arandelas são fixadas nela, com a fiação descendo por dentro do drywall.</li>
<li><b>Quarto 2:</b> 2 linhas de embutidos Stella STH8915PTO, dimerizáveis em 2 circuitos (bancada e MaxQuintal).</li>
<li><b>Banheiro:</b> 4 spots de teto em 4000K (3 Halo + 1 Tiny IP65 no box), liga/desliga. Fitas LED do espelho em 2700K, liga/desliga.</li>
<li><b>FAS:</b> o pedido 22804 só será cancelado depois que este projeto estiver fechado e a entrega dos produtos garantida.</li>
</ul>

<h2>2 · Dimerização: interruptor tradicional hoje, Crestron se quiser depois</h2>
<h3>O que é um dimmer</h3>
<p>É um interruptor que, em vez de só ligar e desligar, regula a intensidade da luz. Ele “recorta” um pedaço de cada ciclo da corrente alternada (120 vezes por segundo): quanto maior o recorte, menos energia chega à lâmpada e mais fraca fica a luz. Há duas formas de recortar:</p>
<ul>
<li><b>Corte direto</b> (<i>leading edge</i>, “TRIAC”): o tipo antigo, feito para lâmpada incandescente e halógena. Com LED costuma zumbir, piscar no mínimo ou não apagar de vez.</li>
<li><b>Corte reverso</b> (<i>trailing edge</i>, “MOSFET”): recorta o final do ciclo. É o mais indicado para LED, mais suave e silencioso.</li>
</ul>
<p>Os dimmers <b>universais</b> detectam a carga e escolhem o modo sozinhos. Três dados importam na compra:</p>
<ul>
<li><b>Carga mínima</b> (W ou VA): abaixo dela a luz pisca. Aqui cada circuito tem só 14–28 W.</li>
<li><b>Carga máxima para LED</b>: bem menor que a de incandescente, em geral 1/5 a 1/10.</li>
<li><b>Compatibilidade</b> com a lâmpada.</li>
</ul>
<h3>Opções pesquisadas</h3>
<table><tr><th>Uso</th><th>Modelo</th><th>O que importa</th></tr>
<tr><td><b>Interruptor de parede, circuitos de 2 lâmpadas (agora)</b></td><td><b>Legrand Pial Plus+ 611037</b>: variador rotativo LED/FLC, 1 módulo, bivolt</td><td>No catálogo oficial da Legrand é de <b>50 VA</b>. Atende os circuitos de 2 lâmpadas (14 W, ~20–28 VA): hall, office, cabeceira e Zettelz. A carga mínima não aparece no catálogo (um revendedor cita 3 VA). Testar antes.</td></tr>
<tr><td><b>Interruptor de parede, circuitos de 4 lâmpadas</b></td><td><b>Legrand Pial Plus+ 611039</b>: variador digital rotativo universal, 2 módulos</td><td>Para estar/jantar (4 focos), sala de TV (4 spots) e os dois circuitos do Quarto 2 (6 e 4 embutidos, até ~42 W), cargas que passam do limite do 611037. É universal (todas as cargas). A potência máxima não aparece no texto do catálogo: confirmar na embalagem ou com a Legrand.</td></tr>
<tr><td><b>Crestron (futuro)</b></td><td>Crestron DIN-1DIMU4: 4 canais universais (fase direta e reversa), 5 A por canal, 120–240 V, trilho DIN</td><td>Fica no quadro, ligado ao processador por rede Cresnet, com teclados na parede. Seriam 2 módulos para os 6 circuitos. A carga mínima não aparece na ficha pública: testar a lâmpada antes.</td></tr>
</table>
<p><b>Vídeos:</b>
<ul>
<li><a href="https://www.youtube.com/watch?v=l8WImDJeAFk">Review do dimmer Pial Plus+ 611037 (1:41)</a></li>
<li><a href="https://www.youtube.com/watch?v=o0m9M8o5GX8">Linha Pial Plus+, Loja Elétrica (5:11)</a></li>
<li><a href="https://www.youtube.com/watch?v=FPAm_tQA3Yg">Como dimerizar lâmpadas LED (3:53)</a></li>
<li><a href="https://www.youtube.com/watch?v=3uz5mKM9wh4">O que é dimmer e como instalar com LED (13:28)</a></li>
<li><a href="https://www.youtube.com/watch?v=bhT5nfxoPJw">Trocar interruptor por dimmer (6:44)</a></li>
</ul>
Catálogo oficial: <a href="https://assets.legrand.com/webf/br/catalogues/Br_Pt_CAT%C3%81LOGO%20PIAL%20Plus+.pdf">Pial Plus+ (PDF)</a>, p. 11 e 22. A página dos dimmers está em <code>_referencias/</code>.</p>
<p>Para que o dimmer de parede de hoje possa dar lugar ao Crestron depois sem quebrar nada, três cuidados de obra resolvem agora:</p>
<ol>
<li><b>Um circuito por cena.</b> Cada circuito da tabela abaixo tem retorno próprio, sem compartilhar fio com outro.</li>
<li><b>Neutro em todas as caixas de interruptor.</b> Dimmers eletrônicos e teclados precisam dele.</li>
<li><b>Eletroduto contínuo luminária → caixa do interruptor → quadro, com folga.</b>
<ul>
<li><b>Hoje:</b> o dimmer de parede fica na caixa do interruptor.</li>
<li><b>Com Crestron:</b> o eletricista leva o retorno de cada circuito até um módulo dimmer de trilho DIN no quadro, troca os dimmers de parede por teclados e passa o cabo de controle pelo mesmo eletroduto. Não é preciso quebrar parede nem laje.</li>
</ul></li>
</ol>
<div class=warn><b>Atenção à carga mínima do dimmer.</b> Cada circuito tem pouca carga: um par de lâmpadas dá só ~14 W. Muitos dimmers comuns pedem carga mínima de 20 a 40 W e, abaixo disso, a luz pisca ou não apaga totalmente. Especifique:
<ul>
<li><b>dimmer de corte reverso (trailing edge), próprio para LED</b>, com carga mínima de até ~5–10 W, ou o acessório de carga mínima do fabricante;</li>
<li><b>lâmpadas da lista de compatibilidade</b> do dimmer escolhido.</li>
</ul>
Antes de comprar tudo, vale testar uma lâmpada com o dimmer.</div>
<table><tr><th>Circuito</th><th>Função</th><th>Carga</th><th>Comando</th></tr>%(circ)s</table>

<h2>3 · Planta de teto e alcance de cada foco</h2>
<figure>%(planta)s<figcaption>Retângulo com dois círculos = par de Square Out. Quadrado vermelho = ponto existente. Losango = ponto novo, com eletroduto tracejado. Contorno colorido = onde o facho toca a primeira superfície.</figcaption></figure>

<h2>4 · Elevações e cortes</h2>
<figure>%(vistas)s<figcaption>EV-1 estante, quadro e Zettelz · SC-1 hall · EV-2 painel da TV · SC-2 sofá · EV-3 parede da cabeceira e arandelas · SC-3 office · <b>SC-4</b> Quarto 2, linha oeste da bancada ao MaxQuintal · <b>SC-5</b> Quarto 2, bancada e nichos · <b>SC-6</b> banheiro, espelho com as fitas.</figcaption></figure>

<h2>5 · Axonometria</h2>
<figure>%(axo)s<figcaption><code>MaxHaus_IL-R07_Feixes.skp</code>, nas coordenadas do R100: Arquivo › Importar na origem e ocultar a tag “00 contexto”.</figcaption></figure>

<h2>6 · Focos</h2>
<table><tr><th>ID</th><th>Circ.</th><th>Função</th><th>Lâmpada</th><th>Inclin.</th><th>Superfície no centro</th><th>E centro</th></tr>%(lum)s</table>
<div class=ok><b>O problema do facho de 24° está resolvido.</b> O ângulo de facho é a abertura do cone de luz:
<ul>
<li>Com <b>36°</b>, a 1,4 m de distância o círculo de luz tem ~0,9 m de diâmetro.</li>
<li>Com <b>24°</b>, tem ~0,6 m.</li>
</ul>
O 24° servia para o foco ao lado da TV não “vazar” para a tela. Mas não existe no mercado dicroica MR16 GU10 de 24° com IRC 90: a única com IRC 95 é AR70, de 70 mm, que não cabe no Square Out nem no spot Flow. Refiz o cálculo com 36°:
<ul>
<li>o foco oeste da TV já fica livre;</li>
<li>o leste fica livre mirando 10 cm mais para leste (x 7480);</li>
<li>o do quadro funciona.</li>
</ul>
Agora todos os focos usam a mesma lâmpada de 36°.</div>

<h2>7 · Compra (preços de 30/11 e 01/12/2026, à vista/Pix, sem frete)</h2>
<table><tr><th>Item</th><th>Qtd</th><th>Un.</th><th>Total</th><th>Fonte / observação</th></tr>%(rows)s
<tr><td colspan=3><b>Total estimado (com dimmers de parede)</b></td><td class=n><b>%(tot)s</b></td><td>pedido FAS 22804: R$ 11.442,00</td></tr></table>
<p>Os spots do banheiro estão com o preço FAS de referência. Se o pedido 22804 for cancelado, eles precisam entrar num pedido novo (FAS ou equivalente Stella), já em 4000K. Para garantir a entrega antes de cancelar a FAS: são %(ns)d Square Out, 10 embutidos e 4 Flow da Stella, que é marca de estoque em várias lojas de São Paulo (Luz de Casa, Eletrofanchini, André Iluminação, Laydner). Vale confirmar por telefone ou WhatsApp a quantidade em estoque e o prazo de cada loja, e só cancelar a FAS depois de os itens estarem reservados ou entregues.</p>

<h2>8 · Pontos de laje</h2>
<table><tr><th>ID</th><th>x · y (mm, C2)</th><th>Uso</th><th>Fonte / infra</th></tr>%(pts)s</table>

<h2>9 · Ainda em aberto</h2>
<ol>
<li><b>Conferir na laje os pontos EB da planta base</b>, sobretudo o EB-08 da sala de TV (elimina o PN-T) e o EB-03 do quarto, que a base põe ~0,5 m ao norte do PE-05 das fotos.</li>
<li><b>Preço e estoque</b> do embutido Stella STH8915PTO (10 peças) e versão 4000K dos spots Halo/Tiny.</li>
<li><b>Fitas do espelho:</b> confirmar com o marceneiro ou vidraceiro como o espelho de 160 × 90 recebe os perfis (embutidos no recuo ou atrás da borda) e onde fica o alçapão da fonte no forro.</li>
<li><b>Aquecedor AT-A no Quarto 2:</b> segue a pendência do Kitchen (câmara estanque, NBR 13103). O embutido K4a fica a 12 cm da torre e não interfere.</li>
<li><b>Visita da Hometree (01/12):</b> automação, aproveitamento do Crestron e caixas de som.</li>
<li><b>Pedir ao vendedor</b> o programa do Crestron e o contato do instalador.</li>
<li><b>Dimmer de parede:</b> antes de comprar todos, teste um Pial Plus+ LED com 2 lâmpadas Stella (14 W): dimerização até o mínimo sem piscar e apagando de vez.</li>

</ol>
<div class=ok>R06, R05 e R04 ficam como histórico. Nada foi comprado nem enviado, e o R100 não foi alterado. A execução depende do seu “aprovado” e da validação do eletricista.</div>
</main></body></html>"""
import re
H = re.sub(r'%(?!\()', '%%', H.replace('%%', '%'))
page = H % dict(planta_r07=inline('planta_r07.svg'), tot6=brl(TOT_R06), planta=inline('planta.svg'), vistas=inline('vistas.svg'), axo=inline('axo.svg'), circ=circ, lum=lum, rows=rows, pts=pts,
                np=len(PLAFONS), ns=NS, tot=brl(tot), n90=len(IRC90), neco=NECO)
tmp = os.path.join(out, 'Abrir_IL-R07.html.tmp')
open(tmp, 'w', encoding='utf-8').write(page)
os.replace(tmp, os.path.join(out, 'Abrir_IL-R07.html'))
print('total', brl(tot), 'cargas', carga)
