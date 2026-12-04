"""Motor de folhas: guarda primitivas em coordenadas de modelo (mm) e grava DXF R12 + PDF A3 em escala.

Cada folha é um quadro A3 (420 × 297 mm de papel) desenhado no modelo na escala da folha
(1:20 → 8400 × 5940 mm), lado a lado abaixo da planta base. As vistas são cópias transladadas
(sem escala) da geometria real, então as medidas lidas no CAD são reais.
"""
import math

# cor ACI, tipo de linha, espessura no papel (mm), cor de impressão
LAYERS = {
    'FOLHA':        (7, 'CONTINUOUS', 0.50, (0, 0, 0)),
    'FOLHA-FINO':   (8, 'CONTINUOUS', 0.18, (90, 90, 90)),
    'CARIMBO':      (7, 'CONTINUOUS', 0.25, (0, 0, 0)),
    'TXT':          (7, 'CONTINUOUS', 0.18, (20, 20, 20)),
    'TXT-NOTA':     (8, 'CONTINUOUS', 0.13, (80, 80, 80)),
    'COTA':         (8, 'CONTINUOUS', 0.13, (70, 70, 70)),
    'A-PAREDE':     (7, 'CONTINUOUS', 0.50, (0, 0, 0)),
    'A-PAREDE-POCHE': (8, 'CONTINUOUS', 0.0, (150, 150, 150)),
    'A-PAREDE-NOVA': (30, 'CONTINUOUS', 0.50, (210, 110, 0)),
    'A-CONTEXTO':   (8, 'CONTINUOUS', 0.18, (150, 150, 150)),
    'A-AT':         (8, 'CONTINUOUS', 0.25, (110, 110, 110)),
    'A-LOUCA':      (8, 'CONTINUOUS', 0.25, (60, 60, 60)),
    'A-MOBIL':      (8, 'CONTINUOUS', 0.25, (60, 60, 60)),
    'A-OCULTO':     (8, 'DASHED', 0.18, (110, 110, 110)),
    'A-PORTA':      (4, 'CONTINUOUS', 0.30, (0, 120, 160)),
    'A-VIDRO':      (4, 'CONTINUOUS', 0.25, (0, 150, 180)),
    'A-CORTE':      (7, 'CONTINUOUS', 0.50, (0, 0, 0)),
    'A-VISTA':      (8, 'CONTINUOUS', 0.18, (90, 90, 90)),
    'A-REVEST':     (8, 'CONTINUOUS', 0.09, (175, 175, 175)),
    'BASE-ARQ':     (6, 'DASHED', 0.25, (190, 0, 190)),
    'BASE-PONTO':   (6, 'CONTINUOUS', 0.25, (190, 0, 190)),
    'NE-TAG':       (1, 'CONTINUOUS', 0.25, (200, 0, 0)),
    'DEMOLIR':      (1, 'DASHED', 0.35, (200, 0, 0)),
    'P-PISO':       (8, 'CONTINUOUS', 0.13, (140, 140, 140)),
    'P-CAIMENTO':   (1, 'CONTINUOUS', 0.25, (200, 0, 0)),
    'P-IMPER':      (4, 'DASHED', 0.30, (0, 150, 200)),
    'H-AF':         (5, 'CONTINUOUS', 0.45, (0, 70, 200)),
    'H-AQ':         (1, 'CONTINUOUS', 0.45, (215, 30, 30)),
    'H-MIST':       (200, 'CONTINUOUS', 0.45, (140, 40, 170)),
    'H-ESG':        (34, 'CONTINUOUS', 0.55, (130, 75, 20)),
    'H-VENT':       (8, 'DASHED', 0.30, (110, 110, 110)),
    'H-PONTO':      (7, 'CONTINUOUS', 0.30, (0, 0, 0)),
    'E-PONTO':      (3, 'CONTINUOUS', 0.30, (0, 140, 60)),
    'E-CIRC':       (3, 'DASHED', 0.25, (0, 140, 60)),
    'E-BASE':       (6, 'DASHED', 0.25, (190, 0, 190)),
    'L-LUM':        (5, 'CONTINUOUS', 0.35, (30, 120, 200)),
    'L-FITA':       (50, 'CONTINUOUS', 0.50, (225, 160, 30)),
    'L-FACHO':      (5, 'CONTINUOUS', 0.25, (60, 140, 215)),
    'L-FACHO-AUX':  (5, 'DASHED', 0.18, (110, 170, 225)),
    'X-AC':         (6, 'DASHED', 0.30, (200, 60, 160)),
    'E-CONFERIR':   (30, 'CONTINUOUS', 0.30, (224, 123, 0)),
    'X-DUTO':       (4, 'CONTINUOUS', 0.40, (0, 140, 170)),
    'X-DUTO-EIXO':  (4, 'CENTER', 0.18, (0, 140, 170)),
    'X-EXAUST':     (4, 'CONTINUOUS', 0.35, (0, 110, 140)),
    'F-FORRO':      (8, 'CONTINUOUS', 0.25, (90, 90, 90)),
    'F-LAJE':       (8, 'CONTINUOUS', 0.35, (60, 60, 60)),
    'PG-INTEIRA':   (8, 'CONTINUOUS', 0.13, (120, 120, 120)),
    'PG-CORTE':     (2, 'CONTINUOUS', 0.13, (205, 160, 40)),
    'PG-CORTE-F':   (2, 'CONTINUOUS', 0.0, (250, 232, 170)),
    'PG-EXCECAO-F': (1, 'CONTINUOUS', 0.0, (248, 190, 180)),
    'PG-OCULTO':    (8, 'DASHED', 0.13, (150, 150, 150)),
    'PG-GUARN':     (5, 'CONTINUOUS', 0.0, (15, 63, 98)),
    'PG-ABERT':     (7, 'CONTINUOUS', 0.35, (30, 30, 30)),
    'PG-PECA':      (8, 'CONTINUOUS', 0.30, (60, 60, 60)),
}
LTYPES = {'CONTINUOUS': None, 'DASHED': [6.0, -3.0], 'CENTER': [12.0, -2.0, 2.0, -2.0]}


