# -*- coding: utf-8 -*-
"""Caderno de Fornecedores · REV. Z · Executivo Final: 8 pranchas A3 em DXF, montadas e impressas no CADCraft.
Uso: python3 gerar_fornecedores.py [pasta_saida]"""
import sys
from collections import Counter
from base import *
from desenhos import *
import eletrica_eli_r03 as EL
import iluminacao_il_r10 as IL

OUT = sys.argv[1] if len(sys.argv) > 1 else '..'
F = Folha('FO', 'Caderno de Fornecedores · REV. Z EXECUTIVO FINAL', 8, REVS)
ID = ['ID', 'Tarefa', 'Quantidade']
CQ = [24, 116, 44]
esc = lambda y, tit, linhas: F.tab(XR, y, tit, ID, linhas, CQ, sz=7.2)
P_R02, P_R05 = 1.432 * 2.62, 1.374 * 2.62
lin = A['Sala de estar'] + A['Sala de TV'] + A['Hall e escada'] + A['Quarto 2 / escritório']

# ============================================================ FO-01
F.nova('01', 'Obra civil: demolição e preparo', 'Escopo da empreiteira. Paredes novas, forro e portas estão nas pranchas FO-06 e FO-07', 'escala 1:50', 'não registra o andamento', RP)
demolicao(F).norte()
y = esc(256, 'ESCOPO', [
    ['E01', 'Ensaio de estanqueidade da hidráulica, com resultado por escrito', '1 ensaio'],
    ['E02', 'Medição da resistência de isolamento da elétrica', '1 ensaio'],
    ['E03', 'Avaliação das paredes D09 e D10 por engenheiro, antes de demolir', '2 paredes'],
    ['D01', 'Vão da P03 para 0,90 × 2,10 m, a 0,23 m da parede do banheiro', '1 vão'],
    ['D02 a D04', 'Banheiro: box, piso e base até a laje, revestimentos, bancada e louças', '1 conjunto'],
    ['D06', 'Pano de vidro do fundo do box', br(1.432) + ' m'],
    ['D07', 'Forro existente, exceto o do Quarto 2', 'conforme obra'],
    ['D08', 'Pisos existentes', br(TOT) + ' m²'],
    ['D09 e D10', 'Paredes antigas entre cozinha e closet, só depois do E03', '2,43 + 1,45 m'],
    ['PP01 a PP04', 'Paredes com revestimento retirado e laje: restaurar, limpar e preparar', 'medir em obra'],
    ['PP05 e PP06', 'Contrapiso plano e nivelado, em cota única com o banheiro', br(TOT) + ' m²'],
    ['IS', 'Isolar e tamponar água, esgoto e gás da antiga cozinha', 'Gilmar, encanador']])
F.passos(XR, y, 'ORDEM', [
    ('Ensaios antes de demolir: E01, E02 e E03.', ''),
    ('Proteger esquadrias, prumadas da AT-B e o aquecedor AT-A.', ''),
    ('Não mexer no pilar de concreto da face norte do banheiro.', ''),
    ('Contrapiso é a última etapa: entregar plano, seco e limpo antes do monolítico.', '')], LR, 7.2)

# ============================================================ FO-02
F.nova('02', 'Piso', 'Monolítico nas áreas secas e porcelanato no banheiro. As opções A e B da REV. W estão encerradas', 'escala 1:50', '', RP)
piso(F)
y = esc(256, 'ESCOPO', [
    ['M1', 'Monolítico Protécnica Linho: sala de estar, sala de TV, hall e Quarto 2', br(lin) + ' m²'],
    ['M2', 'Monolítico no Quarto 1 com o closet. Cor a confirmar (ponto 4)', br(A['Quarto 1 com closet']) + ' m²'],
    ['M3', 'Juntas de movimentação e encontro na soleira do banheiro', 'a definir pela aplicadora'],
    ['C1', 'Banheiro: impermeabilização do piso, com 0,30 m além da porta, e das paredes do box até o forro', br(A['Banheiro']) + ' m² de piso'],
    ['C2', 'Banheiro: Eliane Silex Branco 90 × 90 natural (NA, cód. 8069174)', '2 caixas · 4,86 m²'],
    ['C3', 'Ralo linear do box, de parede a vidro, encostado na AT-B', '900 mm']])
y = F.passos(XR, y, 'ORDEM', [
    ('Receber o contrapiso por escrito: plano, nivelado, seco e limpo.', 'Medir a umidade antes de aplicar.'),
    ('R02 e R05 prontas antes do monolítico.', 'O piso encosta nas paredes novas sem recorte.'),
    ('Banheiro: impermeabilização, teste de estanqueidade, caimento e porcelanato.', ''),
    ('Monolítico contínuo sob a porta camarão, que tem trilho só no topo.', ''),
    ('Curar e proteger até o fim da obra.', 'A aplicadora informa o prazo de cura antes de começar.')], LR, 7.2)
