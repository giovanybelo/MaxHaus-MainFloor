# -*- coding: utf-8 -*-
"""Gera base_Q4_R09.dxf a partir do mestre R06: remove o que passa do novo alinhamento da porta (y 4845,
face interna da parede do banheiro). As peças são redesenhadas por q4_cad.py (ajustes_r09)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from r12ents import load

def bb(e):
    return (min(e['xs']), min(e['ys']), max(e['xs']), max(e['ys'])) if e['xs'] else None

def near(a, b, tol=3):
    return all(abs(x - y) <= tol for x, y in zip(a, b))

REMOVE_BOX = [  # (layer, bbox)
    ('Q4-MARC', (100, 2300, 700, 5065)), ('Q4-OCULTO', (100, 2300, 380, 5065)), ('Q4-OCULTO', (1890, 2300, 2140, 4830)),
    ('Q4-OCULTO', (1000, 5120, 2140, 5150)), ('Q4-CMD', (1420, 4615, 2085, 4960)), ('Q4-CMD', (1420, 2010, 2085, 4960)),
    ('Q4-CMD', (2085, 4960, 2085, 4960)), ('Q4-ILUM-LED', (380, 2320, 380, 5040)),
    ('Q4-AC', (100, 4200, 320, 5000)), ('Q4-COTA', (90, 100, 90, 5070)),
    # elevação oeste (x = 9000 + y)
    ('Q4-MARC', (11300, 6310, 14065, 6350)), ('Q4-MARC', (14005, 5600, 14065, 6310)),
    ('Q4-MARC', (11315, 6850, 12207, 7850)), ('Q4-MARC', (11315, 7180, 12207, 7180)), ('Q4-MARC', (11315, 7520, 12207, 7520)),
    ('Q4-MARC', (12237, 6850, 13129, 7850)), ('Q4-MARC', (12237, 7180, 13129, 7180)), ('Q4-MARC', (12237, 7520, 13129, 7520)),
    ('Q4-MARC', (13159, 6850, 14051, 7500)), ('Q4-MARC', (13159, 7180, 14051, 7180)),
    ('Q4-ELEV', (14065, 5600, 14065, 8060)), ('Q4-AC', (13200, 7600, 14000, 7900)), ('Q4-AC', (13230, 7640, 13970, 7640)),
    ('Q4-ELE', (13080, 7760, 13160, 7840)), ('Q4-ILUM-LED', (11320, 6840, 14040, 6840)),
    ('Q4-COTA', (11300, 6050, 14065, 6050)), ('Q4-COTA', (11282, 6032, 11318, 6068)), ('Q4-COTA', (14047, 6032, 14083, 6068)),
]
REMOVE_TXT = ['S1 a b c', 'AC-Q4 | espera dedicada', 'porta hall', 'AC-Q4', '2765', '4970']

def main():
    head, ents, tail = load(os.path.join(HERE, 'base_Q4_R06.dxf'))
    keep, out = [], 0
    for e in ents:
        b = bb(e)
        rm = any(e['L'] == L and b and near(b, box) for L, box in REMOVE_BOX)
        if e['t'] == 'TEXT' and any(e['txt'].strip().startswith(t) for t in REMOVE_TXT):
            rm = True
        if rm:
            out += 1
        else:
            keep.append(e)
    lines = []
    for c, v in head: lines += [c, v]
    for e in keep:
        for c, v in e['grp']: lines += [c, v]
    for c, v in tail: lines += [c, v]
    open(os.path.join(HERE, 'base_Q4_R09.dxf'), 'w', encoding='latin-1').write('\n'.join(lines) + '\n')
    print('removidas', out, 'mantidas', len(keep))

if __name__ == '__main__':
    main()