class Doc:
    def __init__(self, scale_default=20):
        self.items = []          # (sheet, kind, layer, data)
        self.sheets = []         # dict(code, title, origin, scale)
        self.sd = scale_default

    # ---------------- folhas
    def sheet(self, code, title, sub, scale=None, idx=None):
        sc = scale or self.sd
        i = len(self.sheets) if idx is None else idx
        x = getattr(self, '_nextx', 0.0)
        org = (x, -9500.0 - 297 * sc)            # quadros lado a lado, abaixo da planta base
        self._nextx = x + 420 * sc + 1000.0
        s = dict(code=code, title=title, sub=sub, scale=sc, origin=org, n=i)
        self.sheets.append(s)
        return s

    def P(self, s, x, y):
        """papel (mm) → modelo"""
        return (s['origin'][0] + x * s['scale'], s['origin'][1] + y * s['scale'])

    # ---------------- primitivas (coordenadas de modelo)
    def add(self, s, kind, layer, **d):
        assert layer in LAYERS, layer
        self.items.append((s['code'], kind, layer, d))

    def line(self, s, a, b, layer): self.add(s, 'line', layer, a=a, b=b)
    def pl(self, s, pts, layer, closed=False): self.add(s, 'pl', layer, pts=list(pts), closed=closed)
    def rect(self, s, a, b, layer): self.pl(s, [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], layer, True)
    def circle(self, s, c, r, layer): self.add(s, 'circle', layer, c=c, r=r)
    def arc(self, s, c, r, a0, a1, layer): self.add(s, 'arc', layer, c=c, r=r, a0=a0, a1=a1)
    def solid(self, s, pts, layer): self.add(s, 'solid', layer, pts=list(pts))
    def text(self, s, p, t, h, layer='TXT', align='L', rot=0.0, bold=False):
        """h = altura no papel (mm)"""
        self.add(s, 'text', layer, p=p, t=t, h=h * s['scale'], align=align, rot=rot, bold=bold)


