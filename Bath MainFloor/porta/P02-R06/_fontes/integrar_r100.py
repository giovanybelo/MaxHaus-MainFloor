"""Integra a porta P02 R06 no modelo existente 2026-11-27_R100/MaxHaus_R100.skp (em lugar, com backup).

- Oculta (não apaga): porta antiga 17736424, retornos 17784150, perfil inox 17794882.
- Cria o grupo 'R06 | P02 ...' com: complemento de parede de 100 mm no lado sul, verga até o vão de 2110,
  retorno norte, folha 694 x 2088 x 40 com visor circular Ø400 aramado, puxadores 300 nas duas faces,
  tranqueta interna, 3 dobradiças, perfil inox de 700 e o arco de giro no piso (horário, para dentro).
- Reabre o arquivo salvo e confere que todos os outros grupos/componentes da raiz ficaram idênticos.

Coordenadas do SKP (m): parede leste do banheiro x -0.257 (face do banheiro) a -0.157 (face do hall);
vão antigo y -1.242 a -0.442; norte = +y; piso acabado z = 0.007.
"""
import sys, os, json, math, shutil, hashlib
from pathlib import Path
os.environ['SU_VERSION'] = '2024'
MAIN = Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor')
sys.path.insert(0, str(MAIN / '3.1. Bath/2026-10-26_R48_Bleu_Nuit/_fontes'))
from su_api import *

R100 = MAIN / '2026-11-27_R100/MaxHaus_R100.skp'
BK = MAIN / '2026-11-27_R100/_backup/MaxHaus_R100_antes_P02_R06_2026-12-01.skp'
OUT = MAIN / '3.1. Bath/2026-12-01_Porta_P02_R06'
SPEC = json.loads((OUT / 'Especificacoes_R06.json').read_text())
COR = SPEC['cor']

OCULTAR = {17736424: 'porta antiga 794x2135 abrindo para fora', 17784150: 'retornos do vao 800', 17794882: 'perfil inox 800'}
X_BAN, X_HALL = -0.257, -0.157      # faces da parede
X_ACAB = -0.262                     # face do revestimento no banheiro
Y_S_OLD, Y_N = -1.242, -0.442
Y_S = Y_N - 0.700                   # novo batente sul (-1.142)
Z0 = 0.007                          # piso acabado
Z_VAO = Z0 + 2.103                  # topo do vão novo (2.110)
Z_VERGA = 2.152                     # topo do vão antigo (retornos iam a 2.159)
F_W, F_H, F_E = 0.694, 2.088, 0.040
LEAF_X0, LEAF_X1 = X_BAN, X_BAN + F_E          # folha alinhada à face do banheiro (dobradiças desse lado)
LEAF_Y0, LEAF_Y1 = Y_S + 0.003, Y_N - 0.003      # 3 mm de folga lateral
LEAF_Z0 = Z0 + 0.012
VC_Y, VC_Z, VR = (LEAF_Y0 + LEAF_Y1) / 2, Z0 + 1.550, 0.200


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- backup
BK.parent.mkdir(exist_ok=True)
if not BK.exists():
    shutil.copy2(R100, BK)
assert sha(BK) == sha(R100), 'backup difere do original'
print('backup ok', BK, flush=True)

m = load(R100); es = ref('SUModelGetEntities', m)


def snapshot(es):
    rows = {}
    for typ, items in [('Group', groups(es)), ('ComponentInstance', instances(es))]:
        for g in items:
            t = Transform(); ok('SU' + typ + 'GetTransform', g, C.byref(t))
            de = fn('SU' + typ + 'ToDrawingElement', g)
            rows[str(pid(fn('SU' + typ + 'ToEntity', g)))] = dict(name=string('SU' + typ + 'GetName', g), transform=list(t.values),
                                                                   bounds=bounds(de), hidden=boolean('SUDrawingElementGetHidden', de))
    return rows


before = snapshot(es)
for k in OCULTAR: assert str(k) in before, k

# ---------------------------------------------------------------- materiais
mats = {string('SUMaterialGetName', a): a for a in arr('SUModel', 'Materials', m)}


