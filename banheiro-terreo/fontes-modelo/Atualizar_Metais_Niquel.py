import sys,os,json
from pathlib import Path
B=Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor');sys.path.insert(0,str(B/'3.1. Bath/2026-10-26_R48_Bleu_Nuit/_fontes'));from su_api import *
O=B/'3.1. Bath/2026-11-28_Estudos_Vivant_Marin';files=[B/'2026-11-27_R100/MaxHaus_R100.skp']+[O/f/('MaxHaus_Vivant_'+f+'.skp') for f in ['01_Horizontal','02_Vertical']]
full={7552062,9110226,7586404,8865358,9110224,17794882}
def ents(o,t):return ref('SUGroupGetEntities',o) if t=='Group' else ref('SUComponentDefinitionGetEntities',ref('SUComponentInstanceGetDefinition',o))
def snap(es):
 r={}
 for t,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for o in items:
   tr=Transform();ok('SU'+t+'GetTransform',o,C.byref(tr));r[str(pid(fn('SU'+t+'ToEntity',o)))]=[string('SU'+t+'GetName',o),list(tr.values),bounds(fn('SU'+t+'ToDrawingElement',o))]
 return r
def paint(es):
 global faces
 for f in arr('SUEntities','Faces',es):ok('SUFaceSetFrontMaterial',f,ma);ok('SUFaceSetBackMaterial',f,ma);faces+=1
 for t,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:paint(ents(g,t))
def selected(es,words):
 for t,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:
   n=string('SU'+t+'GetName',g).lower()
   if any(w in n for w in words):paint(ents(g,t))
   else:selected(ents(g,t),words)
for path in files:
 m=load(path);es=ref('SUModelGetEntities',m);before=snap(es);ma=ref('SUMaterialCreate');ok('SUMaterialSetName',ma,b'Banheiro | Niquel escovado | 28nov');co=Color(199,194,184,255);ok('SUMaterialSetColor',ma,C.byref(co));ok('SUModelAddMaterials',m,C.c_size_t(1),(Ref*1)(ma));faces=0
 for t,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:
   id=pid(fn('SU'+t+'ToEntity',g));n=string('SU'+t+'GetName',g);ge=ents(g,t)
   if id in full:paint(ge)
   elif id==17574736:selected(ge,['perfil','batente','trilho','carro','guia','puxador','suporte','limitador'])
   elif id==17736424:selected(ge,['puxador','tranqueta','dobrad','tranca'])
   elif id==17794938:selected(ge,['inox','moldura','aro','metal'])
   elif 'Banheiro Gouache Bleu Nuit' in n or 'Banheiro Vivant Marin' in n:selected(ge,['heritage','sifao'])
 assert faces>100
 tmp=path.with_suffix('.nickel_tmp.skp');ok('SUModelSaveToFile',m,str(tmp).encode());ok('SUModelRelease',C.byref(m));m=load(tmp);es=ref('SUModelGetEntities',m);assert snap(es)==before
 mats=arr('SUModel','Materials',m);assert any('Niquel escovado | 28nov' in string('SUMaterialGetName',a) for a in mats)
 ok('SUModelRelease',C.byref(m));os.replace(tmp,path)
 (path.parent/'Metais_Niquel_SKP_Verificacao.json').write_text(json.dumps({'arquivo':str(path),'acabamento':'Niquel escovado','faces_atualizadas':faces,'geometria_preservada':True,'reabertura':'SDK SketchUp 2024','observacao':'Visualizacao SKP por cor; rugosidade e anisotropia presentes nas cenas Blender.'},indent=2));print('NICKEL_VERIFIED',path,faces,flush=True)
