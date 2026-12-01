from pathlib import Path
import sys, re, math, textwrap, json, html, shutil, os
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
O=Path(__file__).resolve().parents[1]; B=O.parent.parent; S=O.parent/'2026-12-01_IL_R07_Planta_Base_Quarto2_Banho'
if not S.exists(): S=O/'_fontes/acervo_IL_R07'
sys.path.insert(0,str(S/'_fontes')); import draw as d
(O/'pranchas').mkdir(exist_ok=True); (O/'CAD').mkdir(exist_ok=True); (O/'interfaces').mkdir(exist_ok=True)
d.lay('C02-CARIMBO',7);d.lay('C02-TEXTO',7);d.lay('C02-INTERFACE',6);d.lay('IL-Q4-L2',30)
pages=[]
def text(x,y,s,h=2.8,layer='C02-TEXTO'):d.txt((x,y),s,h,layer)
def para(x,y,s,width=170,h=2.8):
 for line in textwrap.wrap(s,width=max(12,int(width/(h*.55))),break_long_words=False,break_on_hyphens=False):text(x,y,line,h);y-=h*1.65
 return y-3

def begin(title,scale='SEM ESCALA'):
 d.P=[];d.rect(10,10,410,287,'C02-CARIMBO');d.line((10,270),(410,270),'C02-CARIMBO');d.line((10,28),(410,28),'C02-CARIMBO')
 text(16,278,title,5);text(16,18,'MAXHAUS 81 | MAINFLOOR | IL-R07 / C02 | 01.12.2026',2.5)
 text(230,18,'A3 420 x 297 mm | '+scale,2.5);text(16,12,'EM COMPATIBILIZACAO - NAO LIBERADO PARA OBRA',2.2)
 return title

def end(title):pages.append((title,list(d.P)))

def bounds(p):
 t,l,a=p
 if t=='L':return list(a)
 if t=='P':return a[0]
 if t=='C':return [(a[0][0]-a[1],a[0][1]-a[1]),(a[0][0]+a[1],a[0][1]+a[1])]
 return [a[0]]
def place(ps,box,x,y,sc,off=()):
 x0,y0,x1,y1=box
 for t,l,a in ps:
  if l in off:continue
  pp=bounds((t,l,a))
  if not all(x0<=p[0]<=x1 and y0<=p[1]<=y1 for p in pp):continue
  def tr(p):return (x+(p[0]-x0)*sc,y+(p[1]-y0)*sc)
  if t=='L':d.line(tr(a[0]),tr(a[1]),l)
  elif t=='P':d.pl([tr(p) for p in a[0]],l,a[1],a[2]*sc)
  elif t=='C':d.circ(tr(a[0]),a[1]*sc,l)
  elif t=='T':
   at,s,h,j,r=a
   if 'buffet' in s.lower():s='HALL: mira em revisao (buffet removido)'
   if 'porta de correr serralheria' in s:s='PORTA: alternativas Kitchen R04'
   d.txt(tr(at),s,max(1.9,h*sc),l,j,r)

d.planta();plant=list(d.P)
d.P=[];d.vistas();views=list(d.P)
# Cover and current decisions.
t=begin('ILUMINACAO | CADERNO INTEGRADO')
y=251
for title,body in [('01 / DIRETRIZ DO PROPRIETARIO','Preservar a ambicao e a atmosfera dos ambientes. Duas linhas de spots desde a porta de serralheria ate o centro do MaxQuintal, com sofa-cama. Banheiro: quatro spots de luz branca e fitas quentes acima e abaixo do espelho, aproveitando o ponto existente.'),('02 / BASE DOCUMENTAL','COMPAT-PB R00 + IL-R07 + Kitchen Q4 R04 + interfaces Bath e Living. Planta base prevalece para o existente; mudancas de uso e infraestrutura sao novas execucoes. Referencias antigas a cozinha e closet nao substituem o atual Quarto 2.'),('03 / ESCOPO DESTA REVISAO','C02 reorganiza o caderno inteiro em A3 horizontal e agrega S1, S2, Q4-L2 e pendencias dos tres ambientes. Coordenadas dos dez spots preservadas. Cortes e fachos herdados da IL-R07 nao foram recalculados. R100 nao alterado.')]:
 text(18,y,title,3.5);y=para(18,y-8,body,178);y-=8
