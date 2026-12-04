"""Biblioteca comum dos cadernos MaxHaus 81 no CADCraft.

Tudo vira comando do motor do CADCraft (cadcraft-cli run --cmd ...): primitivas,
cotas, folhas A3 no padrão gráfico dos cadernos da pasta BASE e a transferência
de textos e quadros das folhas BASE (com substituições onde a medida mudou).
"""
import json, math, os, subprocess, sys, re

CLI = '/opt/homebrew/bin/cadcraft-cli'
PT = 25.4 / 72          # mm por ponto PDF
CMDS = []
LAYERS = {}
_cur = {'layer': None, 'dim': None, 'style': None}


def reset():
    CMDS.clear(); LAYERS.clear()
    _cur.update(layer=None, dim=None, style=None)


def C(cmd, **p):
    CMDS.append((cmd, p))


def layer(name, color, lw=0.18, lt='Continuous', plot=True):
    if name in LAYERS:
        return
    LAYERS[name] = dict(color=color, lw=lw, lt=lt)
    C('layer.new', name=name, color=str(color), lineweight=lw, linetype=lt)
    if not plot:
        C('layer.set', name=name, plot=False)


def use(name):
    if name not in LAYERS:
        layer(name, 7)
    if _cur['layer'] != name:
        C('layer.current', name=name)
        _cur['layer'] = name


def style(name):
    if _cur['style'] != name:
        C('style', name=name, current=True)
        _cur['style'] = name


def P(pt):
    return [round(pt[0], 2), round(pt[1], 2)]


def _props(color=None, lw=None, thick=None, lt=None):
    kw = {}
    if color:
        kw['color'] = color
    if lw is not None:
        kw['lineweight'] = lw
    if thick:
        kw['thickness'] = thick
    if lt:
        kw['linetype'] = lt
    if kw:
        C('properties.set', handles=['{last}'], **kw)


def pl(pts, lay, closed=True, bulges=None, thick=None, lw=None, color=None, lt=None):
    use(lay)
    v = [{'p': P(p), 'bulge': bulges[i]} if bulges and i in bulges else P(p) for i, p in enumerate(pts)]
    C('pline', vertices=v, closed=closed)
    _props(color, lw, thick, lt)


def rect(x0, y0, x1, y1, lay, **kw):
    pl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lay, True, **kw)


def hatch_last(pattern='SOLID', color=None, scale=None, angle=None, order='front'):
    kw = dict(handles=['{last}'], pattern=pattern)
    if scale:
        kw['scale'] = scale
    if angle is not None:
        kw['angle'] = angle
    C('hatch', **kw)
    if color:
        C('properties.set', handles=['{last}'], color=color)
    if order:
        C('draworder', handles=['{last}'], order=order)


def fillpoly(pts, lay, color=None, pattern='SOLID', scale=None, angle=None, outline=None, bulges=None, order='front', olw=None):
    pl(pts, lay, True, bulges=bulges)
    hatch_last(pattern, color, scale, angle, order)
    if outline:
        pl(pts, outline, True, bulges=bulges, lw=olw)


def fillrect(x0, y0, x1, y1, lay, color=None, pattern='SOLID', scale=None, angle=None, outline=None, order='front'):
    fillpoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lay, color, pattern, scale, angle, outline, order=order)


def line(a, b, lay, color=None, lw=None, lt=None):
    use(lay)
    C('line', points=[P(a), P(b)])
    _props(color, lw, None, lt)


def circ(c, r, lay, color=None):
    use(lay)
    C('circle', center=P(c), radius=r)
    _props(color)


def arc(c, r, a0, a1, lay, color=None):
    use(lay)
    C('arc', center=P(c), radius=r, start=a0, end=a1)
    _props(color)


def ell(c, rx, ry, lay):
    use(lay)
    if rx >= ry:
        C('ellipse', center=P(c), major=[rx, 0], ratio=ry / rx)
    else:
        C('ellipse', center=P(c), major=[0, ry], ratio=rx / ry)


def txt(at, s, h, lay, just='MC', rot=0, color=None, bold=False):
    use(lay)
    style('ARQB' if bold else 'ARQ')
    kw = dict(at=P(at), text=s, height=round(h, 3), justify=just)
    if rot:
        kw['rotation'] = rot
    C('text', **kw)
    _props(color)


def mt(at, s, h, w, lay, just='TL', color=None, bold=False, spacing=None):
    use(lay)
    kw = dict(at=P(at), text=s, height=round(h, 3), width=round(w, 2), justify=just, style='ARQB' if bold else 'ARQ')
    if spacing:
        kw['lineSpacing'] = spacing
    C('mtext', **kw)
    _props(color)


