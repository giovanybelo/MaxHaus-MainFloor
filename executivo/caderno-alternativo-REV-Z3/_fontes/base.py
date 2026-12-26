# -*- coding: utf-8 -*-
"""Caderno Alternativo A · REV. Z · geometria do MainFloor e utilitários de desenho.

mm, origem COMPAT-PB R00 (canto sudoeste externo; x para leste, y para norte).
Paredes existentes: as mesmas do caderno REV. X. Mudanças da REV. Z3: R02, R05, P02 e P04."""
import math
import os
import re
import ezdxf
from ezdxf.enums import TextEntityAlignment
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = os.environ.get('FONTES_LIBERATION', '/usr/share/fonts/truetype/liberation/')
pdfmetrics.registerFont(TTFont('R', FD + 'LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('B', FD + 'LiberationSans-Bold.ttf'))

REV, DATA = 'REV. Z3', '26/12/2026'
CONF = {1: 'R02: os 50 mm a mais estão divididos em 25 + 25 mm, um para cada lado', 2: 'ralo do box: restam ~813 mm até o vidro; a peça de 900 não entra, a de 720 entra',
        'J': 'janelas: medir cada vão em 3 pontos, mais o peitoril', 'B': 'box: 3 lâminas no vão de 1170; medir com o azulejo pronto',
        'P': 'P02: vão de 900 × 2100, desenhado com 100 mm a mais para o lado do box'}
MM = 72 / 25.4
W, H = 420, 297
PRETO, CINZA, CLARO, MAG = '#000000', '#5a5a5a', '#d9d9d9', '#d6008f'
NOVA, DEM, AZUL, VERDE = '#e8731a', '#c62828', '#1f6fb5', '#2e7d32'
LAJE = 2620

# ------------------------------------------------------------ paredes (x0, x1, y0, y1)
EXIST = [
    (4390, 7849, 9331, 9431), (653, 4490, 7480, 7580), (653, 753, 5867, 6330), (653, 753, 7330, 7580),
    (0, 753, 5867, 5967), (0, 100, 0, 5967), (0, 120, 0, 100), (2100, 2360, 0, 100), (3540, 7849, 0, 100),
    (7749, 7849, 100, 991), (7749, 7849, 2171, 3511), (7749, 7849, 4531, 5561), (7749, 7849, 7441, 7921),
    (7749, 7849, 9021, 9331), (4390, 4490, 7580, 9331), (2140, 2240, 2284, 4845),
    (3672, 3772, 2184, 3284), (3672, 3772, 4184, 4845), (2140, 3772, 4845, 5065),
    (3772, 4002, 3056, 3156), (4902, 7749, 3056, 3156), (2140, 2240, 100, 910)]
# R02: 150 mm sobre a parede de 100 (y 2184 a 2284). Cresceu para os dois lados (cliente, 26/12); divisão 25 + 25 adotada.
R02 = (2240, 3672, 2159, 2309)
R02A = (3672, 3772, 2159, 2184)            # arremate de 25 mm na quina leste
R05 = (2140, 2240, 910, 2284)              # fecha a passagem closet / quarto
# P02: vão de 900 × 2100 informado pelo cliente em 26/12 (levantamento: 800, y 3384 a 4184). Batente norte mantido; cresce 100 mm ao sul. A R06 saiu.
# Box de 3 lâminas (cliente, 26/12): da face da AT-B à parede leste, vão de 1170 acabado. Trilhos por dentro da quina da AT-B (y 3184).
VB = (2496, 3666); LAM = 410; VB_Y = (3166, 3146, 3126)      # sobreposição de 30 mm
P02 = (3672, 3772, 3284, 4184)
NOVAS = {'R02': [R02, R02A], 'R05': [R05]}

JANELAS = [('J01', 7749, 7849, 7921, 9021, 'y', 1.10, 1.63), ('J02', 7749, 7849, 5561, 7441, 'y', 1.88, 1.63),
           ('J03', 7749, 7849, 3511, 4531, 'y', 1.02, 1.63), ('J04', 7749, 7849, 991, 2171, 'y', 1.18, 1.63),
           ('J05', 2360, 3540, 0, 100, 'x', 1.18, 1.63), ('J06', 120, 2100, 0, 100, 'x', 1.98, 2.15)]
ESCADA = (1655, 4675, 6640, 7480)
AT_A = (100, 700, 1784, 2184)
AT_B = (2246, 2496, 2309, 3184)
CLARAB = (5171, 7091, 4790, 7791)
Y_P04 = 5065

AMB = {
    'Sala de estar': [(4490, 7480), (7749, 7480), (7749, 9331), (4490, 9331)],
    'Sala de TV': [(3772, 3156), (7749, 3156), (7749, 7480), (3772, 7480)],
    'Hall e escada': [(100, 5065), (3772, 5065), (3772, 7480), (753, 7480), (753, 5867), (100, 5867)],
    'Banheiro': [(2240, 2309), (3672, 2309), (3672, 4845), (2240, 4845)],
    'Quarto 2 / escritório': [(100, 100), (2140, 100), (2140, 5065), (100, 5065)],
    'Quarto 1 com closet': [(2240, 100), (7749, 100), (7749, 3056), (3772, 3056), (3772, 2159), (2240, 2159)],
}


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2e6


def perim(p):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:] + p[:1])) / 1000