text(222,251,'LEITURA DAS PRANCHAS',3.5)
y=para(222,240,'Plantas e cortes vetoriais; circuitos e pontos de laje; quadro de focos; quantitativos de referencia; compatibilizacao entre Lighting, Bath, Kitchen e Living.',170)
y=para(222,y-8,'As cotas sao nominais e devem ser conferidas no local. EB: incerteza de aproximadamente 100 mm. Impressao A3 em 100%, sem ajustar a pagina.',170)
y=para(222,y-8,'4000 K no teto do banho e 2700 K nas fitas sao referencias propostas. Halo/Tiny nessas variantes e IP65 no box ainda exigem ficha correta. Precos e alegacoes de mercado do acervo nao foram revalidados.',170)
y=para(222,y-8,'CAD: arquivos DXF R12 com entidades editaveis. Pranchas em unidades de papel (mm); geometria original 1:1 fornecida separadamente. Abertura e gravacao DWG no CADCraft ainda nao confirmadas.',170)
end(t)
t=begin('PLANTA GERAL | PONTOS E FACHOS','1:50')
place(plant,(-300,-400,8200,9900),20,43,.02,('IL-NOTA',))
y=250
for s in ['A IL-R07 preserva living, hall e quarto principal da IL-R06.','QUARTO 2: 2 linhas de 5 spots. K1D atende tres pares; K2D atende dois pares no MaxQuintal.','BANHEIRO: B1 para quatro spots; B2 para fitas superior e inferior do espelho.','HALL: Living informou retirada dos buffets. A mira do P-H1 depende de revisao; facho antigo exibido apenas como referencia.','TR-T: preservar trilho preto Stella. EB-08 so substitui PN-T depois de confirmado no local.','CLARABOIA: manter fixacoes fora do vidro. Conferir encontro com moldura, pendente e forros.','CORES: identificam circuitos e fachos; nao representam a cor real da luz. Linhas cinza: infraestrutura de estudo.']:
 y=para(215,y,s,180);y-=5
end(t)
t=begin('QUARTO 2 | TETO, S1 / S2 E FITA DOS NICHOS','1:25')
place(plant,(-100,-100,2240,5350),22,40,.04,('IL-NOTA',))
def qpt(x,y):return (22+(x+100)*.04,40+(y+100)*.04)
d.pl([qpt(380,2320),qpt(380,5040)],'IL-Q4-L2',False,.8)
for name,x,y in [('S1',2085,4960),('S2',2085,1780)]:
 d.circ(qpt(x,y),2,'C02-INTERFACE');a=qpt(x,y);text(a[0]+4,a[1],name,3,'C02-INTERFACE')
y=251
for s in ['S1: X 2085 / Y 4960 / Z +1100. Entrada: K1D, K2D e Q4-L2 com comandos separados.','S2: X 2085 / Y 1780 / Z +1100. Segundo comando de K2D junto ao sofa-cama. Topologia e compatibilidade com dimmer pendentes.','Q4-L2: LED sob nichos da bancada; X 380, Y 2320 a 5040, Z aproximadamente +1240. Extensao nominal de referencia 2,72 m; segmentos e comprimento util dependem da marcenaria.','2700 K como referencia; comando proprio em S1 e fonte acessivel. Potencia, tensao, perfil e dimensionamento da fonte a definir.','SPOTS: X 820 / 1420; Y 4615 / 3747 / 2879 / 2010 / 1142. Três pares a +2460 e dois a +2320.','AC-Q4: reserva oeste entre +2000 e +2300; nicho desse trecho termina a +1900. Conferir facho, dreno, eletrodutos e manutencao.','TORRE AT-A: 600 x 600, canto R420, topo +2320. Afastamentos e exaustao permanecem pendentes.','PORTAS: duas alternativas na Kitchen R04. Preservar acesso ao S1 e compatibilizar fixacoes com o forro.']:
 y=para(145,y,s,245,2.7)