def dim(p1, p2, at, lay, dst, rot=None, text=None):
    use(lay)
    if _cur['dim'] != dst:
        C('dimstyle.current', name=dst)
        _cur['dim'] = dst
    kw = dict(p1=P(p1), p2=P(p2), at=P(at))
    if rot is not None:
        kw['rotation'] = rot
    if text:
        kw['text'] = text
    C('dimlinear', **kw)


def chain(points, at_off, lay, dst, horizontal=True):
    for a, b in zip(points, points[1:]):
        if abs((b[0] - a[0]) if horizontal else (b[1] - a[1])) < 0.5:
            continue
        if horizontal:
            dim(a, b, ((a[0] + b[0]) / 2, at_off), lay, dst, rot=0)
        else:
            dim(a, b, (at_off, (a[1] + b[1]) / 2), lay, dst, rot=90)


def area(pts):
    s = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        s += x0 * y1 - x1 * y0
    return abs(s) / 2e6


def br(v, d=2):
    """número no formato brasileiro"""
    return ('%.*f' % (d, v)).replace('.', ',')


COR = dict(
    parede='45,45,45', nova='200,90,40', demol='210,40,40', preserva='120,120,120',
    mono='206,204,198', porc='242,236,224', confete='233,228,218', bleu='22,61,87', nuage='237,232,219',
    concreto='168,165,158', laje='188,186,180', bloco='150,148,142', madeira='150,98,60', cumaru='140,82,52',
    vidro='176,214,226', aco='120,124,128', branco='255,255,255', gelo='235,237,233', azul='13,33,53',
    at='122,122,122', amarelo='250,236,120', ciano='0,200,230', ciano_claro='214,244,250', magenta='230,0,140',
    cinza='230,230,228', cinza2='200,200,198', corian='248,248,246', agua='120,190,240', quente='230,80,60',
    fria='60,120,220', imper='110,220,235', imper2='180,240,248', verde='90,170,90',
)


# ------------------------------------------------------------------ estilos
def setup():
    C('style', name='ARQ', font='Arial', current=True)
    C('style', name='ARQB', font='Arial Bold')
    _cur['style'] = 'ARQ'
    C('linetype', load='*')
    base = dict(DIMBLK='ARCHTICK', DIMEXO=1.0, DIMEXE=1.2, DIMGAP=0.6, DIMTAD=1, DIMTIH=0, DIMTOH=0,
                DIMTXSTY='ARQ', DIMDSEP=',', DIMASZ=1.2, DIMTXT=1.7, DIMCLRT=7, DIMCLRD=8, DIMCLRE=8)
    for nome, esc, lf, dec in [('D50', 50, 0.001, 2), ('D25M', 25, 0.001, 2), ('D30M', 30, 0.001, 2), ('D40M', 40, 0.001, 2),
                               ('D15', 15, 1, 0), ('D20', 20, 1, 0), ('D25', 25, 1, 0), ('D30', 30, 1, 0),
                               ('D10', 10, 1, 0), ('D5', 5, 1, 0), ('D8', 8, 1, 0), ('D12', 12.5, 1, 0)]:
        C('dimstyle', name=nome, DIMSCALE=esc, DIMDEC=dec, DIMZIN=0 if dec else 8, DIMLFAC=lf, **base)
    L = layer
    L('VP', 8, plot=False)
    L('PAPEL', 7, 0.25); L('PAPEL-FINO', 8, 0.13); L('PAPEL-GROSSO', 7, 0.5); L('PAPEL-COR', 7, 0.0)
    L('PAPEL-BASE', 7, 0.13)


# ------------------------------------------------------------------ folha A3 no padrão BASE
SHEETS = []
W3, H3 = 420.0, 297.0


def vp(x0, y0, x1, y1, center, scale, allow=None):
    """viewport em mm de papel (origem embaixo à esquerda) mostrando o ponto center do modelo."""
    return dict(p1=[x0, y0], p2=[x1, y1], center=center, scale=scale, allow=allow)


def sheet(code, fn):
    SHEETS.append((code, fn))


def build_sheets():
    for code, fn in SHEETS:
        C('layout.new', name=code, viewport=False)
        C('pagesetup', layout=code, paper='A3', landscape=True, margins=[0, 0, 0, 0])
        C('layout.set', name=code)
        _cur['layer'] = None
        fn()


def viewports(vps):
    for v in vps:
        use('VP')
        C('mview', p1=v['p1'], p2=v['p2'])
        kw = dict(handle='{last}', scale=v['scale'], center=v['center'], locked=True)
        if v['allow'] is not None:
            kw['freeze'] = [l for l in LAYERS if l != 'VP' and l not in v['allow']]
        C('viewport.set', **kw)


