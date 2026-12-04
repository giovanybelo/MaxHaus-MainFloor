# -*- coding: utf-8 -*-
"""Gera base_Q4_R10.dxf a partir de base_Q4_R09.dxf: espelha o estudo da porta camarão (prancha Q4-07)
para o pacote ficar na ombreira oeste (parede da bancada). Decisão de 01/12: "a porta abre para o outro lado".
Planta do estudo: x 17400–19440 (= x 100–2140 do cômodo), espelho em x = 18420.
Vista do hall: folhas x 23260–25300, espelho em x = 24280 (só pivôs e seta; folhas, vidros e dobradiças são simétricos)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from r12ents import load

def bb(e):
    return (min(e['xs']), min(e['ys']), max(e['xs']), max(e['ys'])) if e['xs'] else None

def espelha(e, eixo):
    g = []
    for c, v in e['grp']:
        if c.strip() in ('10', '11') and not (e['t'] == 'POLYLINE' and c.strip() == '10' and abs(float(v)) < 1e-9):
            v = '%.4f' % (2 * eixo - float(v))
        g.append((c, v))
    e['grp'] = g

def move_txt(e, x, y=None):
    e['grp'] = [(c, '%.4f' % x if c.strip() == '10' else ('%.4f' % y if (y is not None and c.strip() == '20') else v)) for c, v in e['grp']]

def troca_txt(e, novo):
    e['grp'] = [(c, novo if c.strip() == '1' else v) for c, v in e['grp']]

def main():
    head, ents, tail = load(os.path.join(HERE, 'base_Q4_R09.dxf'))
    n = 0
    for e in ents:
        if not e['L'].startswith('ALT-A-') or not e['xs']:
            continue
        x0, y0, x1, y1 = bb(e)
        if e['t'] == 'TEXT':
            t = e['txt'].strip()
            if t == 'PACOTE ABERTO':
                move_txt(e, 17600, 6680); n += 1
            elif t == 'pivo inferior':
                move_txt(e, 24700); n += 1
            elif t.startswith('abre da direita'):
                troca_txt(e, 'abre da esquerda p/ a direita'); n += 1
            continue
        if 17300 <= x0 and x1 <= 19500 and 6000 <= y0 and y1 <= 6950 and 'COTA' not in e['L']:
            espelha(e, 18420); n += 1                                  # planta do estudo
        elif e['L'] == 'ALT-A-Q4-PORTA-A' and e['t'] == 'CIRCLE' and x0 < 23300:
            espelha(e, 24280); n += 1                                  # pivôs (vista)
        elif e['L'] == 'ALT-A-Q4-PORTA-A' and 23590 <= x0 and x1 <= 25010 and 6150 <= y0 and y1 <= 6250:
            espelha(e, 24280); n += 1                                  # seta
    lines = []
    for c, v in head: lines += [c, v]
    for e in ents:
        for c, v in e['grp']: lines += [c, v]
    for c, v in tail: lines += [c, v]
    open(os.path.join(HERE, 'base_Q4_R10.dxf'), 'w', encoding='latin-1').write('\n'.join(lines) + '\n')
    print('alteradas', n, 'total', len(ents))

if __name__ == '__main__':
    main()
