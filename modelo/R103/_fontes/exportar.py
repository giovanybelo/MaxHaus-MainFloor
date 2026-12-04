from su_api import *
import numpy as np,gzip,time
root=Path(__file__).resolve().parent;dest=root.parent;td=dest/'Blender_Living/Textures';td.mkdir(parents=True,exist_ok=True)
m=load(dest/'MaxHaus_R103_Integrado_REVISAR.skp');es=ref('SUModelGetEntities',m)
materials={};objects=[];rootlog=[]
def getmat(ma):
 if not ma.ptr:return 'default'
 key=str(ma.ptr)
 if key in materials:return key
 co=Color(210,210,210,255);fn('SUMaterialGetColor',ma,C.byref(co));alpha=C.c_double(1);fn('SUMaterialGetOpacity',ma,C.byref(alpha))
 name=string('SUMaterialGetName',ma);mt={'name':name,'color':[co.red/255,co.green/255,co.blue/255,alpha.value]}
 tex=Ref()
 if fn('SUMaterialGetTexture',ma,C.byref(tex))==0 and tex.ptr:
  path=td/(str(len(materials))+'.png');r=fn('SUTextureWriteToFile',tex,str(path).encode())
  if r==0:mt['texture']=str(path)
  w=C.c_size_t();h=C.c_size_t();sx=C.c_double();sy=C.c_double();fn('SUTextureGetDimensions',tex,C.byref(w),C.byref(h),C.byref(sx),C.byref(sy));mt['scale']=[sx.value,sy.value]
 materials[key]=mt;return key
def visible(de):
 if boolean('SUDrawingElementGetHidden',de):return False
 layer=ref('SUDrawingElementGetLayer',de)
 return boolean('SULayerGetVisibility',layer)
def walk(es,tr,inherit,name,depth=0,force=False):
 buckets={}
 for f in arr('SUEntities','Faces',es):
  de=fn('SUFaceToDrawingElement',f)
  if not force and not visible(de):continue
  ma=Ref();direct=fn('SUFaceGetFrontMaterial',f,C.byref(ma))==0 and ma.ptr
  if not direct:
   ma=Ref();direct=fn('SUFaceGetBackMaterial',f,C.byref(ma))==0 and ma.ptr
  if not direct:ma=inherit
  key=getmat(ma)
  mesh=Ref();ok('SUMeshHelperCreate',C.byref(mesh),f)
  nv=count('SUMeshHelperGetNumVertices',mesh);nt=count('SUMeshHelperGetNumTriangles',mesh);pts=(P3*nv)();uv=(P3*nv)();idx=(C.c_size_t*(nt*3))();got=C.c_size_t()
  ok('SUMeshHelperGetVertices',mesh,C.c_size_t(nv),pts,C.byref(got));ok('SUMeshHelperGetVertexIndices',mesh,C.c_size_t(nt*3),idx,C.byref(got));fn('SUMeshHelperGetFrontSTQCoords',mesh,C.c_size_t(nv),uv,C.byref(got))
  p=np.array([[v.x,v.y,v.z,1] for v in pts]);world=(tr@p.T).T[:,:3]*.0254
  # Only geometry intersecting the bathroom envelope.
  if False:
   ok('SUMeshHelperRelease',C.byref(mesh));continue
  uvs=[[v.x/(v.z or 1),v.y/(v.z or 1)] for v in uv]
  if not direct and key in materials and 'scale' in materials[key]:
   scale=materials[key]['scale'];uvs=[[u*scale[0],v*scale[1]] for u,v in uvs]
  bucket=buckets.setdefault(key,{'name':name,'material':key,'verts':[],'uv':[],'faces':[]})
  base=len(bucket['verts']);bucket['verts'].extend(world.tolist());bucket['uv'].extend(uvs)
  triangles=[[int(idx[i])+base,int(idx[i+1])+base,int(idx[i+2])+base] for i in range(0,nt*3,3)]
  if np.linalg.det(tr[:3,:3])<0:triangles=[t[::-1] for t in triangles]
  bucket['faces'].extend(triangles);ok('SUMeshHelperRelease',C.byref(mesh))
 objects.extend(buckets.values())
 for typ,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:
   de=fn('SU'+typ+'ToDrawingElement',g)
   if not force and not visible(de):continue
   tf=Transform();ok('SU'+typ+'GetTransform',g,C.byref(tf));tt=tr@np.array(tf.values).reshape((4,4),order='F')
   ma=Ref()
   if fn('SUDrawingElementGetMaterial',de,C.byref(ma))!=0:ma=inherit
   nm=string('SU'+typ+'GetName',g);nname=name+' / '+nm if nm else name
   ge=ref('SUGroupGetEntities',g) if typ=='Group' else ref('SUComponentDefinitionGetEntities',ref('SUComponentInstanceGetDefinition',g))
   if any(k in nm for k in ('ELI-R03 | pontos','ELI-R03 | eletrodutos','ELI-R03 | linhas','AT-A | reserva tecnica')):continue
   walk(ge,tt,ma,nname,depth+1,force)
for typ,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
 for g in items:
  de=fn('SU'+typ+'ToDrawingElement',g);name=string('SU'+typ+'GetName',g);id=pid(fn('SU'+typ+'ToEntity',g));a,b=bounds(de)
  force=False
  if not force and not visible(de):continue
  if b[0]<-4 or a[0]>4 or b[1]<-5 or a[1]>5:continue
  # Ignore floors of adjacent rooms and presentation markers outside the bathroom.
  if name.startswith('Ceiling_'):continue
  if 'marcacao' in name or 'Projecao piscina' in name:continue
  tf=Transform();ok('SU'+typ+'GetTransform',g,C.byref(tf));tr=np.array(tf.values).reshape((4,4),order='F')
  ma=Ref();fn('SUDrawingElementGetMaterial',de,C.byref(ma));ge=ref('SUGroupGetEntities',g) if typ=='Group' else ref('SUComponentDefinitionGetEntities',ref('SUComponentInstanceGetDefinition',g))
  before=len(objects);walk(ge,tr,ma,name,force=force);rootlog.append((id,name,len(objects)-before));print(name,len(objects)-before,flush=True)
materials['default']={'name':'Sem material','color':[.75,.75,.72,1]}
with gzip.open(dest/'Blender_Living/living_mesh.json.gz','wt',encoding='utf-8') as f:json.dump({'objects':objects,'materials':materials},f,separators=(',',':'))
(dest/'Blender_Living/exportacao.json').write_text(json.dumps({'objects':len(objects),'triangles':sum(len(o['faces']) for o in objects),'roots':rootlog},indent=2),encoding='utf-8')
print('EXPORTED',len(objects),flush=True);ok('SUModelRelease',C.byref(m));lib.SUTerminate()
