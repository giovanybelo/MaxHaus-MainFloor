# -*- coding: utf-8 -*-
"""Caderno Alternativo A · REV. Y · geometria do MainFloor e utilitários de desenho.

mm, origem COMPAT-PB R00 (canto sudoeste externo; x para leste, y para norte).
Paredes existentes: as mesmas do caderno REV. X. Mudanças da REV. Y: R02, R05, P02 e P04."""
import math
import os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = os.environ.get('FONTES_LIBERATION', '/usr/share/fonts/truetype/liberation/')
pdfmetrics.registerFont(TTFont('R', FD + 'LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('B', FD + 'LiberationSans-Bold.ttf'))

REV, DATA = 'REV. Y', '26/12/2026'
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
    (3672, 3772, 2184, 3384), (3672, 3772, 4184, 4845), (2140, 3772, 4845, 5065),
    (3772, 4002, 3056, 3156), (4902, 7749, 3056, 3156), (2140, 2240, 100, 910)]
# R02: 150 mm. A face do box fica em y 2284 (banheiro 1420 x 2560 aprovado); os 50 mm a mais vão para o Quarto 1.
R02 = (2240, 3672, 2134, 2284)
R02A = (3672, 3772, 2134, 2184)            # arremate de 50 mm na quina leste
R05 = (2140, 2240, 910, 2284)              # fecha a passagem closet / quarto
R06 = (3672, 3772, 3384, 3484)             # complemento do vão da P02
NOVAS = {'R02': [R02, R02A], 'R05': [R05], 'R06': [R06]}

JANELAS = [('J01', 7749, 7849, 7921, 9021, 'y', 1.10, 1.63), ('J02', 7749, 7849, 5561, 7441, 'y', 1.88, 1.63),
           ('J03', 7749, 7849, 3511, 4531, 'y', 1.02, 1.63), ('J04', 7749, 7849, 991, 2171, 'y', 1.18, 1.63),
           ('J05', 2360, 3540, 0, 100, 'x', 1.18, 1.63), ('J06', 120, 2100, 0, 100, 'x', 1.98, 2.15)]
ESCADA = (1655, 4675, 6640, 7480)
AT_A = (100, 700, 1784, 2184)
AT_B = (2246, 2496, 2284, 3184)
CLARAB = (5171, 7091, 4790, 7791)
Y_P04 = 5065

AMB = {
    'Sala de estar': [(4490, 7480), (7749, 7480), (7749, 9331), (4490, 9331)],
    'Sala de TV': [(3772, 3156), (7749, 3156), (7749, 7480), (3772, 7480)],
    'Hall e escada': [(100, 5065), (3772, 5065), (3772, 7480), (753, 7480), (753, 5867), (100, 5867)],
    'Banheiro': [(2240, 2284), (3672, 2284), (3672, 4845), (2240, 4845)],
    'Quarto 2 / escritório': [(100, 100), (2140, 100), (2140, 5065), (100, 5065)],
    'Quarto 1 com closet': [(2240, 100), (7749, 100), (7749, 3056), (3772, 3056), (3772, 2134), (2240, 2134)],
}


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2e6


def perim(p):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:] + p[:1])) / 1000


def br(v, d=2):
    v = math.floor(v * 10 ** d + .5 + 1e-6) / 10 ** d          # meio arredonda para cima
    return ('%.*f' % (d, v)).replace('.', ',')