def cabecalho(serie, titulo, sub, code, escala, rodape, marca, data, cor=COR['magenta']):
    """Cabeçalho e rodapé no desenho dos cadernos BASE (medidas em mm de papel A3)."""
    txt((10, 289), serie, 1.9, 'PAPEL', just='TL', bold=True)
    txt((410, 289), marca, 1.9, 'PAPEL', just='TR', color=cor, bold=True)
    txt((10, 283.5), titulo, 4.4, 'PAPEL-GROSSO', just='TL', bold=True)
    txt((410, 283.5), code, 4.4, 'PAPEL-GROSSO', just='TR', bold=True)
    txt((10, 276.6), sub, 1.75, 'PAPEL-FINO', just='TL')
    txt((410, 276.6), escala, 1.75, 'PAPEL-FINO', just='TR')
    line((10, 272), (410, 272), 'PAPEL-FINO')
    line((10, 18), (410, 18), 'PAPEL-FINO')
    y = 15.6
    for r in rodape:
        txt((10, y), r, 1.55, 'PAPEL-FINO', just='TL')
        y -= 2.6
    txt((10, 9.2), serie.replace('·', '·'), 1.6, 'PAPEL', just='TL', color=cor, bold=True)
    txt((410, 9.2), '%s · %s' % (code, data), 1.6, 'PAPEL-FINO', just='TR')


# ------------------------------------------------------------------ quadros e notas no padrão BASE
def quadro(x, y, titulo, cab, linhas, colw, h=1.75, rowh=None, negrito1=True, aligns=None):
    """Quadro com título em caixa-alta, linha de cabeçalho cinza e linhas finas.
    Retorna o y da base. Textos longos quebram dentro da coluna (mtext)."""
    rowh = rowh or h * 2.6
    W = sum(colw)
    if titulo:
        txt((x, y), titulo, h * 0.95, 'PAPEL', just='BL', bold=True)
        y -= 1.6
    def linha(vals, yy, cabecalho=False):
        alt = rowh
        # altura pela quebra estimada
        for w, v in zip(colw, vals):
            n = max(1, math.ceil(len(str(v)) * h * 0.55 / max(w - 2, 4)))
            alt = max(alt, n * h * 1.55 + rowh - h * 1.55)
        if cabecalho:
            fillrect(x, yy - alt, x + W, yy, 'PAPEL-COR', '236,236,234', order='back')
        xx = x
        for j, (w, v) in enumerate(zip(colw, vals)):
            al = (aligns[j] if aligns else 'L')
            b = cabecalho or (negrito1 and j == 0)
            if al == 'R':
                mt((xx + w - 1.0, yy - (rowh - h) / 2), str(v), h, w - 2, 'PAPEL-FINO', just='TR', bold=b)
            else:
                mt((xx + 1.0, yy - (rowh - h) / 2), str(v), h, w - 2, 'PAPEL-FINO', just='TL', bold=b)
            xx += w
        line((x, yy - alt), (x + W, yy - alt), 'PAPEL-FINO', color='210,210,208')
        return yy - alt
    y = linha(cab, y, True)
    for r in linhas:
        y = linha(r, y)
    return y - 2


def nota(x, y, lead, corpo, w, h=1.85, cor=None):
    """Parágrafo: título em negrito + texto. Retorna o y seguinte."""
    if lead:
        txt((x, y), lead, h, 'PAPEL', just='TL', bold=True, color=cor)
        y -= h * 1.75
    if corpo:
        mt((x, y), corpo, h, w, 'PAPEL-FINO', just='TL')
        n = 0
        for par in corpo.split('\\P'):
            n += max(1, math.ceil(len(par) * h * 0.52 / w))
        y -= n * h * 1.62
    return y - h * 1.1


def legenda(x, y, itens, w=5, hh=3, h=1.7, passo=None, horizontal=True):
    """itens = [(cor ou None, padrão, texto, contorno?)]"""
    xx, yy = x, y
    for cor, pat, s in itens:
        if cor == 'linha':
            line((xx, yy + hh / 2), (xx + w, yy + hh / 2), 'PAPEL', color=pat, lw=0.5)
        elif cor == 'circulo':
            circ((xx + w / 2, yy + hh / 2), hh / 2, 'PAPEL', color=pat)
        else:
            fillrect(xx, yy, xx + w, yy + hh, 'PAPEL-COR', cor, pat, 0.05 if pat != 'SOLID' else None)
            rect(xx, yy, xx + w, yy + hh, 'PAPEL-FINO')
        txt((xx + w + 1.5, yy + hh / 2), s, h, 'PAPEL-FINO', just='ML')
        if horizontal:
            xx += passo or (w + 6 + len(s) * h * 0.55)
        else:
            yy -= passo or (hh + 2)


