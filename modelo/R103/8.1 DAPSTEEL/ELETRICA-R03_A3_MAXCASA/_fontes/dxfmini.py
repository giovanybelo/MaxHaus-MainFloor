# leitor DXF mínimo (ASCII) — Python 3.9, sem pacotes
import collections
def pairs(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    for i in range(0, len(lines) - 1, 2):
        yield lines[i].strip(), lines[i + 1]
def entities(path):
    sec = None; cur = None; out = []; inent = False
    it = pairs(path)
    prev = None
    for c, v in it:
        if c == '0' and v == 'SECTION':
            c2, v2 = next(it); sec = v2.strip(); continue
        if c == '0' and v == 'ENDSEC':
            if cur: out.append(cur); cur = None
            sec = None; continue
        if sec not in ('ENTITIES',): continue
        if c == '0':
            if cur: out.append(cur)
            cur = {'type': v.strip(), 'g': []}
        elif cur is not None:
            cur['g'].append((c, v))
    return out
def norm(e):
    g = e['g']; d = collections.defaultdict(list)
    for c, v in g: d[c].append(v)
    r = {'type': e['type'], 'layer': d['8'][0] if d['8'] else ''}
    t = e['type']
    f = lambda k, i=0: float(d[k][i]) if len(d[k]) > i else 0.0
    if t == 'LINE': r['p'] = [(f('10'), f('20')), (f('11'), f('21'))]
    elif t in ('CIRCLE', 'ARC'):
        r['c'] = (f('10'), f('20')); r['r'] = f('40')
        if t == 'ARC': r['a'] = (f('50'), f('51'))
    elif t == 'LWPOLYLINE':
        r['p'] = list(zip(map(float, d['10']), map(float, d['20'])))
        r['closed'] = bool(int(d['70'][0]) & 1) if d['70'] else False
    elif t in ('TEXT', 'MTEXT'):
        r['p'] = (f('10'), f('20')); r['h'] = f('40'); r['text'] = ''.join(d['3'] + d['1'])
        r['rot'] = f('50')
    return r
def load(path):
    return [norm(e) for e in entities(path)]