def br(v, d=2):
    v = math.floor(v * 10 ** d + .5 + 1e-6) / 10 ** d          # meio arredonda para cima
    return ('%.*f' % (d, v)).replace('.', ',')


class Folha:
    """Pranchas A3 no model space, em mm de papel, lado a lado: o CADCraft (PDFBOOK) imprime uma folha por moldura."""
    PASSO = 440

    def __init__(self, sigla, projeto, total, revs):
        self.sigla, self.projeto, self.total, self.revs = sigla, projeto, total, revs
        self.d = ezdxf.new('R2018'); self.d.units = 4; self.ms = self.d.modelspace()
        self.d.styles.add('ARQ', font='Arial'); self.d.styles.add('ARQB', font='Arial Bold')
        ds = self.d.dimstyles.new('COTA-MM')
        self.d.header['$DIMSTYLE'] = 'COTA-MM'
        ds.dxf.dimtxsty = 'ARQ'; ds.dxf.dimtsz = 1.0; ds.dxf.dimtad = 1; ds.dxf.dimgap = .6; ds.dxf.dimdec = 0; ds.dxf.dimexe = 0; ds.dxf.dimexo = 0
        ds.dxf.dimtih = 0; ds.dxf.dimtoh = 0; ds.dxf.dimtix = 1; ds.dxf.dimzin = 0; ds.dxf.dimclrd = 8; ds.dxf.dimclre = 9; ds.dxf.dimclrt = 250
        self.n, self.clip, self.lay, self.banda = 0, None, 'DESENHO', False

    def camada(self, n):
        self.lay = n
        if n not in self.d.layers:
            self.d.layers.add(n)

    def at(self, cor, w=None, dash=None):
        k = dict(layer=self.lay, true_color=int(cor[1:], 16))
        if w is not None:
            v = w * 35.28
            k['lineweight'] = min((5, 9, 13, 15, 18, 20, 25, 30, 35, 40, 50, 53, 60, 70, 80, 90, 100), key=lambda q: abs(q - v))
        if dash:
            nome = 'TR' + '_'.join(str(q).replace('.', 'p') for q in dash)
            if nome not in self.d.linetypes:
                a, b = dash[0] / MM, dash[1] / MM
                self.d.linetypes.add(nome, pattern=[a + b, a, -b], description=nome)
            k['linetype'] = nome
        return k

    def q(self, x, y):
        return (x + (self.n - 1) * self.PASSO, y)

    def nova(self, num, titulo, sub, d1='', d2='', rodape=''):
        self.n += 1; self.clip = None; self.banda = False
        self.cod = '%s-%s' % (self.sigla, num)
        self.camada('FOLHA')
        self.rect(0, 0, W, H, fill='#ffffff', st=None)
        a, b = self.q(0, 0), self.q(W, H)
        self.ms.add_lwpolyline([a, (b[0], a[1]), b, (a[0], b[1])], close=True, dxfattribs=self.at('#c8c8c8', .3))
        self.camada('SELO')
        esc = [v for v in (d1, d2) if re.match(r'(escala|planta 1|1:)', v)]
        info = [v for v in (d1, d2) if v and v not in esc]
        m = re.findall(r'1:\d+', ' '.join(esc)); escala = ' e '.join(dict.fromkeys(m)) or 'sem escala'
        tit = titulo.upper()
        self.rect(10, 5, 415, 292, w=.37); self.rect(20, 10, 410, 287, w=1.4)
        self.t(25, 277.6, tit, 16.6, 'B')
        for i, ln in enumerate(self.quebra(' · '.join([sub.rstrip('.')] + info), 7.1, 'R', 255)):
            self.t(25, 271.6 - i * 3.1, ln, 7.1, 'R', '#707070')
        x0, x1, y0, yt = 290, 410, 10, 76
        self.rect(x0, y0, x1, yt, fill='#ffffff', w=1.4); self.rect(x0, yt - 11, x1, yt, fill='#121212', st=None)
        self.t(x0 + 4, yt - 8.5, 'MAXCASA', 23.7, 'B', '#ffffff'); self.t(x1 - 3, yt - 6.45, 'EXECUTIVO FINAL', 7.5, 'B', '#fac83c', 'r')
        y = yt - 11
        for k, v in [('OBRA', 'MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor'), ('ENDEREÇO', 'Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP'),
                     ('CLIENTE', 'Giovany Belo do Nascimento'), ('PROJETO', self.projeto), ('CONTEÚDO', tit)]:
            self.l(x0, y, x1, y, PRETO, .4); self.t(x0 + 2, y - 2.5, k, 5, 'R', '#787878')
            f = 'B' if k == 'CONTEÚDO' else 'R'
            for i, ln in enumerate(self.quebra(v, 6.9, f, 115)[:2]):
                self.t(x0 + 2, y - 5.4 - i * 2.6, ln, 6.9, f)
            y -= 7.4 if k != 'CONTEÚDO' else 8.9
        self.l(x0, y, x1, y, PRETO, .4)
        for i, (xx, k, v) in enumerate([(x0, 'PRANCHA', '%s  (%d/%d)' % (self.cod, self.n, self.total)), (x0 + 36, 'ESCALA', escala),
                                        (x0 + 66, 'DATA', DATA), (x0 + 92, 'REVISÃO', REV)]):
            if i:
                self.l(xx, y, xx, y0 + 4.6, PRETO, .4)
            self.t(xx + 2, y - 2.8, k, 5, 'R', '#787878'); self.t(xx + 2, y - 7.6, v, 8.4 if i == 0 else 7.5, 'B')
        self.l(x0, y0 + 4.6, x1, y0 + 4.6, PRETO, .4)
        self.t(x0 + 2, y0 + 1.7, 'Cotas em mm · conferir em obra antes de fabricar ou comprar · sem ART', 5.2, 'R', '#707070')
        yr = yt + 1.5
        for r_, d_, tx in reversed(self.revs):
            self.t(x0 + 1, yr, r_, 5.4, 'B'); self.t(x0 + 13, yr, d_, 5.4, 'R', '#555555'); self.t(x0 + 22, yr, tx, 5.2, 'R', '#555555'); yr += 3.2
        self.l(x0, yr - .6, x1, yr - .6, PRETO, .4); self.t(x0 + 1, yr + .5, 'REVISÕES', 5.4, 'B')
        if rodape:
            self.t(25, 12.6, rodape, 5.6, 'R', '#707070')
        self.camada('DESENHO')

    def faixa(self, itens=(1,)):
        """medidas que a obra precisa conferir, visíveis na própria prancha"""
        if self.banda:
            return
        self.banda = True; ant, clip = self.lay, self.clip; self.clip = None; self.camada('A-CONFIRMAR')
        x, y1 = 296, 284.5; y0 = y1 - 5.2 - 3.1 * len(itens)
        self.rect(x, y0, 406, y1, fill='#fff1f1', st=DEM, w=.9)
        self.t(x + 2, y1 - 3.6, 'MEDIR EM OBRA ANTES DE EXECUTAR', 6.8, 'B', DEM)
        for i, k in enumerate(itens):
            yy = y1 - 7.2 - 3.1 * i
            self.t(x + 2, yy, str(k), 6.4, 'B', DEM); self.t(x + 5.5, yy, CONF[k], 6.4, 'R', '#7a1f1f')
        self.camada(ant); self.clip = clip

    def salvar(self, path):
        assert self.n == self.total, (self.n, self.total)
        a = self.d.audit(); assert not a.errors, a.errors
        self.d.header['$LTSCALE'] = 1; self.d.header['$INSUNITS'] = 4
        self.d.set_modelspace_vport(height=330, center=(210, 148))
        self.d.saveas(path); print(os.path.basename(path), self.n, 'folhas', len(self.ms), 'entidades')

    # primitivas
    def fora(self, x, y):
        k = self.clip
        return bool(k) and not (k[0] <= x <= k[2] and k[1] <= y <= k[3])

    def corta(self, a, b):
        """Liang-Barsky contra o recorte"""
        if not self.clip:
            return a, b
        x0, y0, x1, y1 = self.clip; dx, dy = b[0] - a[0], b[1] - a[1]; t0, t1 = 0., 1.
        for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
            if abs(p) < 1e-9:
                if q < 0:
                    return None
            elif p < 0:
                t0 = max(t0, q / p)
            else:
                t1 = min(t1, q / p)
        return ((a[0] + t0 * dx, a[1] + t0 * dy), (a[0] + t1 * dx, a[1] + t1 * dy)) if t0 < t1 else None

    def l(self, x0, y0, x1, y1, cor=PRETO, w=.5, dash=None):
        s = self.corta((x0, y0), (x1, y1))
        if s:
            self.ms.add_line(self.q(*s[0]), self.q(*s[1]), dxfattribs=self.at(cor, w, dash))

    def poly(self, pts, fill=None, st=PRETO, w=.5, dash=None, close=True):
        if fill:
            g = list(pts)
            if self.clip:
                x0, y0, x1, y1 = self.clip
                for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
                    out = []
                    for u, v in zip(g, g[1:] + g[:1]):
                        du, dv = sg * (u[ax] - lim), sg * (v[ax] - lim)
                        if du >= 0:
                            out.append(u)
                        if (du >= 0) != (dv >= 0):
                            k = du / (du - dv); out.append((u[0] + k * (v[0] - u[0]), u[1] + k * (v[1] - u[1])))
                    g = out
                    if not g:
                        break
            if len(g) > 2:
                h = self.ms.add_hatch(dxfattribs=self.at(fill)); h.paths.add_polyline_path([self.q(*p) for p in g], is_closed=True)
        if st:
            if self.clip:
                for a, b in zip(pts, pts[1:] + (pts[:1] if close else [])):
                    self.l(*a, *b, st, w, dash)
            else:
                self.ms.add_lwpolyline([self.q(*p) for p in pts], close=close, dxfattribs=self.at(st, w, dash))

    def rect(self, x0, y0, x1, y1, **k):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)

    def circ(self, x, y, r, fill=None, st=PRETO, w=.5, dash=None):
        self.elipse(x, y, r, r, fill, st, w, dash)

    def elipse(self, x, y, rx, ry, fill=None, st=PRETO, w=.5, dash=None):
        if self.fora(x, y):
            return
        c = self.q(x, y); mj, rt = ((rx, 0), ry / rx) if rx >= ry else ((0, ry), rx / ry)
        if fill:
            h = self.ms.add_hatch(dxfattribs=self.at(fill)); e = h.paths.add_edge_path()
            e.add_ellipse(c, mj, rt, 0, 360)
        if st and rx == ry:
            self.ms.add_circle(c, rx, dxfattribs=self.at(st, w, dash))
        elif st:
            self.ms.add_ellipse((*c, 0), (*mj, 0), rt, dxfattribs=self.at(st, w, dash))

    def t(self, x, y, s, sz=8, f='R', cor=PRETO, al='l', rot=0, halo=False):
        if not s or self.fora(x, y):
            return
        if halo:
            wd = pdfmetrics.stringWidth(s, f, sz) / MM; k = sz / MM
            dx = {'l': 0, 'c': -wd / 2, 'r': -wd}[al] - .3; c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            self.poly([(x + u * c - v * sn, y + u * sn + v * c) for u, v in ((dx, -.15 * k), (dx + wd + .6, -.15 * k), (dx + wd + .6, .82 * k), (dx, .82 * k))], fill='#ffffff', st=None)
        a = self.at(cor); a.update(style='ARQB' if f == 'B' else 'ARQ', rotation=rot); a['layer'] = 'TEXTO' if self.lay == 'DESENHO' else self.lay
        self.ms.add_text(s, height=sz / MM * .716, dxfattribs=a).set_placement(
            self.q(x, y), align={'l': TextEntityAlignment.LEFT, 'c': TextEntityAlignment.CENTER, 'r': TextEntityAlignment.RIGHT}[al])

    def quebra(self, s, sz, f, larg):
        out, cur = [], ''
        for p in s.split():
            n = (cur + ' ' + p).strip()
            if pdfmetrics.stringWidth(n, f, sz) > larg * MM and cur:
                out.append(cur); cur = p
            else:
                cur = n
        return out + [cur]

    def par(self, x, y, s, larg, sz=8, f='R', cor=CINZA):
        for ln in self.quebra(s, sz, f, larg):
            self.t(x, y, ln, sz, f, cor); y -= sz * .47
        return y

    def nota(self, x, y, tit, s, larg, sz=8, cor=PRETO):
        y = self.par(x, y, tit, larg, sz, 'B', cor)
        return self.par(x, y - .3, s, larg, sz) - 2.6

    def tab(self, x, y, tit, cab, linhas, cols, sz=7.6, dir_=(), larg=None):
        if larg:
            cols = [c * larg / sum(cols) for c in cols]
        ant = self.lay; self.camada('QUADRO')
        if tit:
            self.t(x, y, tit, 7.6, 'B', CINZA); y -= 2.6
        tw = sum(cols)
        for k, ln in enumerate([cab] + linhas):
            f0 = 'B' if k == 0 else 'R'
            cel = [self.quebra(str(v), sz, 'B' if (k == 0 or j == 0) else f0, cols[j] - 3) for j, v in enumerate(ln)]
            h = max(len(q) for q in cel) * sz * .45 + 2.4
            if k == 0 or k % 2 == 0:
                self.rect(x, y - h, x + tw, y, fill='#dedede' if k == 0 else '#f5f5f5', st=None)
            xx = x
            for j, q in enumerate(cel):
                yy = y - 1.3 - sz * .3
                for s in q:
                    f = 'B' if (k == 0 or j == 0) else 'R'
                    self.t(xx + (cols[j] - 1.5 if j in dir_ else 1.5), yy, s, sz, f, PRETO if f == 'B' else CINZA, 'r' if j in dir_ else 'l')
                    yy -= sz * .45
                xx += cols[j]
            y -= h
            self.l(x, y, x + tw, y, CLARO, .4)
        self.camada(ant)
        return y - 6

    def passos(self, x, y, tit, itens, larg, sz=7.6):
        self.t(x, y, tit, 7.6, 'B', CINZA); y -= 6.2
        for i, (a, b) in enumerate(itens):
            self.circ(x + 2.2, y + .9, 2.1, st=PRETO, w=.6); self.t(x + 2.2, y, str(i + 1), 6.4, 'B', PRETO, 'c')
            y = self.par(x + 7, y, a, larg - 7, sz, 'B', PRETO)
            if b:
                y = self.par(x + 7, y, b, larg - 7, sz)
            y -= 1.6
        return y - 1

    def leg(self, x, y, itens):
        for tipo, cor, s in itens:
            if tipo == 'cx':
                self.rect(x, y - .6, x + 5, y + 2.4, fill=cor, st=PRETO, w=.3)
            elif tipo == 'hac':
                self.rect(x, y - .6, x + 5, y + 2.4, fill='#fbe0cb', st=cor, w=.8); 
            elif tipo == 'tr':
                self.l(x, y + 1, x + 5, y + 1, cor, 1, [3, 2])
            elif tipo == 'ln':
                self.l(x, y + 1, x + 5, y + 1, cor, 1.6)
            elif tipo == 'o':
                self.circ(x + 2.5, y + 1, 1.2, fill=cor, w=.3)
            self.t(x + 6.5, y, s, 7.4, 'R', CINZA)
            x += 11 + pdfmetrics.stringWidth(s, 'R', 7.4) / MM


