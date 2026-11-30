import sys,hashlib
sys.path.insert(0,'/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor/3.1. Bath/2026-10-26_R48_Bleu_Nuit/_fontes')
from su_api import *
B=Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor');O=B/'2026-11-27_R100';source=B/'2026-11-26_R95/Integrado/MaxHaus_R95.skp';out=O/'MaxHaus_R100.partial.skp'
assert not out.exists()
m=load(source);es=ref('SUModelGetEntities',m)
def mat(name,rgb):
 ma=ref('SUMaterialCreate');ok('SUMaterialSetName',ma,name.encode());co=Color(*rgb,255);ok('SUMaterialSetColor',ma,C.byref(co));ok('SUModelAddMaterials',m,C.c_size_t(1),(Ref*1)(ma));return ma
def sr(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
def group(es,name):
 g=ref('SUGroupCreate');ok('SUGroupSetName',g,name.encode());ok('SUEntitiesAddGroup',es,g);return g,ref('SUGroupGetEntities',g)
def erase(es,g,typ):ok('SUEntitiesErase',es,C.c_size_t(1),(Ref*1)(fn('SU'+typ+'ToEntity',g)))
def snapshot():
 rows={}
 for typ,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:
   t=Transform();ok('SU'+typ+'GetTransform',g,C.byref(t));rows[str(pid(fn('SU'+typ+'ToEntity',g)))]=dict(name=string('SU'+typ+'GetName',g),transform=list(t.values),bounds=bounds(fn('SU'+typ+'ToDrawingElement',g)))
 return rows
before=snapshot();removed=[];changed=[]
for g in list(groups(es)):
 if 'Banheiro Highlands vertical' in string('SUGroupGetName',g):
  removed.append(pid(fn('SUGroupToEntity',g)));erase(es,g,'Group')
assert len(removed)==1,removed
class P2(C.Structure):_fields_=[('x',C.c_double),('y',C.c_double)]
class Mapping(C.Structure):_fields_=[('num',C.c_size_t),('uv',P2*4),('points',P3*4),('material',Ref),('projection',P3)]
data=json.loads((O/'_fontes/geometry.json').read_text());materials={}
for name,info in data['materials'].items():
 ma=mat('R100 Gouache Linho | '+name,tuple(sr(v) for v in info['rgba'][:3]));materials[name]=ma
 if 'texture' in info:
  tx=Ref();ok('SUTextureCreateFromFile',C.byref(tx),info['texture'].encode(),C.c_double(1),C.c_double(1));ok('SUMaterialSetTexture',ma,tx)
parent,pe=group(es,'R100 | Banheiro Gouache Bleu Nuit | bancada Linho')
for ob in data['objects']:
 g,ge=group(pe,ob['name'])
 for f in ob['faces']:
  pts=(P3*4)(*[P3(*(v/.0254 for v in ob['verts'][idx])) for idx in f['v']],P3(0,0,0));loop=ref('SULoopInputCreate')
  for i in range(3):ok('SULoopInputAddVertexIndex',loop,C.c_size_t(i))
  face=Ref();r=fn('SUFaceCreate',C.byref(face),pts,C.byref(loop))
  if r:continue
  ma=materials[f['mat']];ok('SUFaceSetFrontMaterial',face,ma);ok('SUFaceSetBackMaterial',face,ma)
  if 'texture' in data['materials'][f['mat']]:
   mp=Mapping(3,(P2*4)(*[P2(*u) for u in f['uv']],P2(0,0)),pts,ma,P3(0,0,0));rr=fn('SUFacePositionMaterial',face,C.c_bool(True),C.byref(mp))
   if rr:
    mp.uv=(P2*4)(P2(0,0),P2(1,0),P2(0,1),P2(0,0));ok('SUFacePositionMaterial',face,C.c_bool(True),C.byref(mp))
   ok('SUFacePositionMaterial',face,C.c_bool(False),C.byref(mp))
  ok('SUEntitiesAddFaces',ge,C.c_size_t(1),(Ref*1)(face))
  for edge in arr('SUFace','Edges',face):ok('SUDrawingElementSetHidden',fn('SUEdgeToDrawingElement',edge),C.c_bool(True))
print('saving',flush=True);ok('SUModelSaveToFile',m,str(out).encode());ok('SUModelRelease',C.byref(m));m=load(out);es=ref('SUModelGetEntities',m);after=snapshot();unmodified=[k for k in before if int(k) not in removed+changed]
assert all(before[k]==after[k] for k in unmodified),'External root mismatch'
assert all(str(k) not in after for k in removed)
dining=next(g for g in groups(es) if pid(fn('SUGroupToEntity',g))==2005034)
chairs=[string('SUComponentInstanceGetName',i) for i in instances(ref('SUGroupGetEntities',dining)) if 'Analu Caramelo' in string('SUComponentInstanceGetName',i)]
assert len(chairs)==4,chairs
report={'chairs_verified':chairs,'materials_imported':list(data['materials']),'base':str(source),'output':str(out),'reopened_sdk':'SketchUp 2024','removed_root_ids':removed,'modified_bath_root_ids':changed,'unmodified_roots_verified':len(unmodified),'imported_objects':len(data['objects']),'limitations':['Renders provenientes do estudo Blender aprovado; nao capturas do SketchUp reaberto.','Biblioteca nativa 2024 reabriu o arquivo; validacao interativa no aplicativo nao realizada.']}
(O/'Verificacao.json').write_text(json.dumps(report,indent=2));ok('SUModelRelease',C.byref(m));print('VERIFIED',report,flush=True)

import os
os.replace(out,O/'MaxHaus_R100.skp')
report['output']=str(O/'MaxHaus_R100.skp')
(O/'Verificacao.json').write_text(json.dumps(report,indent=2))
