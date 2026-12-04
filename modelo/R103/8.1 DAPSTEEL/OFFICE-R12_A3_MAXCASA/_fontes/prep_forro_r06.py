# -*- coding: utf-8 -*-
"""Gera forro_R06_Q4-09.dxf a partir da prancha Q4-08B da R06 (forro no contorno original do piso).
Tira o que a R09/R10 mudou: a linha da porta antiga em y 5065 (planta e corte) e o texto 'VAO DO HALL'.
A porta em y 4845 é redesenhada por q4_cad.py (q10)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from r12ents import load

def main():
    head, ents, tail = load(os.path.join(HERE, 'Q4-08B_Forro_Contorno_Original_R06.dxf'))
    keep, fora = [], 0
    for e in ents:
        xs, ys = e['xs'], e['ys']
        porta_planta = e['L'] == 'Q4-OCULTO' and xs and min(ys) == max(ys) == 5065
        porta_corte = e['L'] == 'Q4-OCULTO' and xs and min(xs) == max(xs) == 14065
        vao = e['t'] == 'TEXT' and e['txt'].strip() == 'VAO DO HALL'
        if porta_planta or porta_corte or vao:
            fora += 1
        else:
            keep.append(e)
    assert fora == 3, fora
    lines = []
    for c, v in head: lines += [c, v]
    for e in keep:
        for c, v in e['grp']: lines += [c, v]
    for c, v in tail: lines += [c, v]
    open(os.path.join(HERE, 'forro_R06_Q4-09.dxf'), 'w', encoding='latin-1').write('\n'.join(lines) + '\n')
    print('removidas', fora, 'mantidas', len(keep))

if __name__ == '__main__':
    main()
