import sys,json,ctypes as C
from pathlib import Path
B=Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from su_api import *
m=load(sys.argv[1]);es=ref('SUModelGetEntities',m)
def matname(f):
    r=Ref();e=fn('SUFaceGetFrontMaterial',f,C.byref(r));return string('SUMaterialGetName',r) if not e and r.ptr else ''
polys=[];found=[]
def walk(ents,d,hidden_parent):
    for g in groups(ents):
        n=string('SUGroupGetName',g);p=pid(fn('SUGroupToEntity',g));h=boolean('SUDrawingElementGetHidden',fn('SUGroupToDrawingElement',g)) or hidden_parent
        if 'cortina' in n.lower() or 'ct01' in n.lower(): found.append([p,n,h])
        if not h and (p in (17992178,17794467,415353,415429) or n.startswith('Piso monolitico Protecnica')):
            for f in arr('SUEntities','Faces',ref('SUGroupGetEntities',g)):
                b=bounds(fn('SUFaceToDrawingElement',f))
                if abs(b[1][2]-b[0][2])>1e-3 or b[1][2]<0.005: continue
                lo=ref('SUFaceGetOuterLoop',f);vs=arr('SULoop','Vertices',lo);pts=[]
                for v in vs:
                    q=P3();ok('SUVertexGetPosition',v,C.byref(q));pts.append((q.x*.0254,q.y*.0254))
                polys.append(dict(g=n,mat=matname(f),pts=pts))
        if d<3: walk(ref('SUGroupGetEntities',g),d+1,h)
walk(es,0,False)
sc=[string('SUSceneGetName',s) for s in arr('SUModel','Scenes',m)]
Path(sys.argv[2]).write_text(json.dumps(dict(cortina=found,polys=polys,scenes=sc),ensure_ascii=False))
print('cortina/ct01:',found,'| faces',len(polys),'| cenas',len(sc),flush=True)
import os;os._exit(0)