F.nota(XR, y, 'Antes de comprar o porcelanato.', 'Conferir na caixa o acabamento NA e o atrito para área molhada (≥ 0,4). O polido não serve para o box. A paginação da PG-R00 era do piso anterior e precisa ser refeita.', LR, 7.2, DEM)

# ============================================================ FO-03
F.nova('03', 'Elétrica', 'Tomadas, comandos, rede e quadro da ELI-R03 (02/12), com a luz da IL-R10 (26/12)', 'escala 1:50', 'pontos da base com ±100 mm', RP)
eletrica(F)
cat = lambda c, st: sum(1 for p in EL.PONTOS if p['cat'] in c and p['status'] in st and not p['id'].startswith('AQ'))
ex, nv, off = ('MANTER', 'REAPROVEITAR', 'CONFERIR'), ('NOVO',), ('DESATIVAR',)
linha = lambda i, s, c: [i, s, '%d existentes · %d a fazer' % (cat(c, ex), cat(c, nv))]
y = esc(256, 'ESCOPO', [
    ['QD', 'Quadro: identificar circuitos, 14 circuitos (C01 a C14), DR e DPS', '1 conjunto'],
    linha('T', 'Tomadas de uso geral', ('TOM',)), linha('TUE', 'Uso específico: toalheiro T20, rack BT-TV, reserva DRV-L2, exaustor e AT-A', ('TUE',)),
    linha('S', 'Comandos de luz e persianas', ('CMD',)), linha('MP', 'Motores de persiana J01 a J05', ('MOT',)), linha('R', 'Rede: Cat6 a partir do rack na sala de TV', ('REDE',)),
    ['X', 'Isolar, com tampa cega: BT-3, BT-4, BT-5, MQ e R-Q2S', '%d pontos' % cat(('TOM', 'TUE', 'REDE'), off)],
    ['AT', 'Aterramento, equipotencialização e ensaios com laudo', '1 conjunto']])
y = F.tab(XR, y, 'CAIXAS COM AUTOMAÇÃO (fase + neutro)', ['Caixa', 'Peças'], [
    ['S-H1', '2 peças 4 × 2: sala principal, foco, pendentes e hall'], ['Cabeceira do Quarto 1', '1 dimmer de 2 teclas: quadrado e cabeceira; posição a definir'],
    ['S-Q1', '2 peças 4 × 2: tecla sem carga do quadrado e dimmer do closet']], [48, 136], sz=7.2)
y = F.passos(XR, y, 'ORDEM', [
    ('S2 na R05: caixa e eletroduto antes de fechar o drywall.', ''),
    ('S-Q4 e T-BW acompanham a face nova da R02, 50 mm para o quarto.', ''),
    ('T20 e pontos do banheiro antes da impermeabilização.', ''),
    ('T07 estava em parede que não existe mais: conferir e eliminar.', ''),
    ('Ensaios de continuidade, isolamento e DR; espelhos só depois da pintura.', '')], LR, 7.2)
F.nota(XR, y, 'Projeto sem ART.', 'Seções, disjuntores e DR precisam da validação do responsável técnico.', LR, 7.2, DEM)

# ============================================================ FO-04
F.nova('04', 'Iluminação', 'IL-R10 Executivo Final (26/12). O projeto FAS saiu', 'escala 1:50', 'compra pela lista IL-05', RP)
luz_ar(F)
y = esc(256, 'ESCOPO', [
    ['TR', 'Trilho Stella Eco preto, direto na laje: sala 16,16 m e Quarto 1 6,94 m', '23,10 m (26 m na lista)'],
    ['SP', 'Spot Stella Flow GU10 preto: 18 na sala e 6 no Quarto 1', '24 peças'],
    ['L1', 'GU10 dimerizável 3000K, facho aberto: 14 nos trilhos e 8 nos plafons', '22 lâmpadas'],
    ['L2', 'GU10 dimerizável 3000K, 36°: foco, cabeceira e claraboia', '10 lâmpadas'],
    ['PH e PC', 'Plafon preto de sobrepor 4 × GU10: hall e closet do Quarto 1', '2 peças'],
    ['Q2', 'Embutido redondo preto no Quarto 2, com GU10 4000K sem dimmer', '10 conjuntos'],
    ['PE-02', 'Pendentes existentes do jantar', '3 mantidos'],
    ['B', 'Embutidos e fitas do banheiro', '4 embutidos mantidos']])
