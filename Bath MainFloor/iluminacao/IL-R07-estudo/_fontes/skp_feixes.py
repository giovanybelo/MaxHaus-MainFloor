# -*- coding: utf-8 -*-
"""Gera MaxHaus_IL-R04_Feixes.skp (SketchUp 2024 SDK) no MESMO sistema de coordenadas do R100.
Importar no R100 com Arquivo > Importar, inserindo na origem (0,0,0). NÃO altera o R100.
Uso: SU_VERSION=2024 /usr/bin/python3 skp_feixes.py <pasta_saida>"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_api import *
from design import *

out_dir = sys.argv[1]
final = os.path.join(out_dir, 'MaxHaus_IL-R07_Feixes.skp')
tmp = final + '.partial.skp'
if os.path.exists(tmp): os.remove(tmp)

IN = 1 / 0.0254
def P(x, y, z):
    X, Y, Z = to_skp(x, y, z); return P3(X * IN, Y * IN, Z * IN)

m = Ref(); ok('SUModelCreate', C.byref(m)); es = ref('SUModelGetEntities', m)
lib.SUMaterialSetOpacity.argtypes = [Ref, C.c_double]

LAYER = {}
def layer(name):
    if name in LAYER: return LAYER[name]
    l = ref('SULayerCreate'); ok('SULayerSetName', l, name.encode()); ok('SUModelAddLayers', m, C.c_size_t(1), (Ref * 1)(l))
    LAYER[name] = l; return l
MAT = {}
def mat(name, rgb, op=1.0):
    if name in MAT: return MAT[name]
    ma = ref('SUMaterialCreate'); ok('SUMaterialSetName', ma, name.encode()); co = Color(*rgb, 255); ok('SUMaterialSetColor', ma, C.byref(co))
    if op < 1:
        ok('SUMaterialSetOpacity', ma, C.c_double(op)); ok('SUMaterialSetUseOpacity', ma, C.c_bool(True))
    ok('SUModelAddMaterials', m, C.c_size_t(1), (Ref * 1)(ma)); MAT[name] = ma; return ma
def group(parent, name, lay=None):
    g = ref('SUGroupCreate'); ok('SUGroupSetName', g, name.encode()); ok('SUEntitiesAddGroup', parent, g)
    if lay: ok('SUDrawingElementSetLayer', fn('SUGroupToDrawingElement', g), layer(lay))
    return g, ref('SUGroupGetEntities', g)
NF = [0]
def face(ents, pts, ma, hide_edges=False):
    n = len(pts); arrp = (P3 * n)(*pts); loop = ref('SULoopInputCreate')
    for i in range(n): ok('SULoopInputAddVertexIndex', loop, C.c_size_t(i))
    f = Ref(); r = fn('SUFaceCreate', C.byref(f), arrp, C.byref(loop))
    if r: return None
    ok('SUFaceSetFrontMaterial', f, ma); ok('SUFaceSetBackMaterial', f, ma)
    ok('SUEntitiesAddFaces', ents, C.c_size_t(1), (Ref * 1)(f)); NF[0] += 1
    if hide_edges:
        for e in arr('SUFace', 'Edges', f): ok('SUDrawingElementSetHidden', fn('SUEdgeToDrawingElement', e), C.c_bool(True))
    return f
def box(ents, x0, x1, y0, y1, z0, z1, ma):
    v = lambda a, b, c: P(a, b, c)
    for q in [[v(x0, y0, z0), v(x0, y1, z0), v(x1, y1, z0), v(x1, y0, z0)], [v(x0, y0, z1), v(x1, y0, z1), v(x1, y1, z1), v(x0, y1, z1)],
              [v(x0, y0, z0), v(x1, y0, z0), v(x1, y0, z1), v(x0, y0, z1)], [v(x0, y1, z0), v(x0, y1, z1), v(x1, y1, z1), v(x1, y1, z0)],
              [v(x0, y0, z0), v(x0, y0, z1), v(x0, y1, z1), v(x0, y1, z0)], [v(x1, y0, z0), v(x1, y1, z0), v(x1, y1, z1), v(x1, y0, z1)]]:
        face(ents, q, ma)
def sphere(ents, c, r, ma, nu=16, nv=10):
    for i in range(nv):
        a0, a1 = math.pi * i / nv - math.pi / 2, math.pi * (i + 1) / nv - math.pi / 2
        for j in range(nu):
            b0, b1 = 2 * math.pi * j / nu, 2 * math.pi * (j + 1) / nu
            pt = lambda a, b: P(c[0] + r * math.cos(a) * math.cos(b), c[1] + r * math.cos(a) * math.sin(b), c[2] + r * math.sin(a))
            if i == 0: face(ents, [pt(a0, b0), pt(a1, b1), pt(a1, b0)], ma, True)
            elif i == nv - 1: face(ents, [pt(a0, b0), pt(a0, b1), pt(a1, b0)], ma, True)
            else: face(ents, [pt(a0, b0), pt(a0, b1), pt(a1, b1), pt(a1, b0)], ma, True)

preto = mat('IL-R07 | preto fosco (trilho/spot)', (25, 25, 25))
ctx_w = mat('IL-R07 | contexto parede', (225, 222, 215))
ctx_f = mat('IL-R07 | contexto mobiliário', (190, 185, 175), 0.55)
root, rents = group(es, 'IL-R07 | planta base · Living/Hall/Quarto + Quarto 2 + Banheiro | feixes 01/12/2026')

# contexto (ocultar a tag ao importar no R100)
cg, ce = group(rents, 'Contexto R100 simplificado (ocultar no R100)', 'IL-R07 | 00 contexto (ocultar no R100)')
for b in BOX:
    box(ce, b[0], b[1], b[2], b[3], b[4], b[5], ctx_w if b[7] == 'W' else ctx_f)
box(ce, 0, 7849, 0, 9432, -20, 0, ctx_w)

res = build()
rgbs = {k: v['rgb'] for k, v in CIRC.items()}
for tid, cc, a, b, pecas, alim in TRILHOS:
    g, ge = group(rents, '%s | trilho %s | circ. %s' % (tid, pecas, cc), 'IL-R07 | %s trilhos e corpos' % cc)
    x0, x1 = sorted([a[0], b[0]]); y0, y1 = sorted([a[1], b[1]])
    box(ge, x0, x1 if x1 > x0 else x0 + 1, y0 - 17, y1 + 17, LAJE - 34, LAJE, preto)
for r in res:
    cc = r['circ']; rgb = rgbs[cc]
    beam = mat('IL-R07 | feixe %s' % cc, rgb, 0.28)
    sx, sy, sz = r['src']
    if r['circ'] in ('K1D', 'K2D', 'B1'):   # R07 · embutido no forro (Quarto 2 quadrado / banheiro redondo)
        h = 45 if r['circ'] != 'B1' else 35
        g, ge = group(rents, '%s | embutido · %s' % (r['id'], r['func']), 'IL-R07 | %s corpos' % cc)
        box(ge, sx - h, sx + h, sy - h, sy + h, sz, sz + 60, preto)
    if sz < 2000:   # arandela de parede
        g, ge = group(rents, '%s | corpo · %s' % (r['id'], r['func']), 'IL-R07 | %s corpos' % cc)
        box(ge, sx - 40, sx + 40, sy - 30, sy + 30, sz - 40, sz + 40, preto)
    # cone até a primeira superfície
    g, ge = group(rents, '%s | feixe %d° · %d lm · centro ~%d lx em %s · %s' % (r['id'], r['ang'], r['lm'], r['lux'], r['center_surf'], r['func']),
                  'IL-R07 | %s feixes' % cc)
    rays = r['rays']; apex = P(*r['src'])
    for i in range(len(rays)):
        p, q = rays[i], rays[(i + 1) % len(rays)]
        face(ge, [apex, P(*p), P(*q)], beam, True)
# pares Stella Square Out 100 × 100 × 120
for pid_, pt, cc, (x, y), tipo in PLAFONS:
    g, ge = group(rents, '%s | %s · ponto %s' % (pid_, tipo, pt), 'IL-R07 | %s corpos' % cc)
    box(ge, x - 125, x - 25, y - 50, y + 50, LAJE - 120, LAJE, preto)
    box(ge, x + 25, x + 125, y - 50, y + 50, LAJE - 120, LAJE, preto)
# R07 · fitas LED do espelho (2700K)
fl = mat('IL-R07 | fita LED 2700K', (255, 200, 120))
for fid, cc, a_, b_, pos in FITAS:
    g, ge = group(rents, '%s | fita LED 24 V 2700K IRC 90 IP65 · 1,60 m · %s' % (fid, pos), 'IL-R07 | B2 fitas do espelho')
    box(ge, a_[0], a_[0] + 12, a_[1], b_[1], a_[2] - 8, a_[2] + 8, fl)
# Zettelz sobre a mesa
zw = mat('IL-R07 | Zettelz papel (luz)', (250, 240, 220), 0.6)
z = ZETTELZ; zc = z['base'] + z['diam'] / 2
g, ge = group(rents, 'Z1 | Zettelz Ø80 sobre a mesa · base +%d · caixa em PE-02 + gancho' % z['base'], 'IL-R07 | L2D pendente mesa')
sphere(ge, (z['x'], z['y'], zc), z['diam'] / 2, zw)
box(ge, z['x'] - 3, z['x'] + 3, z['y'] - 3, z['y'] + 3, zc + z['diam'] / 2, LAJE, preto)

ok('SUModelSaveToFile', m, tmp.encode()); ok('SUModelRelease', C.byref(m))
# verificação: reabrir e contar
m2 = load(tmp); es2 = ref('SUModelGetEntities', m2)
top = groups(es2); assert len(top) == 1
inner = groups(ref('SUGroupGetEntities', top[0]))
names = [string('SUGroupGetName', g) for g in inner]
nl = count('SUModelGetNumLayers', m2)
ok('SUModelRelease', C.byref(m2))
os.replace(tmp, final)
rep = dict(arquivo=final, grupos=len(names), faces=NF[0], tags=nl, feixes=len([n for n in names if '| feixe' in n]),
           base_coordenadas='R100 (X = x/1000 - 3.929 ; Y = y/1000 - 4.705 m)', R100_alterado=False)
json.dump(rep, open(os.path.join(out_dir, '_fontes', 'verificacao_skp.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(rep)