class Folha:
    """Desenha em mm de papel, origem embaixo à esquerda."""
    TOTAL = 15

    def __init__(self, path):
        self.c = canvas.Canvas(path, pagesize=(W * MM, H * MM))
        self.c.setTitle('MaxHaus 81 · Caderno Alternativo A · ' + REV)
        self.c.setAuthor('MaxHaus 81')
        self.n = 0

    def nova(self, num, titulo, sub, d1, d2, rodape):
        if self.n:
            self.c.showPage()
        self.n += 1
        self.c.bookmarkPage(num); self.c.addOutlineEntry('%s · %s' % (num, titulo), num)
        self.t(14, 285, 'MAXHAUS 81 / MAIN FLOOR · CADERNO ALTERNATIVO A · PAREDES NOVAS E QUARTO 2', 7.5, 'B', CINZA)
        self.t(406, 285, 'ALT. A · ' + REV, 7.5, 'B', MAG, 'r')
        self.t(14, 274.5, titulo, 21, 'B')
        self.t(406, 275.5, d1, 8.5, 'B', PRETO, 'r')
        self.t(14, 268, sub, 7.8, 'R', CINZA)
        self.t(406, 268, d2, 7.8, 'R', CINZA, 'r')
        self.l(14, 263, 406, 263, CLARO, .8)
        self.l(14, 18, 406, 18, CLARO, .8)
        self.t(14, 13.5, rodape, 7, 'R', CINZA)
        self.t(14, 7.5, 'NÃO LIBERADO PARA EXECUÇÃO SEM CONFERÊNCIA EM OBRA | CADERNO ALTERNATIVO A | ' + DATA, 7, 'B', MAG)
        self.t(406, 7.5, 'Alt. A · Prancha %s · folha %d de %d · %s' % (num, self.n, self.TOTAL, REV), 7, 'R', CINZA, 'r')

    def fim(self):
        self.c.save()

    # primitivas
    def _st(self, cor, w, dash):
        self.c.setStrokeColor(cor); self.c.setLineWidth(w); self.c.setDash(*([dash] if dash else [[]]))

    def l(self, x0, y0, x1, y1, cor=PRETO, w=.5, dash=None):
        self._st(cor, w, dash); self.c.line(x0 * MM, y0 * MM, x1 * MM, y1 * MM)

    def poly(self, pts, fill=None, st=PRETO, w=.5, dash=None, close=True):
        p = self.c.beginPath(); p.moveTo(pts[0][0] * MM, pts[0][1] * MM)
        for x, y in pts[1:]:
            p.lineTo(x * MM, y * MM)
        if close:
            p.close()
        if st:
            self._st(st, w, dash)
        if fill:
            self.c.setFillColor(fill)
        self.c.drawPath(p, stroke=1 if st else 0, fill=1 if fill else 0)

    def rect(self, x0, y0, x1, y1, **k):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **k)

    def circ(self, x, y, r, fill=None, st=PRETO, w=.5, dash=None):
        if st:
            self._st(st, w, dash)
        if fill:
            self.c.setFillColor(fill)
        self.c.circle(x * MM, y * MM, r * MM, stroke=1 if st else 0, fill=1 if fill else 0)

    def t(self, x, y, s, sz=8, f='R', cor=PRETO, al='l', rot=0, halo=False):
        c = self.c
        c.saveState(); c.translate(x * MM, y * MM); c.rotate(rot)
        wd = pdfmetrics.stringWidth(s, f, sz)
        dx = {'l': 0, 'c': -wd / 2, 'r': -wd}[al]
        if halo:
            c.setFillColor('#ffffff'); c.rect(dx - 1, -sz * .22, wd + 2, sz * .98, stroke=0, fill=1)
        c.setFillColor(cor); c.setFont(f, sz); c.drawString(dx, 0, s); c.restoreState()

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

    def tab(self, x, y, tit, cab, linhas, cols, sz=7.6, dir_=()):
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
        return y - 6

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
        c = self.F.c; a, b = self.p(x0, y0), self.p(x1, y1)
        c.saveState(); q = c.beginPath(); q.rect(a[0] * MM, a[1] * MM, (b[0] - a[0]) * MM, (b[1] - a[1]) * MM); c.clipPath(q, stroke=0)

    def solta(self):
        self.F.c.restoreState()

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
        F.c.saveState(); q = F.c.beginPath(); q.rect(a * MM, b * MM, (c - a) * MM, (d - b) * MM); F.c.clipPath(q, stroke=0)
        s = a - (d - b)
        while s < c:
            F.l(s, b, s + (d - b), d, cor, .5); s += passo
        F.c.restoreState()
        F.rect(a, b, c, d, st=cor, w=.9)

    def cota(self, pts, at, hor=True, sz=6.6, cor=CINZA, dec=2, un=1000, ref=None):
        """cadeia de cotas; pts em x (hor) ou y; at = posição da linha no modelo; ref = de onde saem as chamadas"""
        F = self.F
        for v in pts:
            a = self.p(v, at) if hor else self.p(at, v)
            F.l(a[0] - .9, a[1] - .9, a[0] + .9, a[1] + .9, cor, .7)
            if ref is not None:
                b = self.p(v, ref) if hor else self.p(ref, v)
                F.l(*a, *b, CLARO, .35)
        for u, v in zip(pts, pts[1:]):
            a, b = (self.p(u, at), self.p(v, at)) if hor else (self.p(at, u), self.p(at, v))
            F.l(*a, *b, cor, .4)
            s = br((v - u) / un, dec)
            tam = abs(b[0] - a[0]) if hor else abs(b[1] - a[1])
            wd = pdfmetrics.stringWidth(s, 'R', sz) / MM
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            fora = tam < wd + 1.2
            if hor:
                F.t(mx, my + (.8 if not fora else 2.0), s, sz, 'R', PRETO, 'c', halo=fora)
            else:
                F.t(mx - (.8 if not fora else 1.9), my, s, sz, 'R', PRETO, 'c', 90, halo=fora)

    # ---------------------------------------------------------------- planta base
    def base(self, nomes=True, areas=True, portas=True, escada=True, fundo='#f0f0f0', cinza=False, nova=True, ids=True, sz=8):
        F = self.F
        par = '#8c8c8c' if cinza else '#111111'
        if fundo:
            for q in AMB.values():
                self.poly(q, fill=fundo, st=None)
            for r in [(753, 653, 6330, 7330), (3672, 3772, 3484, 4184), (4002, 4902, 3056, 3156)]:
                self.rect(r, fill=fundo, st=None)
        for r in EXIST:
            self.rect(r, fill=par, st=par, w=.1)
        for j, x0, x1, y0, y1, ax, lg, hh in JANELAS:
            self.rect((x0, x1, y0, y1), fill='#ffffff', st=PRETO, w=.5)
            if ax == 'y':
                self.l(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), CINZA, .5)
            else:
                self.l((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), CINZA, .5)
        self.rect(AT_B, fill='#bdbdbd', st=CINZA, w=.4)
        self.rect(AT_A, fill='#fff3a8', st=CINZA, w=.5)
        if nova:
            for k in NOVAS:
                for r in NOVAS[k]:
                    self.hac(r)
        else:
            for k in NOVAS:
                for r in NOVAS[k]:
                    self.rect(r, fill=par, st=par, w=.1)
        if escada:
            x0, x1, y0, y1 = ESCADA
            self.rect(ESCADA, st=CINZA, w=.4)
            for i in range(1, 11):
                self.l((x0 + i * (x1 - x0) / 11,  y0), (x0 + i * (x1 - x0) / 11, y1), CINZA, .35)
        if portas:
            # P01, P02 (R07: para o hall, dobradiça norte), P03 e P04 camarão
            self.l((753, 7330), (1753, 7330), PRETO, 1.1); self.arco(753, 7330, 1000, 270, 360)
            self.l((3772, 4184), (4466, 4184), PRETO, 1.1); self.arco(3772, 4184, 694, 270, 360)
            self.l((4002, 3056), (4002, 2156), PRETO, 1.1); self.arco(4002, 3056, 900, 270, 360)
            self.l((100, Y_P04), (2140, Y_P04), AZUL, 1.3)
            for x in (780, 1460):
                self.circ(x, Y_P04, .5, fill='#ffffff', st=AZUL, w=.6)
            self.rect((100, 220, 5065, 5745), st=AZUL, w=.5, dash=[2, 1.5])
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
                               ('BANHEIRO', 3160, 3560, 'Banheiro'), ('QUARTO 2', 1300, 3500, 'Quarto 2 / escritório')]:
                self.t(x, y, n, sz if n != 'BANHEIRO' else sz - 1, 'B', PRETO, 'c')
                if areas:
                    self.t(x, y - 3.2 * self.e, br(area(AMB[k])) + ' m²', sz - 1.2, 'R', CINZA, 'c')
            self.t(2950, 1150, 'CLOSET', sz - 1.5, 'B', CINZA, 'c')
            self.t(400, 1950, 'AT-A', sz - 2, 'B', CINZA, 'c')
            self.t(2400, 2730, 'AT-B', sz - 2.4, 'B', '#333333', 'c', 90)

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