def novo_mat(nome, rgb, opac=None):
    ma = ref('SUMaterialCreate'); ok('SUMaterialSetName', ma, nome.encode())
    co = Color(*rgb, 255); ok('SUMaterialSetColor', ma, C.byref(co))
    if opac is not None:
        ok('SUMaterialSetOpacity', ma, C.c_double(opac)); ok('SUMaterialSetUseOpacity', ma, C.c_bool(True))
    ok('SUModelAddMaterials', m, C.c_size_t(1), (Ref * 1)(ma)); return ma


M_PORTA = novo_mat('R06 | Porta P02 | %s %s %s' % (COR['fabricante'], COR['codigo'], COR['nome']), tuple(COR['rgb']))
M_VIDRO = novo_mat('R06 | Vidro aramado 6mm', (214, 226, 226), 0.45)
M_ARAME = novo_mat('R06 | Arame do vidro', (120, 128, 130))
M_NIQ = mats['Banheiro | Niquel escovado | 28nov']
M_GOU = mats['R47 | Gouache Bleu Nuit | Brilho Bold']
M_SUB = mats['Bath04 | substrato branco']


# ---------------------------------------------------------------- geometria
def grupo(pai_es, nome):
    g = ref('SUGroupCreate'); ok('SUGroupSetName', g, nome.encode()); ok('SUEntitiesAddGroup', pai_es, g)
    return g, ref('SUGroupGetEntities', g)


def face(ge, pts, ma):
    n = len(pts)
    arr_ = (P3 * n)(*[P3(*(v / .0254 for v in p)) for p in pts])
    loop = ref('SULoopInputCreate')
    for i in range(n): ok('SULoopInputAddVertexIndex', loop, C.c_size_t(i))
    f = Ref(); r = fn('SUFaceCreate', C.byref(f), arr_, C.byref(loop))
    if r: return None
    ok('SUFaceSetFrontMaterial', f, ma); ok('SUFaceSetBackMaterial', f, ma)
    ok('SUEntitiesAddFaces', ge, C.c_size_t(1), (Ref * 1)(f))
    return f


