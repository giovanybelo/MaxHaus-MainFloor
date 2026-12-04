# R102: a partir da R101. (1) remove a cortina de veludo R17 e o trilho CT01 do living;
# (2) piso monolítico Protécnica cor Linho em todos os ambientes do Kitchen (Quarto 2 + hall) e do Living (living, jantar, hall).
import sys,json,ctypes as C
from pathlib import Path
B=Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from su_api import *
OUT=Path(sys.argv[1])
m=load(B/'2026-12-01_R101_Integrado/MaxHaus_R101_Integrado_REVISAR.skp');es=ref('SUModelGetEntities',m)
log={'removidos':[],'piso':{}}
# material
a=ref('SUMaterialCreate');ok('SUMaterialSetName',a,'R102 | Piso monolitico Protecnica | Linho | ref oficial RGB 199 200 197'.encode())
ok('SUMaterialSetColor',a,C.byref(Color(199,200,197,255)));ok('SUModelAddMaterials',m,C.c_size_t(1),(Ref*1)(a))
def setmat(f):
    ok('SUFaceSetFrontMaterial',f,a);ok('SUFaceSetBackMaterial',f,a)
def quarto_ou_living(b):
    cx=(b[0][0]+b[1][0])/2;cy=(b[0][1]+b[1][1])/2
    if cy< -2.02 and cx> -1.74: return None          # quarto principal
    if cx< -1.74 and cy< -2.47: return None           # closet
    if -1.74<cx< -0.21 and -2.47<cy<0.27: return None # banheiro
    return 'Kitchen' if cx< -1.74 else 'Living'
def faces(g): return arr('SUEntities','Faces',ref('SUGroupGetEntities',g))
erase=[]
for g in groups(es):
    p=pid(fn('SUGroupToEntity',g));n=string('SUGroupGetName',g)
    if p in (2142581,2136188):
        erase.append(fn('SUGroupToEntity',g));log['removidos'].append([p,n])
    elif p==17992178:   # R95 monolitico (camada de acabamento)
        for f in faces(g):
            z=quarto_ou_living(bounds(fn('SUFaceToDrawingElement',f)))
            if z: setmat(f);log['piso'][z]=log['piso'].get(z,0)+1
    elif p in (415545,415633,415505):  # Floor_Kitchen, Floor_Living_Room, Floor_Dining_Room (base)
        for f in faces(g): setmat(f)
        log['piso'][n]=len(faces(g))
    elif n.startswith('R101 | INTEGRACAO'):
        for sg in groups(ref('SUGroupGetEntities',g)):
            if string('SUGroupGetName',sg).startswith('Q4-R10'):
                for qg in groups(ref('SUGroupGetEntities',sg)):
                    if string('SUGroupGetName',qg).startswith('Piso monolitico Linho'):
                        ok('SUGroupSetName',qg,'Piso monolitico Protecnica Linho | Q4 Quarto 2'.encode())
                        for f in faces(qg): setmat(f)
                        log['piso']['Quarto 2 (R101)']=len(faces(qg))
assert len(erase)==2, log
ok('SUEntitiesErase',es,C.c_size_t(len(erase)),(Ref*len(erase))(*erase))
ok('SUModelSaveToFile',m,str(OUT).encode())
print(json.dumps(log,ensure_ascii=False),flush=True)
import os;os._exit(0)
