# -*- coding: utf-8 -*-
"""ELI-R03 · ligação dos pontos e metragem de eletroduto e cabos (estimativa para orçamento).

Modelo de rota (mm, origem COMPAT-PB R00):
- Rota padrão: sobe do ponto até a laje/plenum (ZC = +2,62), anda em L (|dx| + |dy|) e desce até o outro ponto.
- Caixas baixas e médias (h < 1,50) no MESMO ambiente e a menos de 4 m ligam-se pela parede/piso,
  sem subir à laje: |dx| + |dy| + |Δh|.
- Fator de rota 1,10 (curvas, desvios de viga, contorno de vãos) sobre o eletroduto.
- Cabo = eletroduto × nº de condutores + 0,30 m de sobra por condutor em cada caixa.
Topologia:
- iluminação: QD → comandos do circuito (cadeia pelo vizinho mais próximo, F + N + PE);
  comando → pontos de luz do seu grupo (R + N + PE); paralelo entre comandos (2 travadores);
- tomadas / TUE: QD → pontos do circuito em cadeia (F + N + PE);
- motores de persiana: botoeira → motor (sobe + desce + N + PE);
- ar-condicionado: QD → evaporadora (F1 + F2 + PE) e cabo PP 4 × 1,5 da evaporadora à condensadora;
- rede: quatro Cat6 dedicados a partir do rack da sala; entrada da operadora medida à parte.
Não substitui o levantamento do eletricista: conferir em obra antes de comprar.
"""
import math

ZC = 2620
FATOR = 1.10
PASSO_BOXIT_MM = 230    # distância de eixo a eixo dos corpos
SOBRA = 0.30          # m por condutor por extremidade
ATIVOS = ('MANTER', 'REAPROVEITAR', 'NOVO', 'CONFERIR')

COR = {'F': 'preto', 'F2': 'vermelho', 'N': 'azul-claro', 'PE': 'verde-amarelo', 'R': 'branco (retorno)',
       'T': 'cinza (paralelo)', 'S': 'marrom (sobe)', 'D': 'laranja (desce)', 'RP': 'violeta (comum do paralelo)'}


def _pt(p):
    return (p['x'], p['y'], p['h'], p.get('amb', ''), p['id'])


def trecho(a, b):
    """comprimento de eletroduto (mm) e rota em planta [(x,y)…] entre dois pontos (x, y, h, amb, id)."""
    ax, ay, ah, aa, _ = a; bx, by, bh, ba, _ = b
    dxy = abs(ax - bx) + abs(ay - by)
    if ah < 1500 and bh < 1500 and aa == ba and dxy < 4000:
        L = dxy + abs(ah - bh); via = 'parede'
    else:
        L = max(0, ZC - ah) + dxy + max(0, ZC - bh); via = 'laje'
    return L * FATOR, [(ax, ay), (bx, ay), (bx, by)], via


def _cadeia(origem, pts):
    """vizinho mais próximo a partir da origem; devolve lista de pares (de, para)."""
    rest = list(pts); cur = origem; out = []
    while rest:
        nxt = min(rest, key=lambda q: trecho(cur, q)[0])
        out.append((cur, nxt)); rest.remove(nxt); cur = nxt
    return out


