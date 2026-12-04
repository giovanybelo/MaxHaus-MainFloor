# -*- coding: utf-8 -*-
"""Gera base_Q4_R11.dxf a partir de base_Q4_R10.dxf: tira o nicho leste do corte transversal (+1,00 a +2,25),
redesenhado por q4_cad.py até +1,95 (AC-Q4 na parede do banheiro, ELI-R03, decisão 02/12)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from r12ents import load

def main():
    head, ents, tail = load(os.path.join(HERE, 'base_Q4_R10.dxf'))
    keep, fora = [], 0
    for e in ents:
        if e['L'] == 'Q4-MARC' and e['xs'] and (round(min(e['xs'])), round(min(e['ys'])), round(max(e['xs'])), round(max(e['ys']))) == (12490, 3580, 12740, 4830):
            fora += 1
        else:
            keep.append(e)
    assert fora == 1, fora
    lines = []
    for c, v in head: lines += [c, v]
    for e in keep:
        for c, v in e['grp']: lines += [c, v]
    for c, v in tail: lines += [c, v]
    open(os.path.join(HERE, 'base_Q4_R11.dxf'), 'w', encoding='latin-1').write('\n'.join(lines) + '\n')
    print('removidas', fora, 'mantidas', len(keep))

if __name__ == '__main__':
    main()