y = F.passos(XR, y, 'ORDEM', [
    ('Medir com trena os pontos PE e EB.', 'Tolerância de 100 a 150 mm nas posições do desenho.'),
    ('Laje e paredes pintadas antes de fixar o trilho.', ''),
    ('Furar a laje sem atravessar. Nada é fixado no vidro da claraboia.', 'O trilho corre a 150 mm da borda e livra os 120 mm reservados para o fechamento de 2027/28.'),
    ('EB-08 recebe dois alimentadores: ligação da moldura e trilho da TV.', ''),
    ('Testar cada circuito com interruptor comum antes dos inteligentes.', ''),
    ('Conferir o furo do gesso antes de comprar os embutidos do Quarto 2.', '')], LR, 7.2)

# ============================================================ FO-05
F.nova('05', 'Ar-condicionado e exaustão', 'Posições da ELI-R03. Capacidades estimadas: o instalador dimensiona', 'escala 1:50', '', RP)
P = planta_(F, nomes=False, areas=False, cinza=True)
P.rect(CLARAB, st=AZUL, w=.6, dash=[3, 2]); P.t(6131, 6230, 'CLARABOIA · não furar', 7, 'B', AZUL, 'c')
for a in EL.AC:
    for u, v in zip(a['rota'], a['rota'][1:]): P.l(u, v, AZUL, 1.2)
for u, v in zip(EL.TRONCO_AC, EL.TRONCO_AC[1:]): P.l(u, v, AZUL, 1.8)
for D_ in (EL.DRENO_AC, EL.DRENO_Q4):
    for u, v in zip(D_, D_[1:]): P.l(u, v, VERDE, 1.1, [3, 2])
for a in EL.AC:
    P.rect(a['box'], fill='#d5edf7', st=AZUL, w=.8); x0, x1, y0, y1 = a['box']
    P.t((x0 + x1) / 2, (y0 + y1) / 2 - 40, a['id'], 6.6, 'B', AZUL, 'c', 90 if y1 - y0 > x1 - x0 else 0)
DUTO = [(3056, 3534), (1500, 3534), (1500, 100), (1500, -450)]
for u, v in zip(DUTO, DUTO[1:]): P.l(u, v, '#7a4fc2', 1.4, [4, 1.5])
P.circ(3056, 3534, 1.6, fill='#d5edf7', st=AZUL); P.t(3170, 3490, 'EX01', 6.6, 'B', AZUL)
P.circ(3710, 2658, .9, fill=VERDE, st=VERDE); P.t(3600, 2620, 'HB-09', 6, 'B', VERDE, 'r')
P.t(1900, -620, 'condensadora: local a aprovar com o condomínio', 6.4, 'R', CINZA)
for n, x, yy in [('QUARTO 2', 800, 4200), ('HALL', 2950, 5900), ('QUARTO 1', 5700, 1600), ('BANHEIRO', 2960, 4500), ('SALA DE TV', 5000, 4300), ('SALA DE ESTAR', 6120, 8750), ('CLOSET', 3150, 900)]: P.t(x, yy, n, 7, 'B', PRETO, 'c')
F.leg(25, 21, [('cx', '#d5edf7', 'Evaporadora e exaustor'), ('ln', AZUL, 'Linha frigorígena'), ('tr', VERDE, 'Dreno'), ('tr', '#7a4fc2', 'Duto Ø100 do EX01, rota indicativa')])
y = esc(256, 'ESCOPO', [
    ['AC-S', 'Evaporadora da sala, sobre a TV, a +2,22 m. Circuito C12, 220 V', '18.000 BTU/h'],
    ['AC-Q1', 'Evaporadora do Quarto 1, costas com o AC-S, a +2,18 m. C13, 220 V', '12.000 BTU/h'],
    ['AC-Q4', 'Evaporadora do Quarto 2, na parede do banheiro, a +2,08 m. C14, 220 V', '9.000 BTU/h'],
    ['CD', 'Condensadora: modelo e local, com aprovação do condomínio', 'a definir'],
    ['LF', 'Linhas pelo plenum do banheiro e forro do Quarto 2 até a verga da J06', 'medir em obra'],
    ['DR', 'Drenos: AC-S e AC-Q1 no HB-09, caimento de 1%; AC-Q4 na AT-B', '2 drenos'],
    ['EX01', 'Exaustor do banheiro, com temporizador', '≥ 100 m³/h a 50 Pa'],
    ['DU', 'Duto Ø100 do EX01 até a fachada da J06, separado do aquecedor', 'medir em obra']])
