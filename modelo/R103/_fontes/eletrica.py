from su_api import *
import csv,runpy
out=Path(__file__).resolve().parents[1]
dap=next(root/'8.1 DAPSTEEL' for root in (out.parent,out) if (root/'8.1 DAPSTEEL').is_dir())
source=next(dap.glob('ELETRICA*/_fontes/dados.py'))
data=runpy.run_path(str(source))
m=load(next(out.glob('*.skp')))
def sub(es,n):return ref('SUGroupGetEntities',next(g for g in groups(es) if string('SUGroupGetName',g).startswith(n)))
groups3d=groups(sub(sub(ref('SUModelGetEntities',m),'ELI-R03 | Eletrica'),'ELI-R03 | pontos'))
boxes={}
for g in groups3d:
 key=string('SUGroupGetName',g).split(' | ')[0]
 a,b=bounds(fn('SUGroupToDrawingElement',g));boxes[key]=[round((i+j)*500+d) for i,j,d in zip(a,b,[3929,4705,0])]
rooms={'Living':('EST','TV','HALL'),'Quarto-1':('QP','OF'),'Office-Quarto-2':('Q2',),'Banheiro':('BAN',),'Eletrica':('GER',)}
for room,codes in rooms.items():
 if not any(p['amb'] in codes for p in data['PONTOS']):continue
 path=out/room;path.mkdir(exist_ok=True)
 with (path/'Pontos_ELI-R03.csv').open('w',encoding='utf-8-sig') as file:
  writer=csv.writer(file,delimiter=';');writer.writerow(['ID','Ambiente','X mm','Y mm','Altura mm','Situação','Função','Circuito','Comando','Conferência no SKP','Observação do caderno'])
  for p in data['PONTOS']:
   if p['amb'] not in codes:continue
   match=boxes.get(p['id'])
   if match:assert match==[p['x'],p['y'],p['h']],(p['id'],match,p)
   writer.writerow([p['id'],data['AMB'][p['amb']],p['x'],p['y'],p['h'],p['status'],p['funcao'],p['circ'],p['cmd'],'Caixa conferida' if match else 'Referência do caderno',p['obs']])
assert len(boxes)==83
