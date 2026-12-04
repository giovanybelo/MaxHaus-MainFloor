# -*- coding: utf-8 -*-
"""Q4-R11 no 3D R102: nichos de livros leste com topo a +1,95 (AC-Q4 da ELI-R03 acima) e
3º vão dos nichos suspensos oeste de volta a +2,25 (o AC saiu da parede oeste).
Uso: SU_VERSION=2024 /usr/bin/python3 -I -u nichos_r11.py <entrada.skp> <saida.skp>"""
import sys, json, ctypes as C
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from su_api import *
src, out = sys.argv[1], sys.argv[2]
m = load(src); es = ref('SUModelGetEntities', m)
wood = next(mt for mt in arr('SUModel', 'Materials', m) if string('SUMaterialGetName', mt) == 'R101 | Tauari tom noz referencia')
def pos(p):
    x, y, z = p; return P3((x / 1000 - 3.929389) / .0254, (y / 1000 - 4.704955) / .0254, z / 25.4)
def face(e, pts):
    pts = (P3 * len(pts))(*[pos(p) for p in pts]); lo = ref('SULoopInputCreate')
    for i in range(len(pts)): ok('SULoopInputAddVertexIndex', lo, C.c_size_t(i))
    f = Ref(); ok('SUFaceCreate', C.byref(f), pts, C.byref(lo)); ok('SUFaceSetFrontMaterial', f, wood); ok('SUFaceSetBackMaterial', f, wood)
    ok('SUEntitiesAddFaces', e, C.c_size_t(1), (Ref * 1)(f))
def box(parent, name, a, b):
    g = ref('SUGroupCreate'); ok('SUGroupSetName', g, name.encode()); ok('SUEntitiesAddGroup', parent, g); ge = ref('SUGroupGetEntities', g)
    x, y, z = a; X, Y, Z = b
    v = [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z), (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)]
    for ids in [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]: face(ge, [v[i] for i in ids])
q = qe = None
for g in groups(es):
    if string('SUGroupGetName', g).startswith('R101 | INTEGRACAO'):
        for sg in groups(ref('SUGroupGetEntities', g)):
            if string('SUGroupGetName', sg).startswith('Q4-R10'): qe = ref('SUGroupGetEntities', sg)
assert qe
apagar, log = [], []
for g in groups(qe):
    n = string('SUGroupGetName', g); b = bounds(fn('SUGroupToDrawingElement', g))
    ybot = b[0][1] * 1000; ztop = round(b[1][2] * 1000)
    if n.startswith('Estante leste') and (n.endswith('lateral') or ztop == 2250):
        apagar.append(fn('SUGroupToEntity', g)); log.append([n, ztop])
    elif n.startswith('Nicho oeste') and ybot > -740:     # 3º vão inteiro (y 3975–4775)
        apagar.append(fn('SUGroupToEntity', g)); log.append([n, ztop])
assert len(apagar) == 10, log
ok('SUEntitiesErase', qe, C.c_size_t(len(apagar)), (Ref * len(apagar))(*apagar))
# leste: topo +1,95 em toda a extensão (y 2300–4550)
box(qe, 'Estante leste prateleira topo +1950 | Q4-R11', (1890, 2300, 1930), (2140, 4550, 1950))
for y in [2300, 3030, 3770, 4530]: box(qe, 'Estante leste lateral | Q4-R11', (1890, y, 1000), (2140, y + 20, 1950))
# oeste 3º vão: igual aos outros (+1,25 a +2,25)
a, b = 2315 + 2 * 830, 2300 + 3 * 830 - 15
for z in [1250, 1580, 1920, 2230]: box(qe, 'Nicho oeste prateleira | Q4-R11', (100, a, z), (380, b, z + 20))
for y in [a, b - 20]: box(qe, 'Nicho oeste lateral | Q4-R11', (100, y, 1250), (380, y + 20, 2250))
ok('SUModelSaveToFile', m, str(out).encode())
print(json.dumps({'apagados': log}, ensure_ascii=False), flush=True)
import os; os._exit(0)