class View:
    """Vista: mapeia coordenadas do mundo (mm) para o modelo dentro de uma folha (translação pura)."""
    def __init__(self, doc, s, world_min, paper_at, detail_scale=None):
        """detail_scale: escala própria da vista (ex. 5 para 1:5) numa folha de outra escala."""
        self.d, self.s = doc, s
        self.k = s['scale'] / detail_scale if detail_scale else 1.0
        ox, oy = doc.P(s, *paper_at)
        self.dx, self.dy = ox - world_min[0] * self.k, oy - world_min[1] * self.k

    def T(self, p): return (p[0] * self.k + self.dx, p[1] * self.k + self.dy)
    def line(self, a, b, L): self.d.line(self.s, self.T(a), self.T(b), L)
    def pl(self, pts, L, closed=False): self.d.pl(self.s, [self.T(p) for p in pts], L, closed)
    def rect(self, a, b, L): self.d.rect(self.s, self.T(a), self.T(b), L)
    def circle(self, c, r, L): self.d.circle(self.s, self.T(c), r * self.k, L)
    def arc(self, c, r, a0, a1, L): self.d.arc(self.s, self.T(c), r * self.k, a0, a1, L)
    def solid(self, pts, L): self.d.solid(self.s, [self.T(p) for p in pts], L)
    def text(self, p, t, h, L='TXT', align='L', rot=0.0, bold=False): self.d.text(self.s, self.T(p), t, h, L, align, rot, bold)
    def poly_fill(self, pts, L):
        """polígono preenchido (vira hatch sólido no CADCraft)"""
        self.d.add(self.s, 'fill', L, pts=[self.T(p) for p in pts])

    # cota alinhada simples (horizontal ou vertical)
    def dim(self, a, b, off, txt=None, h=2.0):
        (x0, y0), (x1, y1) = a, b
        if abs(y1 - y0) < 1e-6:   # horizontal
            y = y0 + off
            self.line((x0, y0), (x0, y), 'COTA'); self.line((x1, y1), (x1, y), 'COTA'); self.line((x0, y), (x1, y), 'COTA')
            for x in (x0, x1): self.line((x - 25, y - 25), (x + 25, y + 25), 'COTA')
            self.text(((x0 + x1) / 2, y + 30), txt or '%d' % round(abs(x1 - x0)), h, 'COTA', 'C')
        else:                      # vertical
            x = x0 + off
            self.line((x0, y0), (x, y0), 'COTA'); self.line((x1, y1), (x, y1), 'COTA'); self.line((x, y0), (x, y1), 'COTA')
            for y in (y0, y1): self.line((x - 25, y - 25), (x + 25, y + 25), 'COTA')
            self.text((x - 30, (y0 + y1) / 2), txt or '%d' % round(abs(y1 - y0)), h, 'COTA', 'C', rot=90)

    def tag(self, p, t, h=2.2, L='TXT', r=None):
        if r: self.circle(p, r, L)
        self.text((p[0], p[1] - h * self.s['scale'] * 0.35), t, h, L, 'C')

    def leader(self, a, b, t, h=2.0, L='TXT', align='L'):
        self.line(a, b, L if L.startswith(('TXT', 'NE')) else L)
        self.circle(a, 12, L)
        self.text((b[0] + (25 if align == 'L' else -25), b[1] - 15), t, h, L, align)


# ---------------------------------------------------------------- DXF R12
def _dxf_pairs(out, *kv):
    for k, v in zip(kv[::2], kv[1::2]):
        out.append('%3d' % k); out.append(str(v))


def write_dxf(doc, path):
    o = []
    xs, ys = [], []
    for _, kind, _, d in doc.items:
        for k in ('a', 'b', 'c', 'p'):
            if k in d: xs.append(d[k][0]); ys.append(d[k][1])
        for p in d.get('pts', []): xs.append(p[0]); ys.append(p[1])
    _dxf_pairs(o, 0, 'SECTION', 2, 'HEADER', 9, '$ACADVER', 1, 'AC1009', 9, '$DWGCODEPAGE', 3, 'ANSI_1252',
               9, '$INSUNITS', 70, 4, 9, '$LTSCALE', 40, 20.0,
               9, '$EXTMIN', 10, min(xs), 20, min(ys), 30, 0.0, 9, '$EXTMAX', 10, max(xs), 20, max(ys), 30, 0.0, 0, 'ENDSEC')
    _dxf_pairs(o, 0, 'SECTION', 2, 'TABLES')
    _dxf_pairs(o, 0, 'TABLE', 2, 'LTYPE', 70, len(LTYPES))
    for n, pat in LTYPES.items():
        if pat is None:
            _dxf_pairs(o, 0, 'LTYPE', 2, n, 70, 0, 3, 'Solid line', 72, 65, 73, 0, 40, 0.0)
        else:
            _dxf_pairs(o, 0, 'LTYPE', 2, n, 70, 0, 3, n.title(), 72, 65, 73, len(pat), 40, sum(abs(x) for x in pat))
            for x in pat: _dxf_pairs(o, 49, x)
    _dxf_pairs(o, 0, 'ENDTAB')
    _dxf_pairs(o, 0, 'TABLE', 2, 'LAYER', 70, len(LAYERS) + 1)
    _dxf_pairs(o, 0, 'LAYER', 2, '0', 70, 0, 62, 7, 6, 'CONTINUOUS')
    for n, (aci, lt, _, _) in LAYERS.items():
        _dxf_pairs(o, 0, 'LAYER', 2, n, 70, 0, 62, aci, 6, lt)
    _dxf_pairs(o, 0, 'ENDTAB')
    _dxf_pairs(o, 0, 'TABLE', 2, 'STYLE', 70, 1, 0, 'STYLE', 2, 'STANDARD', 70, 0, 40, 0.0, 41, 0.85, 50, 0.0, 71, 0, 42, 2.5, 3, 'arial.ttf', 4, '', 0, 'ENDTAB')
    _dxf_pairs(o, 0, 'ENDSEC')
    _dxf_pairs(o, 0, 'SECTION', 2, 'ENTITIES')
    for _, kind, L, d in doc.items:
        if kind == 'line':
            _dxf_pairs(o, 0, 'LINE', 8, L, 10, d['a'][0], 20, d['a'][1], 30, 0.0, 11, d['b'][0], 21, d['b'][1], 31, 0.0)
        elif kind == 'pl':
            _dxf_pairs(o, 0, 'POLYLINE', 8, L, 66, 1, 10, 0.0, 20, 0.0, 30, 0.0, 70, 1 if d['closed'] else 0)
            for p in d['pts']: _dxf_pairs(o, 0, 'VERTEX', 8, L, 10, p[0], 20, p[1], 30, 0.0)
            _dxf_pairs(o, 0, 'SEQEND', 8, L)
        elif kind == 'circle':
            _dxf_pairs(o, 0, 'CIRCLE', 8, L, 10, d['c'][0], 20, d['c'][1], 30, 0.0, 40, d['r'])
        elif kind == 'arc':
            _dxf_pairs(o, 0, 'ARC', 8, L, 10, d['c'][0], 20, d['c'][1], 30, 0.0, 40, d['r'], 50, d['a0'] % 360, 51, d['a1'] % 360)
        elif kind == 'solid':
            p = d['pts']
            _dxf_pairs(o, 0, 'SOLID', 8, L, 10, p[0][0], 20, p[0][1], 30, 0.0, 11, p[1][0], 21, p[1][1], 31, 0.0,
                       12, p[3][0], 22, p[3][1], 32, 0.0, 13, p[2][0], 23, p[2][1], 33, 0.0)
        elif kind == 'text':
            al = {'L': 0, 'C': 1, 'R': 2}[d['align']]
            t = d['t']
            for a, b in (('→', '->'), ('≥', '>='), ('≤', '<='), ('≈', '~'), ('–', '-'), ('—', '-'), ('²', '2'), ('³', '3')):
                t = t.replace(a, b)
            kv = [0, 'TEXT', 8, L, 10, d['p'][0], 20, d['p'][1], 30, 0.0, 40, d['h'], 1, t, 50, d['rot'], 7, 'STANDARD']
            if al: kv += [72, al, 11, d['p'][0], 21, d['p'][1], 31, 0.0]
            _dxf_pairs(o, *kv)
    _dxf_pairs(o, 0, 'ENDSEC', 0, 'EOF')
    with open(path, 'w', encoding='cp1252', errors='replace', newline='\r\n') as f:
        f.write('\n'.join(o) + '\n')


