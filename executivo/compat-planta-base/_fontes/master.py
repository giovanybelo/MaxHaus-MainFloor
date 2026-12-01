import ezdxf, sys, math
from ezdxf import bbox
SRC="/mnt/user-data/uploads/02.1. Mainfloor/"
ALT=SRC+"7.1 AutoCAD/2026-11-17_CADERNOS-R00/MaxHaus81_Caderno_Alternativo_A_REV-X.dxf"
ILR=SRC+"2.1. Lightining/2026-11-30_IL_R06_Stella_Dimmer/IL-R06_Stella_Dimmer.dxf"
OUT=sys.argv[1]
src=ezdxf.readfile(ALT); il=ezdxf.readfile(ILR)
doc=ezdxf.new('R2018', setup=True); doc.units=4; doc.header['$INSUNITS']=4
msp=doc.modelspace()
for s in src.styles:
    if s.dxf.name not in doc.styles: doc.styles.new(s.dxf.name, dxfattribs={'font': s.dxf.get('font','arial.ttf')})
def copy_layers(d):
    for l in d.layers:
        n=l.dxf.name
        if n not in doc.layers:
            doc.layers.new(n, dxfattribs={'color': l.dxf.color, 'linetype': l.dxf.linetype if l.dxf.linetype in doc.linetypes else 'Continuous'})
copy_layers(src); copy_layers(il)
KEEP=('A-','E-','T-','C-')
WIN=(-1500,-1300,9500,10300)
def inwin(e):
    try:
        b=bbox.extents([e])
    except Exception: return False
    if not b.has_data: return False
    return b.extmin.x>=WIN[0] and b.extmin.y>=WIN[1] and b.extmax.x<=WIN[2] and b.extmax.y<=WIN[3]
n=0
for e in src.modelspace():
    L=e.dxf.layer
    if not L.startswith(KEEP): continue
    if e.dxftype() in ('VIEWPORT','INSERT','DIMENSION'): continue
    if not inwin(e): continue
    # drop old P02 door (outward)
    if L=='A-PORTA':
        if e.dxftype()=='ARC' and abs(e.dxf.center.x-3772)<1 and abs(e.dxf.center.y-4184)<1: continue
        if e.dxftype()=='LWPOLYLINE' and [tuple(map(round,p)) for p in e.get_points('xy')][0]==(3772,4184): continue
    if e.dxftype()=='TEXT' and e.dxf.text=='FORRO +2,50':
        e=e.copy(); e.dxf.text='FORRO +2,33 (base)'; msp.add_entity(e); n+=1; continue
    msp.add_entity(e.copy()); n+=1
for e in il.modelspace():
    if e.dxf.layer.startswith('IL-') and e.dxf.layer not in ('IL-FOLHA','IL-NOTA') and inwin(e):
        msp.add_entity(e.copy()); n+=1
print('copied',n)

def lay(name,color,lt='Continuous'):
    if name not in doc.layers: doc.layers.new(name,dxfattribs={'color':color,'linetype':lt})
lay('A-PORTA-NOVA',4); lay('A-PAR-COMPL',4)
lay('BASE-ARQ',6,'DASHED'); lay('BASE-HID',5); lay('BASE-ELE',3); lay('BASE-TXT',6); lay('NE-TAG',1); lay('NOTA-PD',7)
T=lambda t,p,h=70,L='BASE-TXT',rot=0: msp.add_text(t,dxfattribs={'layer':L,'height':h,'style':'ARQB','rotation':rot}).set_placement(p)

# --- P02 door: per planta base: 0.70, inward, clockwise, hinge at north jamb (vaso side)
msp.add_lwpolyline([(3672,3384),(3772,3384),(3772,3484),(3672,3484)],close=True,dxfattribs={'layer':'A-PAR-COMPL'})
hx,hy,R=3672,4184,700
msp.add_lwpolyline([(hx,hy),(hx-R,hy),(hx-R,hy-35),(hx,hy-35)],close=True,dxfattribs={'layer':'A-PORTA-NOVA'})
msp.add_arc((hx,hy),R,180,270,dxfattribs={'layer':'A-PORTA-NOVA'})
T('P02 · 0,70 × 2,10 · abre p/ dentro, sentido horário',(3830,4230),40,'A-PORTA-NOVA')
T('folha encosta na bacia antes de 90°: prever batedor',(3830,4170),32,'A-PORTA-NOVA')