y = F.passos(XR, y, 'ORDEM', [
    ('Medir a cota do HB-09.', 'Acima de +2,10 m, o dreno vai para a AT-B ou usa minibomba.'),
    ('Aprovar com o condomínio a condensadora e as passagens na fachada.', ''),
    ('Passar linhas, dreno e duto antes de fechar os forros.', 'Plenum do banheiro: 290 mm.'),
    ('Instalar evaporadoras depois da pintura, com vácuo, carga e teste de estanqueidade.', '')], LR, 7.2)
F.nota(XR, y, 'Aquecedor a gás AT-A.', 'Tem ar de combustão e chaminé próprios: não interligar ao exaustor nem ao ar. Com o closet fechado, ele fica dentro do Quarto 2 e precisa da avaliação de instalador credenciado (NBR 13103).', LR, 7.2, DEM)

# ============================================================ FO-06
F.nova('06', 'Paredes novas e forro', 'Substitui a folha da cortina, que foi cancelada', 'planta 1:20', '', RP)
detalhe_paredes(F)
XX, LL = 238, 168
y = F.tab(XX, 256, 'ESCOPO', ID, [
    ['R02', 'Parede do fundo do box, 150 mm, com nicho 1170 × 469 × 118 mm', br(P_R02) + ' m² por face'],
    ['R05', 'Parede que fecha o closet, drywall acústico, 100 mm', br(P_R05) + ' m²'],
    ['R06', 'Complemento do vão da P02, 100 × 100 mm', '1 peça'],
    ['R03', 'Forro do banheiro a +2330, resistente à umidade, com alçapão', br(A['Banheiro']) + ' m²'],
    ['R01', 'Requadro do vão da P03', '0,90 × 2,10 m']], [16, 110, 42], sz=7.2)
y = F.passos(XX, y, 'ORDEM', [
    ('Conferir espessura, prumo e os 2560 mm internos do banheiro.', ''),
    ('R05: caixa e eletroduto do S2 antes da segunda placa; enchimento acústico.', 'Não deixar caixas dos dois lados costas com costas.'),
    ('R02: abrir o nicho de +1077 a +1546, alinhado às juntas do azulejo.', 'Restam 32 mm atrás do nicho. Confirmar com a Jota a fixação e a impermeabilização.'),
    ('Impermeabilizar a face do box inteira, com o nicho e o rodapé virado.', ''),
    ('Fechar o forro R03 só depois de linhas de ar, duto, dreno e água do chuveiro.', '')], LL, 7.2)
F.nota(XX, y, 'Claraboia.', 'A cortina CT01 foi cancelada. O fechamento elétrico fica para 2027/28, com 120 mm livres em volta do vidro.', LL, 7.2)

# ============================================================ FO-07
F.nova('07', 'Portas, vidro e revestimentos do banheiro', 'Medidas para orçamento. Medir o vão pronto antes de fabricar', 'escala 1:50', 'bancadas KC1 e KC2 canceladas', RP)
for x, a in zip((28, 66, 104, 148), [('P01', 1.0, 2.29, 'entrada, existente'), ('P02', .7, 2.10, 'banheiro'), ('P03', .9, 2.10, 'Quarto 1'), ('P04', 2.04, 2.40, 'Quarto 2, camarão')]):
    esq(F, x, 200, a[0], a[1], a[2], 0, a[3], AZUL if a[0] in ('P02', 'P04') else PRETO, 3 if a[0] == 'P04' else 1, '#f2f2f2')
F.circ(66 + 7, 200 + 31.5, 4, fill='#dcecf3', w=.5)          # visor Ø400 da P02
F.faixa((1, 3))
y = F.tab(25, 178, 'PORTAS', ['ID', 'Definição', 'Medida'], [
    ['P01', 'entrada, existente, sem alteração', '1,00 × 2,29 m'],
    ['P02', 'folha 694 × 2088 × 40 mm; visor Ø400 com vidro aramado; níquel escovado; Suvinil Estrela Intensa R671; dobradiças ao norte; guarnição de 70 mm na face do banheiro', 'vão 0,70 × 2,10 m'],
    ['P03', 'de abrir, para o quarto; dobradiça do lado do banheiro', 'vão 0,90 × 2,10 m'],
    ['P04', 'camarão de 3 folhas de ~0,68 m, serralheria preta e vidro aramado de 6 a 7 mm; trilho só no topo, preso na laje ou viga; ~105 kg', 'vão 2,04 m; altura a medir']], [14, 124, 42], sz=7.2)