end(t)
t=begin('BANHEIRO | QUATRO SPOTS E ESPELHO','1:20')
place(plant,(2150,2200,3800,4930),22,58,.05,('IL-NOTA',))
y=251
for s in ['B1: quatro spots, com luz branca. Estudo: tres Halo e um Tiny no box, 4000 K. Confirmar SKU, recorte, embutimento e IP apropriado; fichas antigas 2700 K/IP20 nao comprovam a proposta.','B2: fitas quentes em cima e embaixo do espelho, aproveitando EB-05. Estudo: duas extensoes de 1,60 m a +2,24 e +1,34.','FORRO +2,33: apenas 90 mm nominais acima do espelho. Compatibilizar perfis, cabos, montagem e acesso da fonte.','EB-04 / EB-05: conferir em campo. Tensao, potencia e percurso devem ser confirmados antes da execucao.','P02 R06: giro para dentro. Conferir B1d com folha aberta e sombras. Compatibilizar box com chuveiro, duto e exaustao.','Acabamentos mantidos: Gouache Bleu Nuit, bancada Linho e metais niquel escovado.','Integracao do forro e da iluminacao ao R100 permanece pendente, assim como cortes da ultima fiada e quantitativos.']:
 y=para(140,y,s,250,2.9);y-=3
end(t)
# Nine original sections, distributed on five landscape sheets.
regions=[('ESTAR E HALL',(9500,9400,16750,12600),.045),('SALA DE TV',(9500,5400,19200,8600),.037),('QUARTO PRINCIPAL',(9500,1400,18000,4600),.042),('QUARTO 2 | LONGITUDINAL',(9500,-2800,15100,400),.06),('QUARTO 2 E BANHO | TRANSVERSAIS',(15100,-2800,21000,400),.06)]
for title,box,sc in regions:
 t=begin('CORTES | '+title,'ESCALA GRAFICA')
 place(views,box,23,90,sc,('IL-FOLHA',))
 para(20,65,'Cortes e fachos herdados da IL-R07. Valores de iluminancia sao estimativas do estudo original, sem nova simulacao. Conferir niveis e detalhes com Kitchen Q4 R04 e Bath. A fita Q4-L2 e o AC ainda nao aparecem nestes cortes.',375,2.7)
 text(22,252,title+' | geometria de referencia',3.3)
 end(t)
# Axonometry converted from native SVG polygons/lines/text to editable CAD entities.
t=begin('AXONOMETRIA | FACHOS DE REFERENCIA')
root=ET.parse(S/'_fontes/axo.svg').getroot();vx,vy,vw,vh=map(float,root.attrib['viewBox'].split());sc=min(365/vw,210/vh)
def ax(x,y):return (25+(float(x)-vx)*sc,43+(vy+vh-float(y))*sc)
for e in root:
 tag=e.tag.split('}')[-1];a=e.attrib
 if tag=='polygon':d.pl([ax(*v.split(',')) for v in a['points'].split()],'A-MOB',True)
 elif tag=='line':d.line(ax(a['x1'],a['y1']),ax(a['x2'],a['y2']),'IL-TXT')
 elif tag=='circle':d.circ(ax(a['cx'],a['cy']),float(a['r'])*sc,'IL-TXT')
 elif tag=='text':d.txt(ax(a['x'],a['y']),e.text or '',max(1.8,float(a['font-size'])*sc),'IL-TXT')
