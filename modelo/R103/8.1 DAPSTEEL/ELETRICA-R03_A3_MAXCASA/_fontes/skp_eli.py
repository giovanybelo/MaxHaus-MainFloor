# -*- coding: utf-8 -*-
"""ELI-R03 → acrescenta ao modelo 3D R102 (no mesmo arquivo) o grupo da elétrica integrada:
evaporadoras, pontos, eletrodutos por circuito (rotas da ELI-09), drenos e linhas de AC.
Remove antes qualquer grupo 'ELI-R03 |' anterior (rodar de novo substitui).
Uso: SU_VERSION=2024 /usr/bin/python3 -I skp_eli.py <modelo.skp> <saida.skp>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(B, '2.1. Lightining', '2026-12-01_IL_R07_CAD_A3_MAXCASA', '_fontes'))
from su_api import *
sys.path.insert(0, HERE)
src, out = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], os.path.join(HERE, '..')]
import gerar as G
import dados as D
import cabos as CB
SKP_DX, SKP_DY = 3.929, 4.705
IN = 1 / 0.0254
def P(x, y, z): return P3((x / 1000 - SKP_DX) * IN, (y / 1000 - SKP_DY) * IN, (z / 1000) * IN)

m = load(src); es = ref('SUModelGetEntities', m)
old = [fn('SUGroupToEntity', g) for g in groups(es) if string('SUGroupGetName', g).startswith('ELI-R03 |')]
if old: ok('SUEntitiesErase', es, C.c_size_t(len(old)), (Ref * len(old))(*old))
LAYER = {}
def layer(name):
    if name in LAYER: return LAYER[name]
    l = ref('SULayerCreate'); ok('SULayerSetName', l, name.encode()); ok('SUModelAddLayers', m, C.c_size_t(1), (Ref * 1)(l)); LAYER[name] = l; return l
MAT = {}
def mat(name, hexc):
    if name in MAT: return MAT[name]
    if len(hexc) == 4: hexc = '#' + ''.join(ch * 2 for ch in hexc[1:])
    r, g, b = int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16)
    ma = ref('SUMaterialCreate'); ok('SUMaterialSetName', ma, name.encode()); ok('SUMaterialSetColor', ma, C.byref(Color(r, g, b, 255)))
    ok('SUModelAddMaterials', m, C.c_size_t(1), (Ref * 1)(ma)); MAT[name] = ma; return ma
def group(parent, name, lay=None):
    g = ref('SUGroupCreate'); ok('SUGroupSetName', g, name.encode()); ok('SUEntitiesAddGroup', parent, g)
    if lay: ok('SUDrawingElementSetLayer', fn('SUGroupToDrawingElement', g), layer(lay))
    return ref('SUGroupGetEntities', g)
NF = [0]
def face(ents, pts, ma):
    n = len(pts); arrp = (P3 * n)(*pts); loop = ref('SULoopInputCreate')
    for i in range(n): ok('SULoopInputAddVertexIndex', loop, C.c_size_t(i))
    f = Ref(); r = fn('SUFaceCreate', C.byref(f), arrp, C.byref(loop))
    if r: return
    ok('SUFaceSetFrontMaterial', f, ma); ok('SUFaceSetBackMaterial', f, ma); ok('SUEntitiesAddFaces', ents, C.c_size_t(1), (Ref * 1)(f)); NF[0] += 1
def box(ents, x0, x1, y0, y1, z0, z1, ma):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    if x1 - x0 < 1 or y1 - y0 < 1 or z1 - z0 < 1: return
    v = P
    for q in [[v(x0, y0, z0), v(x0, y1, z0), v(x1, y1, z0), v(x1, y0, z0)], [v(x0, y0, z1), v(x1, y0, z1), v(x1, y1, z1), v(x0, y1, z1)],
              [v(x0, y0, z0), v(x1, y0, z0), v(x1, y0, z1), v(x0, y0, z1)], [v(x0, y1, z0), v(x0, y1, z1), v(x1, y1, z1), v(x1, y1, z0)],
              [v(x0, y0, z0), v(x0, y0, z1), v(x0, y1, z1), v(x0, y1, z0)], [v(x1, y0, z0), v(x1, y1, z0), v(x1, y1, z1), v(x1, y0, z1)]]:
        face(ents, q, ma)
def tubo(ents, pts3, ma, r=12):
    for (a, b) in zip(pts3, pts3[1:]):
        box(ents, min(a[0], b[0]) - r, max(a[0], b[0]) + r, min(a[1], b[1]) - r, max(a[1], b[1]) + r, min(a[2], b[2]) - r, max(a[2], b[2]) + r, ma)

root = group(es, 'ELI-R03 | Eletrica integrada, ar e cabeamento | 02/12/2026')
# evaporadoras
ge = group(root, 'ELI-R03 | evaporadoras AC-S, AC-Q1, AC-Q4', 'ELI-R03 | ar-condicionado')
branco = mat('ELI-R03 | evaporadora branca', '#f4f4f2')
for a in D.AC:
    x0, x1, y0, y1 = a['box']; z0, z1 = a['h']
    box(group(ge, '%s | %s BTU | %s' % (a['id'], a['btu'], a['circ'])), x0, x1, y0, y1, z0, z1, branco)
# linhas frigorígenas e drenos
azul = mat('ELI-R03 | linha frigorigena', '#0d47a1'); ciano = mat('ELI-R03 | dreno', '#00a5b5')
gl = group(root, 'ELI-R03 | linhas de AC e drenos', 'ELI-R03 | ar-condicionado')
for a in D.AC:
    tubo(gl, [(x, y, 2520) for x, y in a['rota']], azul, 18)
tubo(gl, [(x, y, 2520) for x, y in D.TRONCO_AC], azul, 22)
tubo(gl, [(x, y, 2150) for x, y in D.DRENO_AC], ciano, 12)
tubo(gl, [(x, y, 2050) for x, y in D.DRENO_Q4], ciano, 12)
# eletrodutos por circuito
CABS = G.CAB(); PT = {p['id']: p for p in D.PONTOS}
def h_of(pid, seg_pt):
    if pid in PT: return PT[pid]['h']
    for a in D.AC:
        if a['id'] == pid: return 2300
    return 2440
gc = group(root, 'ELI-R03 | eletrodutos (rotas da ELI-09)', 'ELI-R03 | cabeamento')
porc = {}
for i, s in enumerate(CABS['seg'], 1):
    col = G.CIRC_CORES.get(s['circ'], '#555555')
    ma = mat('ELI-R03 | circuito %s' % s['circ'], col)
    (ax, ay), (bx, by), (cx, cy) = s['rota']
    ha, hb = h_of(s['de'], None), h_of(s['para'], None)
    if s['via'] == 'parede':
        z = max(ha, hb); pts = [(ax, ay, ha), (ax, ay, z), (bx, by, z), (cx, cy, z), (cx, cy, hb)]
    else:
        z = 2590; pts = [(ax, ay, ha), (ax, ay, z), (bx, by, z), (cx, cy, z), (cx, cy, hb)]
    if s['circ'] not in porc: porc[s['circ']] = group(gc, 'circuito %s' % s['circ'])
    tubo(porc[s['circ']], pts, ma, 10)
# pontos
gp = group(root, 'ELI-R03 | pontos (caixas)', 'ELI-R03 | pontos')
preto = mat('ELI-R03 | comando', '#111111')
for p in D.PONTOS:
    if p['status'] not in CB.ATIVOS: continue
    col = '#111111' if p['cat'] == 'CMD' else G.CIRC_CORES.get(p['circ'], '#777777')
    ma = mat('ELI-R03 | ponto %s' % col, col)
    x, y, h = p['x'], p['y'], p['h']
    box(group(gp, '%s | %s | h %d' % (p['id'], p['cat'], h)), x - 45, x + 45, y - 45, y + 45, h - 45, h + 45, ma)
tmp = out + '.partial.skp'
ok('SUModelSaveToFile', m, tmp.encode())
print('faces', NF[0], 'segmentos', len(CABS['seg']), flush=True)
os.replace(tmp, out)
os._exit(0)
