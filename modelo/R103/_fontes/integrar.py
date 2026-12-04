from su_api import *
import re, tempfile
import numpy as np
out=Path(__file__).resolve().parents[1]
base=out.parent
def ents(g):return ref('SUGroupGetEntities',g)
def name(g):return string('SUGroupGetName',g)
def one(es,prefix):return next(g for g in groups(es) if name(g).startswith(prefix))
def erase(es,items):
 if items:ok('SUEntitiesErase',es,C.c_size_t(len(items)),(Ref*len(items))(*(fn('SUGroupToEntity',g) for g in items)))
def hidden(g,h):ok('SUDrawingElementSetHidden',fn('SUGroupToDrawingElement',g),h)
def label(g,n):ok('SUGroupSetName',g,n.encode())
def paint(es,mat):
 for f in arr('SUEntities','Faces',es):
  for side in ['Front','Back']:ok('SUFaceSet'+side+'Material',f,mat)
 for g in groups(es):paint(ents(g),mat)
def material(m,n,color):
 a=ref('SUMaterialCreate');ok('SUMaterialSetName',a,n.encode());ok('SUMaterialSetColor',a,C.byref(Color(*color,255)));ok('SUModelAddMaterials',m,C.c_size_t(1),(Ref*1)(a));return a
def turn(g,new_center_y):
 a,b=bounds(fn('SUGroupToDrawingElement',g));cx=(a[0]+b[0])/2;cy=(a[1]+b[1])/2
 t=Transform();ok('SUGroupGetTransform',g,C.byref(t))
 for i in [0,1,4,5,8,9,12,13]:t.values[i]*=-1
 t.values[12]+=2*cx/.0254;t.values[13]+=(new_center_y+cy)/.0254
 ok('SUGroupSetTransform',g,C.byref(t))
r102=next(base.glob('2026-12-02_R102_Integrado/*.skp'),None) or next((base/'R102').glob('*.skp'))
dap=(base/'8.1 DAPSTEEL') if (base/'8.1 DAPSTEEL').is_dir() else out/'8.1 DAPSTEEL'
m=load(r102);es=ref('SUModelGetEntities',m)
turn(one(es,'R92 | Cama'),-3.43);turn(one(es,'R74 | TV quarto'),-1.70)
rack=one(es,'R78 | Rack');paint(ents(rack),material(m,'R103 | Laca branca acetinada',(245,243,238)))
sofa=one(es,'R95 | Sofa Ilha');paint(ents(sofa),material(m,'R103 | Boucle bege do sofa',(211,193,163)))
integr=ents(one(es,'R101 | INTEGRACAO'));office=ents(one(integr,'Q4-R10'))
erase(office,[g for g in groups(office) if name(g).startswith(('Q4-L2','S1 K1','S2 K1'))])
erase(office,[one(office,'DRV-L2')])
points=ents(one(ents(one(es,'ELI-R03 | Eletrica')),'ELI-R03 | pontos'))
label(one(points,'DRV-L2'),'DRV-L2 | reserva seca sem fiacao | +2250')
bath=ents(one(integr,'Bath |'));erase(bath,[g for g in groups(bath) if name(g).startswith(('Ralo linear 900','B2 LED quente'))])
# Alternate folded position, reusing all 21 original door members and glass panes.
opened=ref('SUGroupCreate');ok('SUEntitiesAddGroup',office,opened);label(opened,'Q4-R12 | Porta aberta | alternativa à fechada');hidden(opened,True)
members=[g for g in groups(office) if name(g).startswith(('Porta camarao','Vidro aramado'))]
assert len(members)==21
for g in members:
 lo,hi=bounds(fn('SUGroupToDrawingElement',g))
 leaf=min(2,max(0,int((((lo[0]+hi[0])/2)+3.83)/.68)))
 direction=1 if leaf%2==0 else -1
 xc=-3.829389+.02+.04*leaf
 yc=.360045+.34
 oldx=-3.829389+.34+.68*leaf
 oldy=.340045
 rotation=np.array([[0,-direction,0,(xc+direction*oldy)/.0254],[direction,0,0,(yc-direction*oldx)/.0254],[0,0,1,0],[0,0,0,1]])
 t=Transform();ok('SUGroupGetTransform',g,C.byref(t))
 matrix=rotation@np.array(t.values).reshape((4,4),order='F')
 copy=ref('SUGroupCreate');ok('SUEntitiesAddGroup',ents(opened),copy);label(copy,name(g))
 ok('SUGroupSetTransform',copy,C.byref(Transform((C.c_double*16)(*matrix.flatten(order='F')))))
 for f in arr('SUEntities','Faces',ents(g)):
  vertices=arr('SULoop','Vertices',ref('SUFaceGetOuterLoop',f))
  coords=(P3*len(vertices))();loop=ref('SULoopInputCreate')
  for idx,v in enumerate(vertices):
   ok('SUVertexGetPosition',v,C.byref(coords[idx]));ok('SULoopInputAddVertexIndex',loop,C.c_size_t(idx))
  face=Ref();ok('SUFaceCreate',C.byref(face),coords,C.byref(loop));ok('SUEntitiesAddFaces',ents(copy),C.c_size_t(1),(Ref*1)(face))
  for side in ['Front','Back']:
   mat=Ref()
   if fn('SUFaceGet'+side+'Material',f,C.byref(mat))==0:ok('SUFaceSet'+side+'Material',face,mat)
living=ents(one(integr,'Living |'));print('living', [name(g) for g in groups(living)],flush=True)
erase(living,[g for g in groups(living) if not any(s in name(g).lower() for s in ['arte','quadro','buffet','painel'])])
drain=one(es,'R47 | Ralo linear720');hidden(drain,False)
ok('SUDrawingElementSetLayer',fn('SUGroupToDrawingElement',drain),ref('SUModelGetDefaultLayer',m))
li=load(next(dap.glob('ILUMIN*/*.skp')))
le=ents(groups(ref('SUModelGetEntities',li))[0])
erase(le,[g for g in groups(le) if name(g).startswith(('Contexto','Retirado')) or 'EXISTENTES' in name(g)])
for g in groups(le):
 if ' | feixe ' in name(g):hidden(g,True)
 else:ok('SUDrawingElementSetLayer',fn('SUGroupToDrawingElement',g),ref('SUModelGetDefaultLayer',li))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'IL_R07.skp';ok('SUModelSaveToFile',li,str(p).encode());d=Ref();ok('SUModelLoadDefinition',m,str(p).encode(),C.byref(d))
 ins=ref('SUComponentDefinitionCreateInstance',d);ok('SUComponentInstanceSetName',ins,'R103 | IL-R07 integrada'.encode());ok('SUEntitiesAddInstance',es,ins)
p=out/'MaxHaus_R103_Integrado_REVISAR.skp';ok('SUModelSaveToFile',m,str(p).encode());print(p,flush=True)