# --- base architecture where it differs (dashed)
B=lambda pts,close=False: msp.add_lwpolyline(pts,close=close,dxfattribs={'layer':'BASE-ARQ'})
B([(3772,3182),(7749,3182),(7749,3283),(3772,3283)],True)   # base bedroom drywall
T('base: drywall quarto ~0,13 m ao norte',(4900,3330),55)
B([(100,3160),(2140,3160)])                                   # base glass sliding divider kitchen/terraço
T('base: painéis de vidro de correr cozinha/terraço',(150,3200),45)
B([(2140,2294),(2240,2294),(2240,1694),(2140,1694)],True); B([(2140,1064),(2240,1064),(2240,164),(2140,164)],True)
T('base: 0,60 | vão 0,63 | 0,90',(2280,1300),45,rot=90)
B([(3772,3506),(3772,4187)])
T('base: vão P02 ~0,68',(3830,3420),32)
T('ÁREA DO TERRAÇO DE SERVIÇO NA BASE',(300,700),60)

# --- base hydraulics (HID-0007 rev04, final 1) — mapped, ±10 cm
def hp(x,y,label,r=60):
    msp.add_circle((x,y),r,dxfattribs={'layer':'BASE-HID'}); T(label,(x+r+20,y-20),45,'BASE-HID')
hp(381,4703,'HB-01 cuba cozinha (AF/AQ/esgoto/filtro/LL)')
msp.add_lwpolyline([(2246,2374),(2496,2374),(2496,3169),(2246,3169)],close=True,dxfattribs={'layer':'BASE-HID'})
T('HB-02 prumadas E-2 Ø100 · V-2 Ø100 · P-2 Ø75 · EE-2 (= AT-B)',(1300,2050),40,'BASE-HID')
hp(3255,4419,'HB-03 vaso')
hp(2458,3851,'HB-04 lavatório')
hp(2657,2857,'HB-05 chuveiro')
msp.add_circle((2771,3680),40,dxfattribs={'layer':'BASE-HID'}); T('HB-06 ralo',(2700,3560),36,'BASE-HID')
hp(1918,1136,'HB-07 caixa sifonada / ralo terraço')
hp(1700,700,'HB-08 máquina (sem tanque — cliente)')
hp(3710,2658,'HB-09 tubo de drenagem (AC)',40)
T('AT-A · aquecedor a gás: mesma posição da base (cliente 01/12)',(110,1700),40,'BASE-HID')

# --- base electrical (EL-006 rev09, final 1) — mapped, ±10 cm
def ep(x,y,label):
    msp.add_circle((x,y),90,dxfattribs={'layer':'BASE-ELE'})
    msp.add_line((x-130,y),(x+130,y),dxfattribs={'layer':'BASE-ELE'}); msp.add_line((x,y-130),(x,y+130),dxfattribs={'layer':'BASE-ELE'})
    T(label,(x+110,y+60),45,'BASE-ELE')
pts=[(1184,1579,'EB-01'),(1184,3908,'EB-02'),(2942,1579,'EB-03'),(2942,3652,'EB-04'),(2464,3862,'EB-05'),
     (2942,6237,'EB-06'),(5901,1579,'EB-07'),(5901,3908,'EB-08'),(5901,6237,'EB-09'),(5901,8367,'EB-10')]
for x,y,l in pts: ep(x,y,l)
for y in (3976,4090,4629,5084,5197,5623):
    msp.add_circle((171,y),45,dxfattribs={'layer':'BASE-ELE'})
T('tomadas de bancada (base)',(240,5650),40,'BASE-ELE')
msp.add_circle((171,1960),45,dxfattribs={'layer':'BASE-ELE'}); T('máquina (base)',(240,1960),40,'BASE-ELE')
T('QD (base): junto à porta de entrada',(1000,6600),45,'BASE-ELE')
T('pontos de luz EB embutidos na laje · tomadas perimetrais: ver EL-006',(4000,9600),55,'BASE-ELE')

# --- NE tags
ne=[('NE-01 closet no lugar do terraço',(300,1500)),('NE-02 drywall quarto (eixo atual)',(4900,2900)),
    ('NE-03 porta do quarto P03',(4050,2700)),('NE-04 porta do banheiro (giro como a base)',(3830,4330)),
    ('NE-05 escada',(2000,7000)),('NE-06 paredes do closet',(250,2400)),('NE-07 ralo linear do box',(2300,3050)),
    ('NE-08 cuba ~0,45 m ao sul do ponto da base',(760,4560))]
for t,p in ne: T(t,p,55,'NE-TAG')
T('PÉ-DIREITO (planta base): 2,62 m laje a laje · piso acabado +0,02 · banho forro 2,33 · terraço/closet forro 2,32',(0,-1100),80,'NOTA-PD')
doc.saveas(OUT); print('saved',OUT)
