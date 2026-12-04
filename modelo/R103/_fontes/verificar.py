from su_api import *
out=Path(__file__).resolve().parents[1]
m=load(next(out.glob('*.skp')))
def ent(g):return ref('SUGroupGetEntities',g)
def name(g):return string('SUGroupGetName',g)
def group(es,prefix):return next(g for g in groups(es) if name(g).startswith(prefix))
def box(g):return bounds(fn('SUGroupToDrawingElement',g))
es=ref('SUModelGetEntities',m);integr=ent(group(es,'R101 | INTEGRACAO'));office=ent(group(integr,'Q4-R10'));bath=ent(group(integr,'Bath |'))
tv=box(group(es,'R74 | TV quarto'));bed=box(group(es,'R92 | Cama'));assert tv[0][1]>-1.8 and abs(bed[0][1]+4.58)<.001
door=group(office,'Q4-R12 | Porta aberta');env=box(door);assert len(groups(ent(door)))==21
assert all(abs(a-b)<.002 for a,b in zip([env[0][0],env[1][0],env[0][1],env[1][1]],[-3.829,-3.709,.360,1.040])),env
assert not any(name(g).startswith(('DRV-L2','Q4-L2')) for g in groups(office))
assert not any('Ralo linear 900' in name(g) for g in groups(bath))
dr=box(group(es,'R47 | Ralo linear720'));assert abs(dr[1][1]-dr[0][1]-.72)<.001 and abs(dr[1][0]-dr[0][0]-.09)<.001
ins=next(i for i in instances(es) if string('SUComponentInstanceGetName',i).startswith('R103 | IL-R07'))
il=ent(groups(ref('SUComponentDefinitionGetEntities',ref('SUComponentInstanceGetDefinition',ins)))[0])
beams=[g for g in groups(il) if ' | feixe ' in name(g)]
assert len(beams)==44 and all(boolean('SUDrawingElementGetHidden',fn('SUGroupToDrawingElement',g)) for g in beams)
pairs=[name(g) for g in groups(il) if '2 Boxit Duplo' in name(g)];assert len(pairs)==7
electric=ent(group(es,'ELI-R03 | Eletrica'));points=ent(group(electric,'ELI-R03 | pontos'))
assert group(points,'DRV-L2 | reserva') and group(points,'TV-Q') and group(points,'R-QTV')
scenes=count('SUModelGetNumScenes',m);assert scenes==148
result=dict(cenas=scenes,pares_Boxit=pairs,feixes=len(beams),subgrupos_eletrica=[name(g) for g in groups(electric)],caixas=len(groups(points)),porta_aberta_limites_m=env,cama_limites_m=bed,tv_limites_m=tv,ralo_limites_m=dr)
(out/'Verificacao.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