text(20,255,'Esquema espacial da IL-R07; nao comprova integracao ao modelo R100.',2.8);end(t)
# Preserve all prose and every table row from the prior complete caderno.
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.buf=[];self.lines=[]
 def flush(self):
  s=' '.join(''.join(self.buf).split());self.buf=[]
  if s:self.lines.append(s)
 def handle_starttag(self,tag,attrs):
  if tag in ['svg','style','script']:self.skip+=1
  if self.skip:return
  if tag in ['p','li','div','tr','h3']:self.flush()
  if tag in ['td','th'] and self.buf:self.buf.append(' | ')
 def handle_endtag(self,tag):
  if tag in ['svg','style','script']:self.skip-=1;return
  if not self.skip and tag in ['p','li','div','tr','h3']:self.flush()
 def handle_data(self,s):
  if not self.skip:self.buf.append(s)
raw=(S/'Abrir_IL-R07.html').read_text();parts=re.split(r'<h2>(.*?)</h2>',raw,flags=re.S)
for i in range(1,len(parts),2):
 key=int(parts[i].split(' · ')[0])
 if key in [3,4,5]:continue
 title=parts[i];body=parts[i+1].split('</main>')[0];ex=Extract();ex.feed(body);ex.flush()
 title=title.replace('Decisões já tomadas','Decisoes registradas na IL-R07 (ver interfaces C02)')
 t=begin('MEMORIAL | '+title[:75]);y=251;col=0
 for s in ex.lines:
  lines=textwrap.wrap(s,112,break_long_words=False,break_on_hyphens=False)
  for ln in lines:
   if y<43:
    if col==0:col=1;y=251
    else:end(t);t=begin('MEMORIAL | '+title[:65]+' / continuacao');col=0;y=251
   text(18+col*198,y,ln,2.7);y-=4.6
  y-=3
 end(t)
# Full source interface records, own sheets.
paths=[B/'4.1. Kitchen/2026-12-01_Estudo_04_Quarto_Escritorio/2026-12-01_Executivo_Q4_R04/Interface_Lighting_C01_Q4_R04.md',B/'3.1. Bath/2026-12-01_Interfaces_IL-R07/INTERFACES_BATH_IL-R07_C01.md',B/'5.1 Living/2026-12-01_Interfaces_Lighting/INTERFACES_IL_R07_C01.md']
for file in paths:
 if not file.exists(): file=O/'interfaces'/file.name
 if file.parent != O/'interfaces': shutil.copy2(file,O/'interfaces'/file.name)
 t=begin('INTERFACES | '+('KITCHEN' if 'Kitchen' in str(file) else 'BATH' if 'Bath' in str(file) else 'LIVING'));y=252;col=0
 for ln in file.read_text().splitlines():
  if not ln.strip() or re.match(r'^\|[-| ]+\|$',ln):continue
  ln=ln.replace('**','').replace('`','').lstrip('# ')
  for s in textwrap.wrap(ln,108,break_long_words=True):
   if y<43:
    if col==0:col=1;y=252
    else:end(t);t=begin('INTERFACES | CONTINUACAO');y=252;col=0
   text(18+198*col,y,s,2.65);y-=4.5
  y-=3
 end(t)
# Write identical sheet geometry to SVG and CAD.
master=[];titles=[]
for i,(title,ps) in enumerate(pages,1):
 d.P=ps; text(357,12,f'IL-{i:02d} / {len(pages):02d}',2.5)
 name=f'IL-{i:02d}';titles.append({'id':name,'titulo':title})
 d.svg(str(O/'pranchas'/f'{name}.svg'),((0,0),(420,297)),1)
 p=O/'pranchas'/f'{name}.svg';s=p.read_text().replace('viewBox="0 0 420 297"','width="420mm" height="297mm" viewBox="0 0 420 297"');s=s.replace('stroke-width="0.8"','stroke-width="0.18"').replace('stroke-width="1.6"','stroke-width="0.35"').replace('stroke-width="0.6"','stroke-width="0.18"').replace('stroke-width="0.7"','stroke-width="0.15"').replace('stroke-dasharray="6 4"','stroke-dasharray="2 1"');p.write_text(s)
 d.dxf(str(O/'CAD'/f'{name}_A3.dxf'))
 for typ,l,a in d.P:
  dx=(i-1)*440
  tr=lambda p:(p[0]+dx,p[1])
  if typ=='L':a=(tr(a[0]),tr(a[1]))
  elif typ=='C':a=(tr(a[0]),a[1])
  elif typ=='P':a=([tr(p) for p in a[0]],a[1],a[2])
  elif typ=='T':a=(tr(a[0]),)+a[1:]
  master.append((typ,l,a))