# ---------------------------------------------------------------- PDF
def write_pdf(doc, path):
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    c = canvas.Canvas(str(path), pagesize=(420 * mm, 297 * mm))
    c.setTitle('MaxHaus 81 · Banheiro · Executivo EB-R00')
    for s in doc.sheets:
        sc, (ox, oy) = s['scale'], s['origin']
        M = lambda p: ((p[0] - ox) / sc * mm, (p[1] - oy) / sc * mm)
        items = [it for it in doc.items if it[0] == s['code']]
        # ordem: sólidos primeiro
        items.sort(key=lambda it: 0 if it[1] == 'solid' else 1)
        for _, kind, L, d in items:
            aci, lt, lw, rgb = LAYERS[L]
            col = tuple(v / 255 for v in rgb)
            c.setStrokeColorRGB(*col); c.setFillColorRGB(*col)
            c.setLineWidth(max(lw, 0.05) * mm)
            pat = LTYPES.get(lt)
            c.setDash([abs(x) * mm * 0.6 for x in pat]) if pat else c.setDash([])
            if kind == 'line':
                a, b = M(d['a']), M(d['b']); c.line(*a, *b)
            elif kind == 'pl':
                p = c.beginPath(); pts = [M(q) for q in d['pts']]
                p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
                if d['closed']: p.close()
                c.drawPath(p, stroke=1, fill=0)
            elif kind == 'circle':
                x, y = M(d['c']); c.circle(x, y, d['r'] / sc * mm, stroke=1, fill=0)
            elif kind == 'arc':
                x, y = M(d['c']); r = d['r'] / sc * mm
                a0, a1 = d['a0'] % 360, d['a1'] % 360
                ext = (a1 - a0) % 360 or 360
                c.arc(x - r, y - r, x + r, y + r, a0, ext)
            elif kind == 'solid':
                c.setDash([]); p = c.beginPath(); pts = [M(q) for q in d['pts']]
                p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close()
                c.drawPath(p, stroke=0, fill=1)
            elif kind == 'text':
                c.setDash([]); x, y = M(d['p']); h = d['h'] / sc * mm
                font = 'Helvetica-Bold' if d['bold'] else 'Helvetica'
                c.setFont(font, h / 0.72)  # altura de maiúscula ≈ 0,72 do corpo
                c.saveState(); c.translate(x, y); c.rotate(d['rot'])
                {'L': c.drawString, 'C': c.drawCentredString, 'R': c.drawRightString}[d['align']](0, 0, d['t'])
                c.restoreState()
        c.showPage()
    c.save()
