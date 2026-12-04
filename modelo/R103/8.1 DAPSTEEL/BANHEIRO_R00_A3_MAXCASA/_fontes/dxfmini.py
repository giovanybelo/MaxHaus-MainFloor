"""Leitor e gravador DXF mínimos (sem dependências). Lê LINE, LWPOLYLINE, CIRCLE, ARC, TEXT, MTEXT, ELLIPSE, HATCH(só camada)."""
import math

def pairs(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    for i in range(0, len(lines) - 1, 2):
        yield lines[i].strip(), lines[i + 1]

def read_entities(path):
    ents, sec, cur = [], None, None
    it = pairs(path)
    for code, val in it:
        if code == '0' and val == 'SECTION':
            c, name = next(it); sec = name.strip(); continue
        if code == '0' and val == 'ENDSEC':
            if cur: ents.append(cur); cur = None
            sec = None; continue
        if sec != 'ENTITIES': continue
        if code == '0':
            if cur: ents.append(cur)
            cur = {'type': val.strip(), 'pts': [], 'g': {}}
            continue
        if cur is None: continue
        if cur['type'] == 'LWPOLYLINE' and code in ('10', '20', '42'):
            if code == '10': cur['pts'].append([float(val), None, 0.0])
            elif code == '20': cur['pts'][-1][1] = float(val)
            else: cur['pts'][-1][2] = float(val)
            continue
        cur['g'].setdefault(code, []).append(val)
    if cur: ents.append(cur)
    return ents

def bbox(e):
    g = e['g']; t = e['type']
    f = lambda c, i=0: float(g[c][i])
    try:
        if t == 'LINE': xs, ys = [f('10'), f('11')], [f('20'), f('21')]
        elif t == 'LWPOLYLINE': xs, ys = [p[0] for p in e['pts']], [p[1] for p in e['pts']]
        elif t in ('CIRCLE', 'ARC'): r = f('40'); xs, ys = [f('10') - r, f('10') + r], [f('20') - r, f('20') + r]
        elif t in ('TEXT', 'MTEXT', 'ELLIPSE', 'INSERT', 'DIMENSION'): xs, ys = [f('10')], [f('20')]
        else: return None
        return min(xs), min(ys), max(xs), max(ys)
    except (KeyError, ValueError, IndexError):
        return None