d.P=master;d.dxf(str(O/'CAD/MaxHaus_IL_R07_C02_Caderno_A3.dxf'))
shutil.copy2(S/'IL-R07_Planta_Base.dxf',O/'CAD/IL_R07_Original_1para1.dxf')
css='''@page{size:A3 landscape;margin:0}*{box-sizing:border-box}body{margin:0;background:#e5eaf0;font-family:Arial}nav{background:#193546;color:white;padding:18px;position:sticky;top:0;z-index:2}nav a{color:white;margin:8px}section{width:420mm;height:297mm;background:white;margin:20px auto;box-shadow:0 2px 12px #999;overflow:hidden}section svg{width:420mm;height:297mm;display:block}button{padding:8px 16px;margin:8px}@media print{nav{display:none}body{background:white}section{margin:0;box-shadow:none;break-after:page}}'''
h='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>MaxHaus | Caderno A3 horizontal C02</title><style>'+css+'</style><body><nav><b>MAXHAUS · IL-R07 / C02 · A3 HORIZONTAL</b><button onclick="window.print()">Imprimir A3 / salvar PDF</button><a href="CAD/MaxHaus_IL_R07_C02_Caderno_A3.dxf">CAD editavel</a><select onchange="location.hash=this.value"><option>Ir para prancha</option>'+''.join(f'<option value="{v["id"]}">{v["id"]} · {html.escape(v["titulo"])}</option>' for v in titles)+'</select></nav>'
for v in titles:h+='<section id="'+v['id']+'">'+(O/'pranchas'/f'{v["id"]}.svg').read_text()+'</section>'
h+='</body></html>';tmp=O/'Abrir_Caderno_A3.html.tmp';tmp.write_text(h);os.replace(tmp,O/'Abrir_Caderno_A3.html')
(O/'_fontes/pranchas.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2))
(O/'README.md').write_text(f'''# Lighting IL-R07 / C02 — A3 horizontal\n\n{len(pages)} pranchas de 420 × 297 mm. Abrir Abrir_Caderno_A3.html. Impressao A3 paisagem, escala 100%, sem margens/cabecalhos do navegador.\n\nCAD/MaxHaus_IL_R07_C02_Caderno_A3.dxf: pranchas em model space, unidades de papel em mm, separadas por 440 mm em X. CAD/IL-XX_A3.dxf: folhas individuais para impressao 1:1. CAD/IL_R07_Original_1para1.dxf: desenho original da IL-R07 em coordenadas reais; nao confundir com as pranchas reduzidas.\n\nC02 incorpora graficamente S1/S2 e Q4-L2 em planta; preserva dez spots; registra interfaces de Bath, Kitchen e Living. Os cortes/fachos sao herdados, sem recalculo. Memorial e orcamento anteriores reproduzidos como referencia, sujeitos as notas C02. Buffet removido informado por Living: mira hall pendente.\n\nBase GitHub conferida: main aa89329c28b4782d791f0c25460bf062bcc0a5f9 e Claude b9cada835b54024263064798bb447b8ab479ca85. A branch Claude guarda COMPAT-PB R00; sua cozinha/closet e NE-06/08 sao historicos diante do Quarto 2 atual. Documentos vinculados no registro de integracao.\n\nNao houve integracao ao R100 nem nova validacao luminotecnica. Sem abertura CADCraft confirmada ou DWG novo. Fontes geradoras em _fontes; arquivos de interface em interfaces.\n''')
print(json.dumps({'pasta':str(O),'pranchas':len(pages),'entidades':len(master)},ensure_ascii=False))