def caixa(ge, a, b, ma, mats6=None):
    (x0, y0, z0), (x1, y1, z1) = a, b
    fs = [('x0', [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]), ('x1', [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
          ('y0', [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]), ('y1', [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]),
          ('z0', [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)]), ('z1', [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])]
    for k, p in fs: face(ge, p, (mats6 or {}).get(k, ma))


def cilindro_x(ge, xa, xb, y, z, r, ma, n=16):
    ring = [(y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    face(ge, [(xa, yy, zz) for yy, zz in ring], ma); face(ge, [(xb, yy, zz) for yy, zz in ring[::-1]], ma)
    for i in range(n):
        j = (i + 1) % n
        face(ge, [(xa, *ring[i]), (xb, *ring[i]), (xb, *ring[j]), (xa, *ring[j])], ma)


def cilindro_z(ge, x, y, za, zb, r, ma, n=16):
    ring = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    face(ge, [(xx, yy, za) for xx, yy in ring], ma); face(ge, [(xx, yy, zb) for xx, yy in ring[::-1]], ma)
    for i in range(n):
        j = (i + 1) % n
        face(ge, [(ring[i][0], ring[i][1], za), (ring[j][0], ring[j][1], za), (ring[j][0], ring[j][1], zb), (ring[i][0], ring[i][1], zb)], ma)


raiz, re_ = grupo(es, 'R06 | P02 0,70 x 2,10 | abre p/ dentro horario | dobradicas norte | visor400 aramado | %s %s' % (COR['fabricante'], COR['codigo']))

# complemento de parede sul (NE-04) e verga
g, ge = grupo(re_, 'NE-04 | complemento de parede 100 | lado sul')
caixa(ge, (X_ACAB, Y_S_OLD, Z0 - 0.007), (X_HALL, Y_S, Z_VERGA), M_SUB, {'x0': M_GOU, 'y1': M_PORTA})
g, ge = grupo(re_, 'NE-04 | verga ate vao 2110')
caixa(ge, (X_ACAB, Y_S, Z_VAO), (X_HALL, Y_N, Z_VERGA), M_SUB, {'x0': M_GOU, 'z0': M_PORTA})
g, ge = grupo(re_, 'R06 | retorno norte pintado')
caixa(ge, (X_ACAB, Y_N, Z0), (X_HALL, Y_N + 0.004, Z_VAO), M_PORTA)

# folha com furo circular (mapeamento radial, como na R04)
g, ge = grupo(re_, 'R06 | Folha 694x2088x40 | visor circular 400')
yc, zc = VC_Y, VC_Z
hw, z_lo, z_hi = F_W / 2, LEAF_Z0, LEAF_Z0 + F_H
N = 128
ang = sorted(set([2 * math.pi * i / N for i in range(N)] + [math.atan2(z - zc, y - yc) % (2 * math.pi) for y in (yc - hw, yc + hw) for z in (z_lo, z_hi)]))
ip, op = [], []
for a in ang:
    dy, dz = math.cos(a), math.sin(a)
    ip.append((yc + VR * dy, zc + VR * dz))
    rs = []
    if abs(dy) > 1e-10: rs.append(hw / abs(dy))
    if dz > 1e-10: rs.append((z_hi - zc) / dz)
    if dz < -1e-10: rs.append((z_lo - zc) / dz)
    r = min(rs); op.append((yc + r * dy, zc + r * dz))
for i in range(len(ang)):
    j = (i + 1) % len(ang)
    for x in (LEAF_X0, LEAF_X1):
        face(ge, [(x, *ip[i]), (x, *op[i]), (x, *op[j]), (x, *ip[j])], M_PORTA)
    face(ge, [(LEAF_X0, *ip[i]), (LEAF_X1, *ip[i]), (LEAF_X1, *ip[j]), (LEAF_X0, *ip[j])], M_PORTA)
for (ya, za), (yb, zb) in [((yc - hw, z_lo), (yc + hw, z_lo)), ((yc + hw, z_lo), (yc + hw, z_hi)), ((yc + hw, z_hi), (yc - hw, z_hi)), ((yc - hw, z_hi), (yc - hw, z_lo))]:
    face(ge, [(LEAF_X0, ya, za), (LEAF_X1, ya, za), (LEAF_X1, yb, zb), (LEAF_X0, yb, zb)], M_PORTA)

g, ge = grupo(re_, 'R06 | Vidro aramado 6mm | corte 396')
xm = (LEAF_X0 + LEAF_X1) / 2
face(ge, [(xm, yc + 0.198 * math.cos(2 * math.pi * i / 96), zc + 0.198 * math.sin(2 * math.pi * i / 96)) for i in range(96)], M_VIDRO)
k = -0.19
while k <= 0.19:
    lim = math.sqrt(max(0.198 ** 2 - k * k, 0))
    caixa(ge, (xm - 0.0004, yc + k - 0.0002, zc - lim), (xm + 0.0004, yc + k + 0.0002, zc + lim), M_ARAME)
    caixa(ge, (xm - 0.0004, yc - lim, zc + k - 0.0002), (xm + 0.0004, yc + lim, zc + k + 0.0002), M_ARAME)
    k += 0.0125

# ferragens (níquel escovado): borda livre = sul
yp = LEAF_Y0 + 0.0655
g, ge = grupo(re_, 'R06 | Puxador externo 300 | hall')
cilindro_z(ge, LEAF_X1 + 0.045, yp, Z0 + 0.850, Z0 + 1.150, 0.010, M_NIQ)
for z in (Z0 + 0.880, Z0 + 1.120): cilindro_x(ge, LEAF_X1, LEAF_X1 + 0.045, yp, z, 0.006, M_NIQ, 12)
g, ge = grupo(re_, 'R06 | Puxador interno 300 | banheiro (novo: abre para dentro)')
cilindro_z(ge, LEAF_X0 - 0.045, yp, Z0 + 0.850, Z0 + 1.150, 0.010, M_NIQ)
for z in (Z0 + 0.880, Z0 + 1.120): cilindro_x(ge, LEAF_X0 - 0.045, LEAF_X0, yp, z, 0.006, M_NIQ, 12)
g, ge = grupo(re_, 'R06 | Tranqueta interna botao fixo')
cilindro_x(ge, LEAF_X0 - 0.008, LEAF_X0, yp, Z0 + 0.820, 0.022, M_NIQ)
caixa(ge, (LEAF_X0 - 0.024, yp - 0.024, Z0 + 0.813), (LEAF_X0 - 0.008, yp + 0.024, Z0 + 0.827), M_NIQ)
g, ge = grupo(re_, 'R06 | Dobradicas 3x 3.5x3 pol | batente norte')
for z in (0.290, 1.040, 1.790):
    cilindro_z(ge, LEAF_X0 - 0.004, Y_N - 0.002, Z0 + z - 0.040, Z0 + z + 0.040, 0.006, M_NIQ, 12)
g, ge = grupo(re_, 'R06 | Perfil inox 3mm 700 | nivelado sem soleira')
caixa(ge, (-0.179, Y_S, Z0 - 0.012), (-0.176, Y_N, Z0), M_NIQ)

# arco de giro no piso (para dentro, horário: de sul para oeste)
g, ge = grupo(re_, 'R06 | Giro 90 graus | horario para dentro | batedor ~85')
hx, hy, R = X_BAN, Y_N, F_W
pts = [(hx - R * math.sin(math.radians(t)), hy - R * math.cos(math.radians(t)), Z0 + 0.001) for t in range(0, 91, 3)]
for a, b in zip(pts, pts[1:]):
    e = Ref(); pa, pb = P3(*(v / .0254 for v in a)), P3(*(v / .0254 for v in b))
    ok('SUEdgeCreate', C.byref(e), C.byref(pa), C.byref(pb)); ok('SUEntitiesAddEdges', ge, C.c_size_t(1), (Ref * 1)(e))
e = Ref(); pa, pb = P3(*(v / .0254 for v in (hx, hy, Z0 + 0.001))), P3(*(v / .0254 for v in pts[-1]))
ok('SUEdgeCreate', C.byref(e), C.byref(pa), C.byref(pb)); ok('SUEntitiesAddEdges', ge, C.c_size_t(1), (Ref * 1)(e))
th = math.radians(85)
cilindro_z(ge, hx - (F_W - 0.06) * math.sin(th) + 0.065 * math.cos(th), hy - (F_W - 0.06) * math.cos(th) - 0.065 * math.sin(th), Z0, Z0 + 0.030, 0.015, M_NIQ, 12)

# ocultar o que foi substituído
for typ, items in [('Group', groups(es)), ('ComponentInstance', instances(es))]:
    for o in items:
        i = pid(fn('SU' + typ + 'ToEntity', o))
        if i in OCULTAR:
            ok('SUDrawingElementSetHidden', fn('SU' + typ + 'ToDrawingElement', o), C.c_bool(True))
            nome = string('SU' + typ + 'GetName', o)
            if not nome.startswith('SUBSTITUIDO R06'):
                ok('SU' + typ + 'SetName', o, ('SUBSTITUIDO R06 | ' + nome).encode())

# ---------------------------------------------------------------- salvar, reabrir, conferir
tmp = R100.with_suffix('.p02r06_tmp.skp')
print('saving', flush=True)
ok('SUModelSaveToFile', m, str(tmp).encode()); ok('SUModelRelease', C.byref(m))
m = load(tmp); es = ref('SUModelGetEntities', m); after = snapshot(es)
novos = [k for k in after if k not in before]
assert len(novos) == 1 and after[novos[0]]['name'].startswith('R06 | P02'), novos
for k, v in before.items():
    a = after[k]
    if int(k) in OCULTAR:
        assert a['hidden'] and a['transform'] == v['transform'] and a['bounds'] == v['bounds'] and a['name'].startswith('SUBSTITUIDO R06'), k
    else:
        assert a == v, ('alterado', k, v['name'])
nb = after[novos[0]]['bounds']
sub = ref('SUGroupGetEntities', next(g for g in groups(es) if str(pid(fn('SUGroupToEntity', g))) == novos[0]))
filhos = [string('SUGroupGetName', h) for h in groups(sub)]
ok('SUModelRelease', C.byref(m))
os.replace(tmp, R100)
rep = dict(data='2026-12-01', arquivo=str(R100), backup=str(BK), backup_sha256=sha(BK), reabertura='SDK SketchUp 2024',
           grupo_novo=dict(id=int(novos[0]), nome=after[novos[0]]['name'], bounds_m=nb, filhos=filhos),
           ocultados={str(k): v for k, v in OCULTAR.items()}, raizes_inalteradas=len(before) - len(OCULTAR),
           cor=COR, limites=['Complemento e verga com material Gouache liso na face do banheiro, sem paginacao peca a peca.',
                             'Sem verificacao visual no aplicativo SketchUp; conferido por reabertura via SDK.'])
(OUT / 'Integracao_R100_Verificacao.json').write_text(json.dumps(rep, ensure_ascii=False, indent=2))
print('VERIFIED', json.dumps(rep['grupo_novo'], ensure_ascii=False), flush=True)