F.nota(25, y, 'Altura da P04.', 'Os 2,40 m do desenho são representação. Medir a viga ou laje que recebe o trilho antes de encomendar.', 180, 7.2, DEM)
y = F.tab(XR, 256, 'VIDRO DO BOX', ID, [
    ['VB', 'Painel fixo do lado do chuveiro e folha de correr (EB-R02)', 'vão de ~1420 mm'],
    ['VB-h', 'Altura e ferragens', 'definir com a vidraçaria']], CQ, sz=7.2)
y = F.tab(XR, y, 'REVESTIMENTOS DO BANHEIRO', ID, [
    ['RV1', 'Paredes: Portobello Gouache Bleu Nuit 15,5 × 15,5, rejunte epóxi Cobalto de 2 mm, do piso ao forro (PG-R00)', '861 peças · 25 caixas de 35'],
    ['RV2', 'Bancada 1640 × 400, topo a +880, saia de 140: Portobello Gouache Nuage', 'paginação a fazer'],
    ['RV3', 'Piso: Eliane Silex Branco 90 × 90 natural', '2 caixas · 4,86 m²'],
    ['RV4', 'Espelho 1600 × 900, fixado sobre o azulejo', '1 peça']], CQ, sz=7.2)
F.passos(XR, y, 'ORDEM', [
    ('Impermeabilizar antes de revestir.', ''),
    ('Assentar primeiro a parede da bacia, entrando nos cantos (PG-R00).', ''),
    ('Medir vidro, espelho e P02 com o revestimento pronto.', ''),
    ('Folhas das portas e vidro só depois da pintura.', '')], LR, 7.2)

# ============================================================ FO-08
F.nova('08', 'Programação por fornecedor', 'Datas da agenda consultada em 26/12. Onde não há data, o quadro diz o que precisa estar pronto', '', 'a agenda vale sobre esta folha', RP)
tabT = lambda *a, **k: F.tab(25, *a, larg=380, **k)
y = tabT(256, 'COM DATA NA AGENDA', ['Fornecedor', 'Folha', 'Seg 28/12', 'Ter 29/12', 'Qua 30/12', 'Antes de entrar'], [
    ['Império Pinturas', 'FO-01', 'forração do piso; teto e concreto', 'pintura com as cores finais', 'pintura', 'R05 fechada e juntas tratadas'],
    ['Jota Revestimentos', 'FO-02, FO-07', 'acabamentos do banheiro', 'banheiro', 'banheiro', 'R02 medida, nicho aberto e impermeabilização pronta'],
    ['Gilmar Santos, encanador', 'FO-01', 'encanamento final de gás e água', '', '', 'pontos da antiga cozinha identificados'],
    ['Micael, ar-condicionado', 'FO-05', '', 'dois dutos de ar', '', 'cota do HB-09 medida'],
    ['Edison, eletricista', 'FO-03, FO-04', '', '', 'luminárias', 'S2 embutido na R05 e pontos PE e EB medidos'],
    ['Pedras (cozinha do UpFloor)', '—', 'entre 28/12 e 01/01, sem dia fechado', '', '', 'fora deste pavimento'],
    ['Limpeza', '—', 'proposta: sáb 02/01 e seg 04/01', '', '', 'equipe a definir']], [58, 32, 66, 58, 42, 124])
y = tabT(y, 'SEM DATA NA AGENDA', ['Fornecedor', 'Folha', 'O que precisa estar pronto antes', 'Decisão ou compra que libera'], [
    ['Aplicadora do monolítico', 'FO-02', 'contrapiso seco, R02 e R05 prontas', 'cor do Quarto 1 (ponto 4)'],
    ['Porcelanato do banheiro', 'FO-02', 'impermeabilização testada', 'compra do Silex Branco NA e nova paginação do piso'],
    ['Serralheria, porta P04', 'FO-07', 'viga ou laje do trilho verificada', 'altura final medida'],
    ['Marcenaria da porta P02', 'FO-07', 'vão revestido', 'sentido de abertura (ponto 3)'],
    ['Vidraçaria', 'FO-07', 'box revestido', 'lado da parede R02 (ponto 1) e altura do vidro'],
    ['Instalador de ar', 'FO-05', 'pintura concluída', 'modelo e local da condensadora'],
    ['Instalador de gás credenciado', 'FO-05', 'closet fechado', 'avaliação do aquecedor antes de usar o Quarto 2 para dormir']], [70, 32, 128, 150])
F.nota(25, y, 'Caminho crítico: o banheiro.', 'Hidráulica, linhas de ar, impermeabilização, revestimento, forro e, por último, vidro, louças e metais.', 250)
F.faixa((1, 2, 3, 4))
F.salvar(os.path.join(OUT, 'MaxHaus81_Caderno_Fornecedores_REV-Z_Final.dxf'))