def num_circ(c, n, r=2.0, cor=COR['amarelo'], lay='PAPEL'):
    use(lay)
    C('circle', center=P(c), radius=r)
    C('hatch', handles=['{last}'], pattern='SOLID')
    C('properties.set', handles=['{last}'], color=cor)
    C('draworder', handles=['{last}'], order='front')
    circ(c, r, lay)
    txt(c, str(n), r * 0.95, lay, bold=True)


# ------------------------------------------------------------------ transferência das folhas BASE
def _rgb(c):
    if isinstance(c, int):
        return '%d,%d,%d' % ((c >> 16) & 255, (c >> 8) & 255, c & 255)
    if c is None:
        return None
    return '%d,%d,%d' % tuple(int(round(v * 255)) for v in c[:3])


def transfere(page, drop=(), subs=(), keep=None, para=None, so_texto=False, dx=0, dy=0, sk=1.0):
    """Copia vetores e textos de uma página PDF (PyMuPDF) para o espaço de papel atual.

    drop: retângulos em pt (x0,y0,x1,y1, origem no topo) cujo conteúdo NÃO é copiado
          (lá entra o desenho novo, refeito no modelo).
    subs: [(antigo, novo)] aplicadas texto a texto.
    keep: se dado, só copia o que estiver dentro destes retângulos.
    para: {início do título em negrito: texto novo | None} substitui o parágrafo inteiro.
    """
    H = page.rect.height
    X = lambda x: dx + x * PT * sk
    Y = lambda y: dy + (H - y) * PT * sk

    def dentro(r, rs):
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        return any(a <= cx <= c and b <= cy <= d for a, b, c, d in rs)

    def vale(r):
        if keep is not None and not dentro(r, keep):
            return False
        return not dentro(r, drop)

    if not so_texto:
        for d in page.get_drawings():
            r = d['rect']
            if not vale((r.x0, r.y0, r.x1, r.y1)):
                continue
            fill, stroke = d.get('fill'), d.get('color')
            if fill and all(v > 0.995 for v in fill) and not stroke:
                continue
            polys, cur = [], []
            for it in d['items']:
                k = it[0]
                if k == 're':
                    q = it[1]
                    polys.append(([(q.x0, q.y0), (q.x1, q.y0), (q.x1, q.y1), (q.x0, q.y1)], True))
                elif k == 'qu':
                    q = it[1]
                    polys.append(([(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y)], True))
                elif k == 'l':
                    a, b = it[1], it[2]
                    if cur and abs(cur[-1][0] - a.x) < 0.01 and abs(cur[-1][1] - a.y) < 0.01:
                        cur.append((b.x, b.y))
                    else:
                        if cur:
                            polys.append((cur, False))
                        cur = [(a.x, a.y), (b.x, b.y)]
                elif k == 'c':
                    a, c1, c2, b = it[1], it[2], it[3], it[4]
                    pts = []
                    for i in range(1, 9):
                        t = i / 8
                        mt_ = 1 - t
                        pts.append((mt_ ** 3 * a.x + 3 * mt_ ** 2 * t * c1.x + 3 * mt_ * t ** 2 * c2.x + t ** 3 * b.x,
                                    mt_ ** 3 * a.y + 3 * mt_ ** 2 * t * c1.y + 3 * mt_ * t ** 2 * c2.y + t ** 3 * b.y))
                    if cur and abs(cur[-1][0] - a.x) < 0.01 and abs(cur[-1][1] - a.y) < 0.01:
                        cur += pts
                    else:
                        if cur:
                            polys.append((cur, False))
                        cur = [(a.x, a.y)] + pts
            if cur:
                fechado = d.get('closePath') or (len(cur) > 2 and abs(cur[0][0] - cur[-1][0]) < 0.01 and abs(cur[0][1] - cur[-1][1]) < 0.01)
                polys.append((cur, bool(fechado) or bool(fill)))
            for pts, fechado in polys:
                if len(pts) < 2:
                    continue
                pp = [(X(x), Y(y)) for x, y in pts]
                if fill and fechado and len(pp) >= 3:
                    pl(pp, 'PAPEL-BASE', True)
                    hatch_last('SOLID', _rgb(fill), order='front')
                if stroke:
                    w = (d.get('width') or 0.5) * PT * sk
                    pl(pp, 'PAPEL-BASE', fechado, lw=round(max(0.0, min(w, 1.0)), 2), color=_rgb(stroke),
                       lt='DASHED' if d.get('dashes') and d['dashes'] not in ('[] 0', '') else None)

    # textos (com troca de parágrafos inteiros)
    D = page.get_text('dict')
    linhas = []
    for b in D['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            linhas.append(sp)
    pular_ate = None
    col_x = None
    for sp in linhas:
        x0, y0 = sp[0]['bbox'][0], sp[0]['bbox'][1]
        r = (sp[0]['bbox'][0], sp[0]['bbox'][1], sp[-1]['bbox'][2], sp[-1]['bbox'][3])
        if not vale(r):
            continue
        bold0 = 'Bold' in sp[0]['font']
        if pular_ate is not None:
            if bold0 or abs(x0 - col_x) > 2 or y0 > pular_ate + 30:
                pular_ate = None
            else:
                pular_ate = y0
                continue
        if para and bold0:
            alvo = next((k for k in para if sp[0]['text'].strip().startswith(k)), None)
            if alvo is not None:
                novo = para[alvo]
                # título fica; corpo novo no lugar das linhas seguintes
                s0 = sp[0]
                _span(s0, X, Y, subs, sk)
                if novo:
                    tam = s0['size'] * PT * sk
                    mt((X(x0), Y(s0['bbox'][3]) - tam * 1.6), novo, tam * 0.72, para.get('_w', 95), 'PAPEL-FINO', just='TL')
                pular_ate, col_x = y0, x0
                continue
        for s in sp:
            _span(s, X, Y, subs, sk)


def _span(s, X, Y, subs, sk):
    t = s['text']
    for sub in subs:
        a, b = sub[0], sub[1]
        if len(sub) > 2 and not (sub[2][0] <= s['bbox'][1] <= sub[2][1]):
            continue
        if a in t:
            t = t.replace(a, b)
    if not t.strip():
        return
    sz = s['size'] * PT * sk
    x0, y1 = s['bbox'][0], s['bbox'][3]
    base = y1 - s['size'] * 0.212
    cor = _rgb(s['color'])
    dirn = None
    txt((X(x0), Y(base)), t, sz * 0.716, 'PAPEL-BASE', just='BL', bold=('Bold' in s['font']),
        color=None if cor == '0,0,0' else cor)


# ------------------------------------------------------------------ execução
def run(out, cmds=None, limite=600_000):
    cmds = cmds if cmds is not None else CMDS
    tmp = out + '.tmp.dwg'
    lotes, atual, tam = [], [], 0
    est = {'layer.current': None, 'dimstyle.current': None, 'layout.set': None, 'style': None}
    for cmd, p in cmds:
        js = json.dumps(p, ensure_ascii=False)
        if (tam > limite) and '{last}' not in js:
            lotes.append(atual)
            atual = [(k, {'name': v} if k != 'style' else {'name': v, 'current': True}) for k, v in est.items() if v]
            tam = 0
        atual.append((cmd, p))
        tam += len(js) + len(cmd) + 10
        if cmd in ('layer.current', 'dimstyle.current', 'layout.set'):
            est[cmd] = p['name']
        if cmd == 'style' and p.get('current'):
            est['style'] = p['name']
    lotes.append(atual)
    print('comandos', len(cmds), 'lotes', len(lotes), file=sys.stderr)
    for n, lote in enumerate(lotes):
        args = [CLI, 'run'] + ([tmp] if n else ['--metric'])
        for cmd, p in lote:
            args += ['--cmd', cmd + ' ' + json.dumps(p, ensure_ascii=False)]
        args += ['--save', tmp, '--in-place'] if n else ['--save', tmp]
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode != 0:
            print('lote', n, 'falhou:', r.stdout[-800:], r.stderr[-2500:], file=sys.stderr)
            sys.exit(1)
        erros = [l for l in r.stdout.splitlines() if '"error"' in l[:40]]
        if erros:
            print('lote', n, 'avisos:', erros[:3], file=sys.stderr)
    os.replace(tmp, out)


def exporta_pdf(dwg, codes, pdf, tmpdir):
    import fitz
    args = [CLI, 'run', dwg]
    parts = []
    for c in codes:
        f = os.path.join(tmpdir, c + '.pdf')
        parts.append(f)
        args += ['--cmd', 'exportpdf ' + json.dumps({'path': f, 'layout': c, 'lineweights': True})]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        sys.exit(1)
    out = fitz.open()
    for f in parts:
        out.insert_pdf(fitz.open(f))
    out.save(pdf, garbage=3, deflate=True)
    return len(out)
