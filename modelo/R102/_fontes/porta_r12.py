# -*- coding: utf-8 -*-
"""Q4-R12 no 3D R102: porta camarão (3 folhas, fechada) de y 4845 para y 5065, rente à face norte do pilar do banheiro;
armário técnico CT-01 do hall ocultado e marcado como SUPERADO (rack vai para o móvel da sala de TV, ELI-R03).
Uso: SU_VERSION=2024 /usr/bin/python3 -I -u porta_r12.py <entrada.skp> <saida.skp>"""
import sys, json, ctypes as C
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from su_api import *
DY = 220 / 25.4                                   # 4845 → 5065 (mm → pol)
src, out = sys.argv[1], sys.argv[2]
m = load(src); es = ref('SUModelGetEntities', m)
qe = None
for g in groups(es):
    if string('SUGroupGetName', g).startswith('R101 | INTEGRACAO'):
        for sg in groups(ref('SUGroupGetEntities', g)):
            if string('SUGroupGetName', sg).startswith('Q4-R10'): qe = ref('SUGroupGetEntities', sg)
assert qe
mov, ct = [], []
for g in groups(qe):
    n = string('SUGroupGetName', g); de = fn('SUGroupToDrawingElement', g); b = bounds(de)
    if (n.startswith('Porta camarao') or n.startswith('Vidro aramado')) and abs(b[1][1] * 1000 - 140) < 30:   # y 4845 → Y 0,140
        t = Transform(); ok('SUGroupGetTransform', g, C.byref(t)); t.values[13] += DY; ok('SUGroupSetTransform', g, C.byref(t))
        mov.append(n)
    elif n.startswith('CT-01'):
        ok('SUDrawingElementSetHidden', de, True); ok('SUGroupSetName', g, (n + ' | SUPERADO Q4-R12: rack na sala de TV (oculto)').encode()); ct.append(n)
assert len(mov) == 6 + 9 + 6 and len(ct) == 1, (len(mov), ct)
ok('SUModelSaveToFile', m, str(out).encode())
print(json.dumps({'movidos': len(mov), 'ocultos': ct}, ensure_ascii=False), flush=True)
import os; os._exit(0)