def calcular(D, spots, boxit, LIG, QC):
    PT = {p['id']: p for p in D.PONTOS}
    QD = _pt(PT['QD'])
    seg = []   # dict(circ, grupo, de, para, L_mm, cond, secao, via, rota)

    def add(circ, grupo, a, b, cond, secao):
        L, rota, via = trecho(a, b)
        seg.append(dict(circ=circ, grupo=grupo, de=a[4], para=b[4], L=L, cond=cond, secao=secao, via=via, rota=rota))

    # ------------------------------------------------ iluminação
    # pontos de luz de cada grupo (caixa de laje / luminária / fita)
    luz = {
        'L1D': ['PE-01', 'PE-03'], 'L2D': ['PE-02'], 'H1D': ['PE-04'], 'T1D': ['EB-08'],
        'Q1D': ['PE-05'], 'Q2D': ['PE-06'], 'Q3': ['PE-08', 'PE-09'],
        'B2': ['EB-05'], 'EX01': ['EX01'],
    }
    fx = {}
    luz.update(B1=['EB-04'], K1D=['EB-02'], K2D=['EB-01'])
    for g, ids in luz.items():
        fx[g] = [_pt(PT[i]) for i in ids]
    for sid, c, x, y, h in spots:
        if c in ('K1D', 'K2D', 'B1'):
            fx.setdefault(c, []).append((x, y, h, '', sid))
    # Q3: a arandela fica a +1,20 sobre a caixa baixa PE-08/PE-09
    fx['Q3'] = [(PT['AQ-E']['x'], PT['AQ-E']['y'], 1200, 'QP', 'AQ-E'), (PT['AQ-D']['x'], PT['AQ-D']['y'], 1200, 'QP', 'AQ-D')]
    tv_pares = [(x, y, ZC, 'TV', pid) for pid, _, c, x, y, _ in boxit if c == 'T1D']
    cmd_de = dict(LIG); cmd_de['EX01'] = ['S-B']
    circ_de = dict(QC); circ_de['EX01'] = 'C02'
    # QD → comandos (por circuito de iluminação)
    for circ in ('C01', 'C02', 'C03'):
        cmds = sorted({cmd_de[g][0] for g in cmd_de if circ_de[g] == circ})
        cps = [_pt(PT[c]) for c in cmds]
        for a, b in _cadeia(QD, cps):
            add(circ, 'alimentação dos comandos', a, b, ['F', 'N', 'PE'], 1.5)
    # comando → luz
    for g, cmds in cmd_de.items():
        if g not in fx: continue
        a0 = _pt(PT[cmds[-1] if g == 'K2D' else cmds[0]])
        pontos = fx[g]
        if g == 'T1D':
            alimentacao = pontos[0]
            add(circ_de[g], g, a0, alimentacao, ['R', 'N', 'PE'], 1.5)
            for par in tv_pares:
                add(circ_de[g], g, alimentacao, par, ['R', 'N', 'PE'], 1.5)
            continue
        caixa = g in ('B1', 'K1D', 'K2D')
        if caixa:
            add(circ_de[g], g, a0, pontos[0], ['R', 'N', 'PE'], 1.5)
            a0, pontos = pontos[0], pontos[1:]
        for a, b in _cadeia(a0, pontos):
            add(circ_de[g], g, a, b, ['R', 'N', 'PE'], 1.5)
        if len(cmds) > 1:
            cond = ['T', 'T', 'N', 'PE'] if g == 'K2D' else ['T', 'T', 'RP', 'PE']
            add(circ_de[g], g + ' paralelo', _pt(PT[cmds[0]]), _pt(PT[cmds[1]]), cond, 1.5)

    # Alternativa de T1D: PN-T → par oeste → par leste.
    comando_tv = _pt(PT[LIG['T1D'][0]])
    pn_t = _pt(PT['PN-T'])
    rota_alt_tv = [(comando_tv, pn_t), *_cadeia(pn_t, tv_pares)]
    alternativo_tv = [dict(de=a[4], para=b[4], L=trecho(a, b)[0]) for a, b in rota_alt_tv]
    for g in alternativo_tv:
        g['cabo'] = (g['L'] / 1000 + 2 * SOBRA) * 3

    # Pontes previstas nos conjuntos, medidas separadamente da infraestrutura.
    # 0,10 m por corpo é premissa de folga para as terminações na luminária.
    passo_boxit = PASSO_BOXIT_MM / 1000
    pontes_boxit = [dict(id=pid, circ=c, rota_m=passo_boxit, fio_m=3 * (passo_boxit + 0.20))
                    for pid, _, c, _, _, _ in boxit]

    # reserva seca (eletroduto sem fiação)
    if 'DRV-L2' in PT:
        L, rota, via = trecho(_pt(PT['S1']), _pt(PT['DRV-L2']))
        seg.append(dict(circ='C03', grupo='reserva seca DRV-L2', de='S1', para='DRV-L2', L=L, cond=[], secao=1.5, via=via, rota=rota))
    # ------------------------------------------------ tomadas, TUE e botoeiras
    tom_circ = ['C04', 'C05', 'C06', 'C07', 'C08', 'C09', 'C10', 'C11']
    for circ in tom_circ:
        pts = [p for p in D.PONTOS if p['circ'] == circ and p['cat'] in ('TOM', 'TUE', 'CMD') and p['status'] in ATIVOS]
        if not pts: continue
        sec = 2.5
        for a, b in _cadeia(QD, [_pt(p) for p in pts]):
            add(circ, 'tomadas' if circ not in ('C09', 'C10', 'C11') else 'TUE', a, b, ['F', 'N', 'PE'], sec)
    for p in D.PONTOS:
        if p['cat'] == 'MOT' and p['status'] in ATIVOS and p['cmd'] in PT:
            add(p['circ'], 'motor ' + p['id'], _pt(PT[p['cmd']]), _pt(p), ['S', 'D', 'N', 'PE'], 1.5)

    # ------------------------------------------------ ar-condicionado
    pp = []
    for a in D.AC:
        x0, x1, y0, y1 = a['box']
        ev = ((x0 + x1) / 2, (y0 + y1) / 2, 2300, '', a['id'])
        add(a['circ'], a['id'] + ' força 220 V', QD, ev, ['F', 'F2', 'PE'], 2.5)
        rota = list(a['rota']) + list(D.TRONCO_AC[1:])
        L = sum(math.hypot(rota[i + 1][0] - rota[i][0], rota[i + 1][1] - rota[i][1]) for i in range(len(rota) - 1))
        L = (L + 600) * FATOR   # + subida até o plenum
        pp.append(dict(ac=a['id'], L=L))

    # ------------------------------------------------ rede (estrela a partir do rack)
    rack = _pt(PT['CT-TV'])
    rede = []
    enlaces = [('RJ01', 'R-RK'), ('RJ02', 'R-RK'), ('RJ03', 'R-QTV'), ('RJ04', 'R-Q2')]
    for ref, pid in enlaces:
        L, rota, via = trecho(rack, _pt(PT[pid]))
        rede.append(dict(id=ref, de='CT-TV', para=pid, L=L, cabo=L / 1000 + 2 * SOBRA, rota=rota, via=via))
    L, rota, via = trecho(_pt(PT['CX-SIN']), rack)
    wan = dict(id='WAN', de='CX-SIN', para='CT-TV', L=L, cabo=L / 1000 + 2 * SOBRA, rota=rota, via=via)

    # ------------------------------------------------ totais
    for s in seg:
        n = len(s['cond'])
        s['cabo'] = (s['L'] / 1000 + 2 * SOBRA) * n
    cabos = {}
    for s in seg:
        for c in s['cond']:
            k = (s['secao'], COR[c])
            cabos[k] = cabos.get(k, 0) + s['L'] / 1000 + 2 * SOBRA
    porcirc = {}
    for s in seg:
        d = porcirc.setdefault(s['circ'], dict(eletro=0, cabo=0, n=0))
        d['eletro'] += s['L'] / 1000; d['cabo'] += s['cabo']; d['n'] += 1
    return dict(seg=seg, cabos=cabos, porcirc=porcirc, pp=pp, rede=rede,
                eletro=sum(s['L'] for s in seg) / 1000, pp_total=sum(x['L'] for x in pp) / 1000,
                rede_total=sum(r['cabo'] for r in rede), wan=wan,
                alternativo_tv=alternativo_tv, pontes_boxit=pontes_boxit)