class Planta:
    """Vista em planta: canto do papel (px, py), origem do modelo (x0, y0), escala 1:e."""
    def __init__(self, F, px, py, e, x0=0, y0=0):
        self.F, self.px, self.py, self.e, self.x0, self.y0 = F, px, py, e, x0, y0

    def p(self, x, y):
        return (self.px + (x - self.x0) / self.e, self.py + (y - self.y0) / self.e)

    def recorte(self, x0, x1, y0, y1):
        self.F.clip = (*self.p(x0, y0), *self.p(x1, y1))

    def solta(self):
        self.F.clip = None

    def rect(self, r, **k):
        self.F.rect(*self.p(r[0], r[2]), *self.p(r[1], r[3]), **k)

    def poly(self, pts, **k):
        self.F.poly([self.p(*q) for q in pts], **k)

    def l(self, a, b, *r, **k):
        self.F.l(*self.p(*a), *self.p(*b), *r, **k)

    def t(self, x, y, *r, **k):
        self.F.t(*self.p(x, y), *r, **k)

    def circ(self, x, y, r, **k):
        self.F.circ(*self.p(x, y), r, **k)

    def arco(self, cx, cy, r, a0, a1, cor=CINZA, w=.5, dash=None):
        n = 24
        self.poly([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                   for i in range(n + 1)], close=False, st=cor, w=w, dash=dash)

    def hac(self, r, cor=NOVA, passo=2.2, fundo='#fbe0cb'):
        """parede nova: fundo claro, hachura a 45° e contorno"""
        F = self.F; (a, b), (c, d) = self.p(r[0], r[2]), self.p(r[1], r[3])
        F.rect(a, b, c, d, fill=fundo, st=None)
        ant = F.clip; k = ant or (a, b, c, d); F.clip = (max(a, k[0]), max(b, k[1]), min(c, k[2]), min(d, k[3]))
        s = a - (d - b)
        while s < c:
            F.l(s, b, s + (d - b), d, cor, .5); s += passo
        F.clip = ant
        F.rect(a, b, c, d, st=cor, w=.9)

    def cota(self, pts, at, hor=True, sz=6.6, cor=CINZA, ref=None):
        """cadeia de cotas em mm (entidades DIMENSION do CAD); at = linha de cota no modelo; ref = de onde saem as chamadas"""
        F = self.F; ant = F.lay; F.camada('COTA')
        for u, v in zip(pts, pts[1:]):
            o = at if ref is None else ref
            p1, p2 = (self.p(u, o), self.p(v, o)) if hor else (self.p(o, u), self.p(o, v))
            a, b = (self.p(u, at), self.p(v, at)) if hor else (self.p(at, u), self.p(at, v))
            s = '%d' % round(v - u); wd = pdfmetrics.stringWidth(s, 'R', sz) / MM
            tam = abs(b[0] - a[0]) + abs(b[1] - a[1]); fora = tam < wd + 1.2; h = sz / MM * .716
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; k = (.8 if not fora else 2.0) + h / 2
            c = (mx, my + k) if hor else (mx - k, my)
            if fora:
                F.rect(*((c[0] - wd / 2 - .3, c[1] - h / 2 - .3, c[0] + wd / 2 + .3, c[1] + h / 2 + .3) if hor else
                         (c[0] - h / 2 - .3, c[1] - wd / 2 - .3, c[0] + h / 2 + .3, c[1] + wd / 2 + .3)), fill='#ffffff', st=None)
            d = F.ms.add_linear_dim(base=F.q(*a), p1=F.q(*p1), p2=F.q(*p2), angle=0 if hor else 90, dimstyle='COTA-MM', dxfattribs={'layer': 'COTA'},
                                    override={'dimtxt': h, 'dimlfac': self.e, 'dimse1': int(ref is None), 'dimse2': int(ref is None)})
            d.set_location(F.q(*c)); d.render()
        F.camada(ant)

    # ---------------------------------------------------------------- planta base
    def base(self, nomes=True, areas=True, portas=True, escada=True, fundo='#f0f0f0', cinza=False, nova=True, ids=True, sz=8, conf=True):
        F = self.F
        par = '#8c8c8c' if cinza else '#111111'
        if fundo:
            for q in AMB.values():
                self.poly(q, fill=fundo, st=None)
            for r in [(753, 653, 6330, 7330), P02, (4002, 4902, 3056, 3156)]:
                self.rect(r, fill=fundo, st=None)
        F.camada('A-PAR-EXIST')
        for r in EXIST:
            self.rect(r, fill=par, st=par, w=.1)
        F.camada('A-ESQUADRIA')
        for j, x0, x1, y0, y1, ax, lg, hh in JANELAS:
            self.rect((x0, x1, y0, y1), fill='#ffffff', st=PRETO, w=.5)
            if ax == 'y':
                self.l(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), CINZA, .5)
            else:
                self.l((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), CINZA, .5)
        F.camada('A-AREA-TECNICA')
        self.rect(AT_B, fill='#bdbdbd', st=CINZA, w=.4)
        self.rect(AT_A, fill='#fff3a8', st=CINZA, w=.5)
        F.camada('A-PAR-NOVA')
        if nova:
            for k in NOVAS:
                for r in NOVAS[k]:
                    self.hac(r)
        else:
            for k in NOVAS:
                for r in NOVAS[k]:
                    self.rect(r, fill=par, st=par, w=.1)
        F.camada('A-ESCADA')
        if escada:
            x0, x1, y0, y1 = ESCADA
            self.rect(ESCADA, st=CINZA, w=.4)
            for i in range(1, 11):
                self.l((x0 + i * (x1 - x0) / 11,  y0), (x0 + i * (x1 - x0) / 11, y1), CINZA, .35)
        F.camada('A-PORTA')
        if portas:
            # P01, P02 (R06: para dentro, dobradiça norte), P03 e P04 camarão
            self.l((753, 7330), (1753, 7330), PRETO, 1.1); self.arco(753, 7330, 1000, 270, 360)
            self.l((3672, 4184), (2778, 4184), PRETO, 1.1); self.arco(3672, 4184, 894, 180, 270)
            self.l((4002, 3056), (4002, 2156), PRETO, 1.1); self.arco(4002, 3056, 900, 270, 360)
            self.l((100, Y_P04), (2140, Y_P04), AZUL, 1.3)
            for x in (780, 1460):
                self.circ(x, Y_P04, .5, fill='#ffffff', st=AZUL, w=.6)
            self.rect((100, 220, 5065, 5745), st=AZUL, w=.5, dash=[2, 1.5])
        F.camada('TEXTO')
        if ids:
            s = sz - 1.4
            for j, x0, x1, y0, y1, ax, *_ in JANELAS:
                if ax == 'y':
                    self.t(7640, (y0 + y1) / 2, j, s, 'B', CINZA, 'c', 90)
                else:
                    self.t((x0 + x1) / 2, 170, j, s, 'B', CINZA, 'c')
        if nomes:
            for n, x, y, k in [('SALA DE ESTAR', 6120, 8750, 'Sala de estar'), ('SALA DE TV', 6130, 4000, 'Sala de TV'),
                               ('HALL', 3000, 5850, 'Hall e escada'), ('QUARTO 1', 5900, 1650, 'Quarto 1 com closet'),
                               ('BANHEIRO', 3085, 2850, 'Banheiro'), ('QUARTO 2', 1300, 3500, 'Quarto 2 / escritório')]:
                self.t(x, y, n, sz if n != 'BANHEIRO' else sz - 1, 'B', PRETO, 'c')
                if areas:
                    self.t(x, y - 3.2 * self.e, br(area(AMB[k])) + ' m²', sz - 1.2, 'R', CINZA, 'c')
            self.t(2950, 1150, 'CLOSET', sz - 1.5, 'B', CINZA, 'c')
            self.t(400, 1950, 'AT-A', sz - 2, 'B', CINZA, 'c')
            self.t(2400, 2730, 'AT-B', sz - 2.4, 'B', '#333333', 'c', 90)

        F.camada('DESENHO')
        if conf:
            self.marcas(); F.faixa()

    def marcas(self, pos=((1, 3350, 1900),)):
        F = self.F; ant = F.lay; F.camada('A-CONFIRMAR')
        for k, x, y in pos:
            a, b = self.p(x, y)
            F.circ(a, b, 1.75, fill='#ffffff', st=DEM, w=1.1); F.t(a, b - .85, str(k), 6.8, 'B', DEM, 'c')
        F.camada(ant)

    def norte(self, x=1500, y=8900):
        a, b = self.p(x, y); F = self.F; r = 5.5
        F.circ(a, b, r, st=CINZA, w=.6)
        ang = math.radians(90 - 126)
        ux, uy = math.cos(ang), math.sin(ang)
        F.poly([(a + r * ux, b + r * uy), (a - 1.6 * uy, b + 1.6 * ux), (a + 1.6 * uy, b - 1.6 * ux)], fill=PRETO, st=None)
        F.t(a + (r + 2.8) * ux, b + (r + 2.8) * uy - 1, 'N', 8, 'B', PRETO, 'c')

    def tag(self, x, y, s, alvo=None, cor=NOVA):
        if alvo:
            self.l((x, y), alvo, cor, .7)
        a, b = self.p(x, y); w = pdfmetrics.stringWidth(s, 'B', 7) / MM + 2.4
        self.F.rect(a - w / 2, b - 1.8, a + w / 2, b + 1.8, fill='#ffffff', st=cor, w=.8)
        self.F.t(a, b - .85, s, 7, 'B', cor, 'c')
