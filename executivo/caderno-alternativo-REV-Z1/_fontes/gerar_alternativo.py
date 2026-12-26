# -*- coding: utf-8 -*-
"""Caderno Alternativo · REV. Z1 · Executivo Final: 15 pranchas A3 em DXF, montadas e impressas no CADCraft.
Uso: python3 gerar_alternativo.py [pasta_saida]. Requer ezdxf e reportlab (só para medir texto)."""
import sys
from base import *
from desenhos import *
import eletrica_eli_r03 as EL
import iluminacao_il_r10 as IL

OUT = sys.argv[1] if len(sys.argv) > 1 else '..'
F = Folha('CA', 'Caderno Alternativo · REV. Z1 EXECUTIVO FINAL', 15, REVS)
tabE = lambda *a, **k: F.tab(25, *a, larg=180, **k)      # meia página, à esquerda
tabT = lambda *a, **k: F.tab(25, *a, larg=380, **k)      # página inteira
planta = lambda **k: planta_(F, **k)


# ============================================================ 01
F.nova('01', 'Planta baixa cotada — estado proposto', 'Folha de referência dimensional, com a passagem do closet fechada e a parede nova do banheiro em 15 cm.',
       'escala 1:50', 'pé-direito 2,62 m na laje · forro do banheiro 2,33 m', RP)
P = planta(); P.norte()
P.cota([0, 120, 2100, 2360, 3540, 7849], -350, ref=0)
P.cota([0, 7849], -750, ref=-350)
P.cota([0, 991, 2171, 3511, 4531, 5561, 7441, 7921, 9021, 9431], 8150, hor=False, ref=7849)
P.cota([0, 9431], 8550, hor=False, ref=8150)
P.cota([0, 5967], -350, hor=False, ref=0)
P.cota([5967, 6330, 7330, 7580], 380, hor=False, ref=653)
P.cota([4390, 4490, 7749, 7849], 9700, ref=9431)
P.tag(1350, 2600, 'R05', (2190, 1900)); P.tag(2850, 1660, 'R02 · 15 cm', (2850, 2200)); P.tag(4450, 3420, 'R06', (3740, 3434))
P.tag(1100, 5430, 'P04 camarão', (1100, 5075), AZUL)
F.leg(25, 21, [('cx', '#111111', 'Parede existente'), ('hac', NOVA, 'Parede nova'), ('cx', '#fff3a8', 'Aquecedor a gás AT-A'), ('cx', '#bdbdbd', 'Área técnica AT-B'), ('ln', AZUL, 'Porta camarão')])
y = F.tab(XR, 256, 'QUADRO DE AMBIENTES (faces do desenho)', ['Ambiente', 'Área m²', 'Perímetro m'],
          [[k, br(v), br(perim(AMB[k]), 1)] for k, v in A.items()] + [['Soma dos ambientes', br(TOT), '']], [100, 42, 42], dir_=(1, 2))
y = F.tab(XR, y, 'O QUE MUDOU DA REV. W PARA A REV. Z1', ['Item', 'REV. W', 'REV. Z1'], [
    ['Parede do closet (R05)', 'passagem aberta de 1,27 m para o quarto', 'fechada até a parede do banheiro, 1,37 m de parede nova'],
    ['Parede do fundo do box (R02)', '0,10 m', '0,15 m; cresceu para os dois lados, 25 mm em cada'],
    ['Cozinha e closet antigos', 'dois ambientes, com a parede R04 entre eles', 'um só ambiente, o Quarto 2; a R04 não é executada'],
    ['Entrada do Quarto 2', 'aberta para a sala', 'porta camarão P04, 3 folhas, rente ao pilar'],
    ['Porta do banheiro (P02)', 'vão de 0,80 × 2,15 m', 'vão de 0,70 × 2,10 m, para dentro, com complemento R06'],
    ['Forro do banheiro', '2,50 m', '2,33 m, pela planta base'],
    ['Cortina CT01 da sala', 'trilho em curva', 'retirada'],
    ['Iluminação', 'projeto FAS', 'IL-R10, trilhos pretos na laje'],
    ['Piso das áreas secas', 'opções A e B', 'monolítico cor Palha em tudo, menos no banheiro'],
], [46, 62, 76])
F.nota(XR, y, 'Como a parede de 15 cm foi posicionada.', 'Você informou a espessura. A posição é a do fundo do box, onde o executivo do banheiro já pedia pelo menos 15 cm por causa do nicho. '
       'Ela cresceu para os dois lados. O desenho adota 25 mm para cada um, o que deixa o banheiro com 1420 × 2535 mm acabados. Medir a divisão real em obra (ponto 1).', LR)

# ============================================================ 01B
F.nova('01B', 'Planta de cotas — faces internas, espessuras e vãos', 'Medidas face a face, com a parede de 15 cm e a passagem fechada.', 'escala 1:50', 'cotas em mm', RP)
P = planta(nomes=False)
for n, x, yy in [('SALA DE ESTAR', 6120, 8800), ('SALA DE TV', 6700, 5500), ('HALL', 2950, 5500), ('QUARTO 1', 6700, 1900), ('QUARTO 2', 1450, 3000), ('BANHEIRO', 3200, 4500), ('CLOSET', 3150, 700)]:
    P.t(x, yy, n, 7, 'B', PRETO, 'c')
P.cota([100, 2140, 2240, 3672, 3772, 7749], 3850)
P.cota([100, 2140, 2240, 7749], 480)
P.cota([4490, 7749], 8300)
P.cota([753, 1655, 4675, 7749], 6200)
P.cota([100, 5065, 5867], 900, hor=False)
P.cota([100, 2159, 2309, 4845, 5065, 6640, 7480], 2750, hor=False)
P.cota([100, 3056, 3156, 7480, 9331], 5400, hor=False)
P.cota([100, 910, 2284], 1880, hor=False)
P.cota([2159, 3384, 3484, 4184, 4845], 4600, hor=False, ref=3772)
P.cota([3772, 4002, 4902, 7749], 2300)
F.leg(25, 21, [('cx', '#111111', 'Parede existente'), ('hac', NOVA, 'Parede nova: R02 (15 cm), R05 (10 cm), R06 (10 cm)')])
y = F.tab(XR, 256, 'PAREDES NOVAS', ['Parede', 'Comprimento', 'Espessura', 'Altura', 'Onde'], [
    ['R02', '1,43 m', '0,15 m', '2,62 m', 'fundo do box, entre banheiro e closet do Quarto 1, com arremate de 2,5 cm na quina leste'],
    ['R05', '1,37 m', '0,10 m', '2,62 m', 'entre Quarto 2 e closet do Quarto 1; fecha o vão de 1,27 m e o trecho de 0,10 m até o banheiro'],
    ['R06', '0,10 m', '0,10 m', 'vão da porta', 'lado sul do vão da P02']], [18, 27, 23, 25, 91])
y = F.tab(XR, y, 'PORTAS E PASSAGENS', ['Porta', 'Vão', 'Abertura e posição'], [
    ['P01 · entrada', '1,00 × 2,29 m', 'existente'],
    ['P02 · banheiro', '0,70 × 2,10 m', 'abre para dentro, sentido horário, dobradiça no batente norte, do lado da bacia; batedor a ~85°'],
    ['P03 · Quarto 1', '0,90 × 2,10 m', 'abre para o quarto; a 0,23 m da parede do banheiro'],
    ['P04 · Quarto 2', '2,04 m', 'camarão, 3 folhas de ~0,68 m; recolhe a oeste, para o hall'],
    ['Escada', '3,02 × 0,84 m', '11 degraus, existente']], [36, 32, 116])
y = F.tab(XR, y, 'FACES INTERNAS', ['Ambiente', 'Medidas principais', 'Área m²'], [
    ['Quarto 1', '5,51 × 2,96 m no maior trecho; 2,06 m entre J05 e a parede R02', br(A['Quarto 1 com closet'])],
    ['Quarto 2', '2,04 × 4,97 m até a porta camarão', br(A['Quarto 2 / escritório'])],
    ['Banheiro', '1432 × 2536 mm entre paredes; 1420 × 2535 mm acabado', br(A['Banheiro'])],
    ['Sala de TV', '3,98 × 4,32 m', br(A['Sala de TV'])],
    ['Sala de estar', '3,26 × 1,85 m', br(A['Sala de estar'])],
    ['Hall e escada', '2,42 m do pilar do banheiro à parede norte', br(A['Hall e escada'])]], [36, 118, 30], dir_=(2,))
F.nota(XR, y, 'Espessura da R05.', '10 cm, confirmada em 26/12.', LR)

# ============================================================ 02
F.nova('02', 'Demolição e construção', 'O que sai, o que entra e o que foi cancelado em relação à REV. W.', 'escala 1:50', 'não registra o andamento', RP)
demolicao(F)
F.leg(25, 21, [('tr', DEM, 'Sai'), ('hac', NOVA, 'Parede nova'), ('tr', '#9e9e9e', 'Cancelado, não executar')])
y = F.tab(XR, 256, 'DEMOLIÇÃO E RETIRADA', ['ID', 'Serviço', 'Situação na REV. Z1'], [
    ['D01', 'Vão da P03 para 0,90 × 2,10 m', 'mantido'],
    ['D02 a D04', 'Banheiro: box, piso até a laje, revestimentos, louças', 'mantido'],
    ['D06', 'Pano de vidro do fundo do box', 'mantido; no lugar entra a R02'],
    ['D07', 'Forro', 'mantido; sai para a laje aparente'],
    ['D08', 'Pisos existentes', 'mantido'],
    ['D09 e D10', 'Paredes antigas entre cozinha e closet', 'mantido; abrem o Quarto 2']], [26, 88, 70])
y = F.tab(XR, y, 'CONSTRUÇÃO', ['ID', 'Serviço', 'Quantidade'], [
    ['R02', 'Parede do fundo do box, 0,15 m, com nicho', br(1.432 * 2.62) + ' m² por face'],
    ['R05', 'Parede que fecha o closet, 0,10 m, drywall acústico (Q4-R12)', br(1.374 * 2.62) + ' m² por face'],
    ['R06', 'Complemento do vão da P02', '0,10 m de largura'],
    ['R03', 'Forro do banheiro a 2,33 m, resistente à umidade', br(A['Banheiro']) + ' m²'],
    ['P04', 'Porta camarão do Quarto 2, em serralheria e vidro aramado', '1 conjunto de 3 folhas'],
    ['PP05 e PP06', 'Contrapiso nivelado em uma cota única', 'todo o pavimento']], [26, 100, 58])
y = F.tab(XR, y, 'CANCELADO EM RELAÇÃO À REV. W', ['Item', 'Motivo'], [
    ['R04 · parede cozinha/closet', 'os dois ambientes viraram o Quarto 2 (Q4-R12)'],
    ['KC1, KC2 e coifa CF01', 'a cozinha deste pavimento foi desativada; os pontos ficam isolados'],
    ['CT01 · trilho da cortina', 'retirado em 02/12'],
    ['M01 · remontagem do closet', 'fora do caderno: marcenaria só entra com pedido seu']], [62, 122])
F.nota(XR, y, 'Não mexer.', 'Pilar de concreto na face norte do banheiro e prumadas da AT-B.', LR, cor=DEM)

# ============================================================ 03
F.nova('03', 'Piso', 'Monolítico na cor Palha em todo o andar, menos no banheiro.', 'escala 1:50', 'banheiro em porcelanato', RP)
piso(F)
lin = A['Sala de estar'] + A['Sala de TV'] + A['Hall e escada'] + A['Quarto 2 / escritório']
y = F.tab(XR, 256, 'QUADRO DE ÁREAS', ['Sistema', 'Onde', 'Área m²'], [
    ['Monolítico cor Palha', 'sala de estar, sala de TV, hall, Quarto 2 e Quarto 1 com closet', br(lin + A['Quarto 1 com closet'])],
    ['Eliane Silex Branco 90 × 90', 'banheiro, box incluído, sem descontar a AT-B', br(A['Banheiro'])],
    ['Total', '', br(TOT)]], [58, 96, 30], dir_=(2,))
y = F.nota(XR, y, 'Uma cor só.', 'Palha, decisão de 26/12. Substitui o Linho de 02/12 e resolve o Quarto 1. Aprovar uma amostra física com a aplicadora antes da compra. As áreas são líquidas entre paredes, sem descontar a AT-A nem a projeção da escada, e sem perda.', LR)
y = F.nota(XR, y, 'Banheiro.', 'Eliane Silex Branco 90 × 90, escolhido em 25/12 no lugar do Confete WH. Comprar o acabamento natural (NA, cód. 8069174), indicado para área molhada; o polido não serve para o box. A paginação nova está na prancha 10.', LR)
y = F.nota(XR, y, 'Junto das paredes novas.', 'R02 e R05 precisam estar prontas antes do monolítico, para o piso encostar nelas sem recorte. Na porta camarão o piso segue contínuo; o trilho é superior.', LR)
F.nota(XR, y, 'O que caiu.', 'Opção B, com porcelanato no banheiro, cozinha e closet, e a transição em curva de raio 0,70 m no hall.', LR)

# ============================================================ 04
F.nova('04', 'Paredes novas — detalhe', 'Ampliação do encontro entre a parede de 15 cm do banheiro e a parede que fecha o closet.', 'planta 1:20 · corte 1:20', 'desenho atualizado na REV. Z1', RP)
detalhe_paredes(F)
XX, LL = 238, 168
y = F.tab(XX, 256, 'POSIÇÃO DAS PAREDES (mm)', ['Parede', 'x', 'y', 'Espessura'], [
    ['R02 · banheiro', '2240 a 3672', '2159 a 2309', '150'], ['Arremate da R02', '3672 a 3772', '2159 a 2184', '25 de avanço'],
    ['R05 · closet', '2140 a 2240', '910 a 2284', '100']], [48, 40, 40, 40])
y = F.nota(XX, y, 'A R02 cresceu para os dois lados.', 'O desenho divide os 50 mm a mais em 25 + 25. O banheiro passa de 2560 para 2535 mm acabados e o box de 920 para 895 mm, com o vidro no mesmo lugar. Se a divisão medida for outra, essas duas medidas mudam junto.', LL)
y = F.nota(XX, y, 'O nicho agora cabe.', 'O nicho tem 11,8 cm de fundo e não cabia nos 10 cm da REV. W. Com 15 cm restam 3,2 cm atrás dele; o desenho do nicho não mudou. Confirmar com a Jota se esse fundo basta para fixação e impermeabilização.', LL)
y = F.nota(XX, y, 'Altura do nicho.', 'De +1077 a +1546 mm, alinhado às juntas do azulejo (PG-R00). Esta medida substitui os 400 mm de altura do EB-R02.', LL)
y = F.nota(XX, y, 'O que mede menos no quarto.', 'O trecho do closet entre a J05 e a R02 passa de 2,08 para 2,06 m.', LL)
y = F.nota(XX, y, 'Pontos elétricos nas paredes novas.', 'R05: comando S2 do Quarto 2 (y 1780, h 1,10 m), na face oeste. R02: tomada T-BW e comando S-Q4 na face do quarto, que avançam 2,5 cm com a parede.', LL)
F.tab(XX, y, 'MEDIR EM OBRA', ['Medida', 'Desenho', 'Medido'], [
    ['Espessura da R02 pronta', '0,15 m', ''], ['Banheiro, do fundo do box à parede norte', '2,535 m', ''],
    ['Closet, da parede da J05 à R02', '2,06 m', ''], ['Espessura da R05', '0,10 m', ''], ['Comprimento da R05', '1,37 m', '']], [92, 36, 40])

# ============================================================ 05
F.nova('05', 'Teto: laje aparente, iluminação e ar-condicionado', 'Iluminação pela IL-R10 (26/12) e evaporadoras pela ELI-R03. O projeto FAS e a cortina CT01 saíram.', 'escala 1:50', 'forro só no banheiro, a 2,33 m, e no Quarto 2', RP)
luz_ar(F)
m = IL.metros(); PC_Y = [p[2][1] for p in IL.PLAFONS_R9 if p[0] == 'PC'][0]
y = F.tab(XR, 256, 'ILUMINAÇÃO IL-R10', ['Circuito', 'Luminárias', 'Trilho', 'Alimentação'], [
    ['Sala, principal', '10 spots abertos + 2 para a claraboia', br((m['moldura'] + m['ligacao']) / 1000) + ' m', 'EB-08'],
    ['Sala, foco', '4 spots ao norte + 2 no painel da TV', br((m['norte'] + m['sul']) / 1000) + ' m', 'PE-01 e EB-08'],
    ['Quarto 1, quadrado', '4 spots abertos', br(m['quarto_3lados'] / 1000) + ' m', 'PE-06'],
    ['Quarto 1, cabeceira', '2 spots de foco', br(m['cabeceira'] / 1000) + ' m', 'PE-06'],
    ['Hall (PH)', 'plafon com 4 GU10', '', 'PE-04'], ['Closet do Quarto 1 (PC)', 'plafon com 4 GU10', '', 'PE-05'],
    ['Jantar', '3 pendentes existentes', '', 'PE-02'], ['Quarto 2', '10 embutidos redondos, sem dimmer', '', 'existente'],
    ['Banheiro', '4 embutidos, sem dimmer, e fitas do espelho', '', 'EB-04 e EB-05']], [44, 74, 24, 42])
y = F.tab(XR, y, 'AR-CONDICIONADO ELI-R03 (capacidades estimadas)', ['ID', 'BTU/h', 'Posição', 'Altura m'], [
    [a['id'], a['btu'], {'AC-S': 'divisória com o quarto, lado da sala, sobre a TV', 'AC-Q1': 'mesma divisória, lado do Quarto 1, costas com o AC-S', 'AC-Q4': 'parede do banheiro, lado do Quarto 2'}[a['id']],
     '%s a %s' % (br(a['h'][0] / 1000), br(a['h'][1] / 1000))] for a in EL.AC], [20, 24, 106, 34])
y = F.nota(XR, y, 'Claraboia.', 'Vidro de 1,92 × 3,00 m sob a piscina. Nenhuma fixação no vidro; o trilho corre na laje, a 15 cm da borda.', LR)
F.nota(XR, y, 'A posição das paredes novas não muda a luz.', 'O plafon do closet (PE-05) fica a ' + br((2159 - PC_Y) / 1000) + ' m da R02 e a 0,68 m da R05.', LR)

# ============================================================ 06
F.nova('06', 'Tomadas, comandos e quadro', 'Pontos da ELI-R03 (02/12) sobre a planta com as paredes novas.', 'escala 1:50', 'pontos da planta base com tolerância de 10 cm', RP)
eletrica(F)
y = F.tab(XR, 256, 'COMANDOS', ['ID', 'Onde', 'O que aciona'], [
    ['S-H1', 'hall, junto à P01, +1,10', 'sala principal, foco, pendentes e hall (IL-R10)'],
    ['S-Q1', 'Quarto 1, junto à P03, +1,10', 'quadrado do quarto (liga e desliga) e plafon do closet'],
    ['S-Q2', 'Quarto 1, cabeceira, +0,75', 'dimmer do quadrado e da cabeceira; caixa a definir na obra'],
    ['S-Q4', 'closet, face nova da R02, +1,10', 'existente; pode virar a caixa da cabeceira (IL-07)'],
    ['S1', 'Quarto 2, pilar junto à P04, +1,10', 'embutidos do Quarto 2'], ['S2', 'Quarto 2, parede R05, +1,10', 'embutidos do lado da J06, em paralelo'],
    ['S-B', 'banheiro, parede da porta, +1,10', 'embutidos e exaustor'], ['S-B2', 'banheiro, sob o espelho', 'fitas do espelho'],
    ['SP-12 a SP-5', 'montantes das janelas, +1,10', 'persianas J01 a J05']], [26, 72, 86])
y = F.tab(XR, y, 'CIRCUITOS', ['Circuito', 'Uso', 'V'], [
    ['C01 a C03', 'iluminação: social, Quarto 1 com banheiro, Quarto 2', '127'], ['C04 a C08', 'tomadas: estar, TV e hall, Quarto 1, Quarto 2, banheiro', '127'],
    ['C09 a C11', 'toalheiro T20, rack técnico na sala de TV, aquecedor AT-A', '127'], ['C12 a C14', 'ar: AC-S, AC-Q1 e AC-Q4', '220']], [30, 134, 20])
y = F.nota(XR, y, 'O que as paredes novas mudam.', 'S-Q4 e T-BW ficam na R02 e avançam 2,5 cm para o quarto. S2 fica na R05, que precisa receber caixa e eletroduto antes de fechar. A T07 estava no antigo closet, sem parede hoje: conferir e eliminar.', LR)
y = F.nota(XR, y, 'Atrás da porta camarão.', 'BT-3, BT-4 e BT-5 ficam cobertas pelas folhas recolhidas e saem de uso, com tampa cega.', LR)
F.nota(XR, y, 'Duas revisões ainda diferentes.', 'A ELI-R03 é de 02/12 e a IL-R10 é de 26/12. Onde divergem, os comandos de luz desta folha seguem a IL-R10, e as arandelas da cabeceira ficaram de fora porque ela não as traz.', LR)

# ============================================================ 07
F.nova('07', 'Quadro de esquadrias e portas', 'Todas na mesma escala. Larguras das janelas pelo levantamento; alturas informadas por você.', 'escala 1:50', 'seis janelas · quatro portas', RP)
amb = {'J01': 'sala de estar', 'J02': 'sala de TV', 'J03': 'sala de TV', 'J04': 'Quarto 1', 'J05': 'closet do Quarto 1', 'J06': 'Quarto 2'}
for i, j in enumerate(JANELAS):
    esq(F, 28 + (i % 3) * 64, 198 - (i // 3) * 74, j[0], j[6], j[7], 2.25 - j[7], amb[j[0]], folhas=2)
for x, a in zip((28, 66, 104, 148), [('P01', 1.0, 2.29, 'entrada, existente'), ('P02', .7, 2.10, 'banheiro'), ('P03', .9, 2.10, 'Quarto 1'), ('P04', 2.04, 2.40, 'Quarto 2, camarão')]):
    esq(F, x, 46, a[0], a[1], a[2], 0, a[3], AZUL if a[0] in ('P02', 'P04') else PRETO, 3 if a[0] == 'P04' else 1, '#f2f2f2')
y = F.tab(XR, 256, 'PORTAS', ['ID', 'Vão (m)', 'Definição', 'Situação'], [
    ['P01', '1,00 × 2,29', 'entrada', 'existente'],
    ['P02', '0,70 × 2,10', 'folha 694 × 2088 × 40 mm, visor redondo Ø 400 com vidro aramado, níquel escovado, Suvinil Estrela Intensa R671; abre para dentro', 'mudou: era 0,80 × 2,15'],
    ['P03', '0,90 × 2,10', 'de abrir, para o quarto', 'igual à REV. W'],
    ['P04', '2,04 de vão', 'camarão de 3 folhas de ~0,68 m, serralheria preta e vidro aramado, trilho superior', 'nova']], [16, 28, 94, 46])
y = F.tab(XR, y, 'JANELAS', ['ID', 'Largura × altura', 'Ambiente', 'Persiana'], [
    [j[0], '%s × %s m' % (br(j[6]), br(j[7])), amb[j[0]], 'motor opcional' if j[0] == 'J06' else 'motor 127 V'] for j in JANELAS], [22, 50, 66, 46])
y = F.nota(XR, y, 'Altura da P04.', 'Os 2,40 m do desenho são representação: o Q4-R12 não fixa a altura e deixa em aberto a viga ou laje que recebe o trilho superior. Medir antes de encomendar.', LR)
y = F.nota(XR, y, 'P02 abre para dentro.', 'Vale o giro da P02 R06: sentido horário, dobradiças no batente norte. A folha encosta na bacia perto de 89°, por isso leva batedor a ~85°, sem furar a impermeabilização. Puxador nas duas faces.', LR)
F.nota(XR, y, 'Larguras.', 'As cotas da planta usam o levantamento ao centímetro: J02 1,88, J03 1,02, J04 e J05 1,18, J06 1,98 m. Conferir no vão antes de fabricar persianas.', LR)

# ============================================================ 08
F.nova('08', 'Banheiro: planta detalhada', 'Layout do executivo EB-R02 com a parede de 15 cm no fundo do box.', '1420 × 2535 mm acabado', 'planta 1:20 · forro a 2,33 m', RP)
banheiro(F)
XX, LL = 206, 200
y = F.tab(XX, 256, 'O QUE VALE NA REV. Z1', ['Item', 'Definição', 'Fonte'], [
    ['Parede do fundo do box (R02)', '15 cm, no lugar do vidro D06; 25 mm para cada lado', 'suas mensagens de 26/12'],
    ['Forro (R03)', '2,33 m, resistente à umidade', 'planta base, 01/12'], ['Porta P02', '0,70 × 2,10 m, para dentro, batedor a ~85°', '26/12 e P02 R06'],
    ['Box', '895 mm; vidro fixo + correr, no mesmo lugar', 'EB-R02'], ['Ralo do box', 'linear, encostado na AT-B; restam 891 mm, ver ponto 2', 'PG-R00'],
    ['Bancada', '1,64 × 0,40 m, topo a 0,88 m, revestida em Gouache Nuage', 'decisão de 24/12'],
    ['Espelho', '1,60 × 0,90 m, sobre o azulejo', 'EB-R02 e PG-R00'], ['Exaustor EX01', 'no forro, comando no S-B', 'ELI-R03'],
    ['Toalheiro T20', 'ponto novo a +0,60 m, atrás da bacia, com DR', 'ELI-R03']], [54, 100, 46])
y = F.tab(XX, y, 'MEDIDAS POR FORA, FACE LESTE', ['Trecho, de sul para norte', 'REV. W', 'REV. Z1'], [
    ['Parede até o vão da P02', '1,20 m', '1,23 m, mais 0,10 m do complemento R06'], ['Vão da P02', '0,80 m', '0,70 m'],
    ['Parede ao norte do vão', '0,88 m', '0,88 m'], ['Total', '2,88 m', '2,91 m']], [70, 40, 90])
y = F.nota(XX, y, 'Impermeabilização.', 'A R02 é parede de box: impermeabilizar com rodapé virado, incluindo o fundo, a base e as laterais do nicho, antes do revestimento.', LL)
y = F.nota(XX, y, 'Ralo de 900 mm.', 'Com 25 mm a menos no box, sobram 891 mm entre a parede e o vidro. A peça de 900 não entra. Medir o vão pronto e comprar um ralo menor ou cortável, ou deslocar o vidro.', LL, cor=DEM)
F.nota(XX, y, 'Detalhamento.', 'Hidráulica e elevações continuam no EB-R02; azulejo na PG-R00, com os ajustes da prancha 10.', LL)

# ============================================================ 09
F.nova('09', 'Base de medição', 'Áreas recalculadas com as paredes novas, pelas faces do desenho.', br(TOT) + ' m² entre paredes', 'sem perda', RP)
y = tabE( 256, 'AMBIENTES', ['Ambiente', 'Piso m²', 'Perímetro m', 'Altura m', 'Parede bruta m²'], [
    [k, br(v), br(perim(AMB[k])), '2,33' if k == 'Banheiro' else '2,62', br(perim(AMB[k]) * (2.33 if k == 'Banheiro' else 2.62), 1)] for k, v in A.items()], [60, 30, 34, 28, 38], dir_=(1, 2, 3, 4))
y = F.nota(25, y, 'Como ler.', 'O perímetro inclui os limites abertos entre sala de estar, sala de TV e hall, e a parede bruta não desconta portas nem janelas. Para comprar tinta, desconte os vãos e os lados abertos.', 180)
y = tabE( y, 'PAREDES NOVAS', ['Parede', 'Área por face m²', 'Volume m³', 'Acabamento'], [
    ['R02', br(1.432 * 2.62), br(1.432 * 2.62 * .15, 3), 'banheiro: Gouache Bleu Nuit; quarto: pintura'],
    ['R05', br(1.374 * 2.62), br(1.374 * 2.62 * .1, 3), 'pintura nas duas faces; a do closet tem 3,27 m² livres']], [30, 40, 34, 86], dir_=(1, 2))
F.nota(25, y, 'Pintura.', 'As duas paredes somam %s m² de pintura nova: a face da R02 no quarto com o arremate, a face da R05 no Quarto 2 e o trecho dela livre no closet, já sem o encontro com a R02. Conferir com a Império se estão no escopo combinado.' % br((1.432 + .1 + 1.374 + 1.249) * 2.62), 180)
y = F.tab(216, 256, 'COMPARAÇÃO COM A REV. W', ['Área', 'REV. W m²', 'REV. Z1 m²', 'Motivo'], [
    ['Cozinha + closet antigos', '14,20', '%s + hall' % br(A['Quarto 2 / escritório']), 'o Quarto 2 vai até a P04; o resto da cozinha virou hall'],
    ['Quarto 1', '15,07', br(A['Quarto 1 com closet']), 'a R02 tira 0,04 m²; o restante é a leitura pelas faces'],
    ['Banheiro', '3,64', br(A['Banheiro']), 'a R02 tira 0,04 m²; acabado 3,60'],
    ['Pavimento', '60,14', br(TOT), 'soma pelas faces do desenho, não pelo scan']], [46, 26, 34, 84])
y = F.tab(216, y, 'DECISÕES EM VIGOR', ['Assunto', 'Decisão', 'Data'], [
    ['Parede do banheiro', '15 cm, para os dois lados', '26/12'], ['Parede do closet', 'fechada, 10 cm', '26/12'],
    ['Porta do banheiro', 'abre para dentro', '26/12'], ['Piso das áreas secas', 'monolítico cor Palha', '26/12'], ['Iluminação', 'IL-R10', '26/12'],
    ['Bancada do banheiro', 'Gouache Nuage', '24/12'], ['Piso do banheiro', 'Eliane Silex Branco 90 × 90', '25/12'],
    ['Automação', 'Matter e Apple Home, sem Crestron', '07/12'], ['Porta do Quarto 2', 'camarão, rente ao pilar', '02/12'],
    ['Cortina CT01', 'retirada', '02/12'],
    ['Ar-condicionado', 'três evaporadoras da ELI-R03', '02/12'], ['Pé-direito', '2,62 m; banheiro 2,33 m', '01/12'],
    ['Cozinha deste pavimento', 'desativada, vira Quarto 2', '01/12']], [66, 98, 26])

# ============================================================ 10
F.nova('10', 'Banheiro: louças, metais e revestimentos', 'Resumo das escolhas em vigor. Quantidades de compra na lista do banheiro e na PG-R00.', 'forro a 2,33 m', 'escala 1:20', RP)
F.faixa((1, 2))
y = tabE( 256, 'ACABAMENTOS', ['Onde', 'Definição', 'Situação'], [
    ['Paredes', 'Portobello Gouache Bleu Nuit 15,5 × 15,5 cm, rejunte epóxi Cobalto de 2 mm', 'definido'],
    ['Bancada', 'Portobello Gouache Nuage (não mais Linho monolítico)', 'definido em 24/12'],
    ['Piso', 'Eliane Silex Branco 90 × 90 natural (NA, 8069174), 2 caixas de 2,43 m²', 'escolhido em 25/12, comprar'],
    ['Metais', 'níquel escovado', 'definido'], ['Prateleira', 'Tauari', 'definido'],
    ['Porta P02', 'Suvinil Estrela Intensa R671, acetinado', 'definido'], ['Forro', '2,33 m', 'definido']], [34, 116, 40])
y = tabE( y, 'LOUÇAS E EQUIPAMENTOS', ['Item', 'Nota'], [
    ['Bacia', 'modelo a definir; confere água a +0,20 m e esgoto existente'], ['Chuveiro', 'de teto, ponto novo; monocomando na face da AT-B'],
    ['Ralo do box', 'linear, encostado na AT-B; 900 mm não entra, restam 891'], ['Nicho', '1,17 m de largura × 11,8 cm de fundo, na parede R02'], ['Toalheiro', '127 V, circuito próprio com DR']], [34, 156])
y = F.tab(216, 256, 'O QUE A PAREDE DE 15 CM MUDA NOS REVESTIMENTOS', ['Parte', 'Efeito'], [
    ['Parede da porta (P4)', 'a última peça cai de 110 para 85 mm. Proposta: 90 e 89 mm nas duas pontas'], ['Face da AT-B no box (P2)', 'a última peça cai de 135 para 110 mm, dentro da regra de 93'],
    ['Demais paredes', 'sem mudança'], ['Nicho', 'mesmo desenho: 1170 × 469 × 118 mm, de +1077 a +1546'],
    ['Quantidade de compra', 'sem mudança'], ['Face do quarto', 'pintura; 2,5 cm mais perto da J05']], [54, 136])
y = F.nota(216, y, 'Paginação.', 'A PG-R00 vale para as paredes, com os ajustes acima. A do piso está nesta prancha e substitui a PG-04. Falta a da bancada em Nuage.', 190)
F.nota(216, y, 'Documentos que ainda mostram a versão anterior.', 'EB-R02, PG-R00 e a lista de compras citam Linho e Confete. Para bancada e piso, vale esta folha.', 190)

piso_banheiro(F, 40, 26)
F.tab(128, 152, 'PEÇAS DO PISO', ['Peça', 'Medida mm', 'Placa'], [
    ['1', '900 × 888', 'A'], ['2', '174 × 888', 'D'], ['3', '900 × 900', 'B, inteira'], ['4', '518 × 900', 'D'], ['5', '900 × 740', 'C'], ['6', '518 × 740', 'E'],
    ['Soleira', '700 × 100', 'sobra da C'], ['Filete', '250 × 13', 'sobra da E']], [18, 26, 30], sz=7.2)
F.nota(128, 82, 'Compra.', '5 placas usadas e 1 de reserva: 6 placas, 4,86 m². Conferir quantas vêm por caixa.', 76, 7.2)
F.nota(128, 62, 'Execução.', 'Junta de 2 mm no desenho; seguir o mínimo do fabricante. Junta alinhada ao vidro. O box cai em um plano só para o ralo, sem corte diagonal. Medir antes de cortar.', 76, 7.2)

# ============================================================ 11
F.nova('11', 'Ar-condicionado e exaustão', 'Resumo da ELI-R03. As capacidades são estimativas; o instalador dimensiona.', '3 evaporadoras · 1 exaustor', 'substitui AC01, AC02 e a coifa CF01', RP)
y = tabE( 256, 'EVAPORADORAS', ['ID', 'Ambiente', 'BTU/h', 'Circuito', 'Dreno'], [
    ['AC-S', 'sala de TV, sala de estar e hall', '18.000', 'C12 · 220 V', 'pela divisória até o HB-09'], ['AC-Q1', 'Quarto 1', '12.000', 'C13 · 220 V', 'junto com o AC-S'],
    ['AC-Q4', 'Quarto 2', '9.000', 'C14 · 220 V', 'pela parede até a AT-B']], [18, 58, 24, 32, 58])
y = F.nota(25, y, 'Linhas.', 'As três seguem pelo plenum do banheiro e pelo forro do Quarto 2 até a verga da J06. O local da condensadora depende do condomínio.', 180)
y = F.nota(25, y, 'Dreno do AC-S e do AC-Q1.', 'São cerca de 3 m com caimento de 1%. Medir a cota do HB-09: acima de +2,10 m, o dreno vai para a AT-B ou precisa de bomba.', 180)
F.nota(25, y, 'Dutos em obra.', 'O Micael está agendado para 29/12 para resolver os dois dutos de ar.', 180)
v = 1.42 * 2.535 * 2.33                  # mesma base da REV. W: área acabada
y = F.tab(216, 256, 'EXAUSTÃO DO BANHEIRO', ['Dado', 'REV. W', 'REV. Z1'], [
    ['Altura do forro', '2,50 m', '2,33 m'], ['Volume', '9,10 m³', br(v) + ' m³'], ['Vazão para 10 trocas por hora', '91,0 m³/h', br(v * 10, 1) + ' m³/h'], ['Exaustor EX01 (EB-R02)', '', '≥ 100 m³/h a 50 Pa, Ø100']], [80, 50, 60], dir_=(1, 2))
y = F.nota(216, y, 'Coifa.', 'A CF01 saiu com a cozinha deste pavimento. O furo que ela pediria acima da J06 deixa de ser necessário para a coifa.', 190)
y = F.nota(216, y, 'Aquecedor a gás AT-A.', 'Fica dentro do Quarto 2. Situação informada como resolvida pelo cliente em 26/12. Não interligar ao exaustor nem ao ar.', 190)

# ============================================================ 12
F.nova('12', 'Medidas e conferências em obra', 'O que ainda impede usar o caderno sem conferência, por ordem de urgência.', 'nenhuma decisão pendente · 9 conferências em obra', '', RP)
F.faixa((1, 2))
y = tabT( 256, 'MEDIR PRIMEIRO', ['Nº', 'Assunto', 'Como está desenhado', 'O que muda'], [
    ['1', 'Divisão dos 50 mm a mais da parede de 15 cm', '25 mm para o banheiro, 25 mm para o Quarto 1', 'comprimento do banheiro (2535), do box (895) e os cortes junto à R02'],
    ['2', 'Vão do ralo linear, da parede ao vidro', '891 mm', 'a peça de 900 não entra: ralo menor ou cortável, ou vidro deslocado']], [10, 84, 108, 190])
y = tabT( y, 'CONFERIR EM OBRA', ['Nº', 'Assunto', 'Responsável sugerido', 'Quando'], [
    ['3', 'Fundo do nicho: restam 32 mm de parede atrás dele', 'Jota Revestimentos', 'antes do revestimento'],
    ['4', 'Caixa e eletroduto do S2 dentro da R05; S-Q4 e T-BW na face nova da R02', 'Edison, eletricista', 'antes de fechar e pintar'],
    ['5', 'Viga ou laje que recebe o trilho da porta camarão', 'serralheria', 'antes de encomendar'],
    ['6', 'Isolamento dos pontos de gás, água e esgoto da antiga cozinha', 'Gilmar, encanador', 'na etapa do encanamento'],
    ['7', 'Cota do dreno HB-09 e local da condensadora', 'Micael, ar-condicionado', 'na etapa dos dutos'],
    ['8', 'Pontos da laje PE e EB, com tolerância de 10 a 15 cm', 'Edison, eletricista', 'antes dos trilhos'],
    ['9', 'Comandos da IL-R10 sobre a ELI-R03, inclusive S-Q4 e arandelas', 'projeto', 'antes das luminárias']], [10, 190, 82, 110])
y = tabT( y, 'RESOLVIDO DESDE A REV. W', ['Assunto', 'Como ficou'], [
    ['Entrada do closet pelo vão do quarto', 'encerrado: a passagem foi fechada e o closet passa a ser o trecho do Quarto 1 ao sul do banheiro'],
    ['Nicho maior que a parede do box', 'a parede de 15 cm comporta o nicho; altura fechada em +1077 a +1546 (PG-R00)'],
    ['Piso do banheiro', 'escolhido em 25/12: Eliane Silex Branco 90 × 90; paginação na prancha 10; falta comprar'],
    ['Porta P02', 'abre para dentro, sentido horário (26/12); vale a R06, com batedor a ~85°'], ['Parede do closet', '10 cm, confirmada em 26/12'], ['Cor do monolítico', 'Palha em todo o andar, menos no banheiro (26/12)'], ['Aquecedor a gás', 'informado como resolvido em 26/12'], ['Descarte da coifa', 'encerrado: não há mais cozinha neste pavimento'],
    ['Porcelanato e monolítico rentes', 'encerrado: porcelanato fora dos ambientes secos'], ['Linha da cortina CT01', 'encerrado: cortina retirada']], [110, 282])

# ============================================================ 13
F.nova('13', 'Quarto 2 — planta e porta camarão', 'Antiga cozinha mais o antigo closet, agora fechado para o Quarto 1.', 'escala 1:30', 'substitui a folha do quarto adaptável', RP)
quarto2(F)
XX, LL = 150, 256
y = F.tab(XX, 256, 'DEFINIÇÕES', ['Item', 'Definição', 'Fonte'], [
    ['Ambiente', 'um só, 2,04 × 4,97 m, da J06 até a porta camarão', 'Q4-R12'], ['Parede para o Quarto 1 (R05)', 'fechada, 1,37 m de parede nova, em drywall acústico', 'Q4-R12 e sua mensagem de 26/12'],
    ['Porta do hall (P04)', 'rente ao pilar (y 5065); recolhe junto à parede oeste e ocupa o hall até y 5745', 'Q4-R12'],
    ['Piso', 'monolítico cor Palha, contínuo com o hall', 'decisão de 26/12'], ['Luz', '10 embutidos redondos existentes, liga e desliga em S1 e S2', 'IL-R10'],
    ['Ar', 'AC-Q4 na parede do banheiro, a +2,08 m', 'ELI-R03'], ['Pontos da antiga cozinha', 'água, esgoto e gás isolados', 'Q4-R12']], [62, 140, 54])
y = F.nota(XX, y, 'Aquecedor a gás.', 'Fica na posição da planta base, dentro do ambiente. Situação informada como resolvida em 26/12.', LL)
y = F.nota(XX, y, 'Isolamento acústico.', 'A R05 separa dois quartos. O Q4-R12 pede drywall acústico; a caixa do S2 e as tomadas dos dois lados não devem ficar costas com costas.', LL)
y = F.nota(XX, y, 'Sem marcenaria.', 'Bancada, nichos e sofá-cama do caderno Q4-R12 não aparecem aqui. Marcenaria só entra com pedido seu.', LL)
F.nota(XX, y, 'O quarto adaptável da REV. W.', 'Dependia da cortina CT01, retirada em 02/12. A folha saiu do caderno. A claraboia continua na prancha 05, sem fixação no vidro.', LL)

# ============================================================ 14
F.nova('14', 'Programação da obra', 'Etapas da sua agenda, consultada em 26/12, com o que as paredes novas exigem em cada uma.', '28/12 a 04/01', 'a agenda vale sobre esta folha', RP)
y = tabT( 256, 'AGENDA', ['Data', 'Equipe', 'Etapa', 'Conferir por causa da REV. Z1'], [
    ['Seg 28/12', 'Império, Jota, Gilmar', 'forração do piso; encanamento final de gás e água; tratamento do teto e do concreto; acabamentos do banheiro', 'medir a R02 e o banheiro antes do revestimento; isolar os pontos da antiga cozinha'],
    ['Ter 29/12', 'Jota, Império, Micael', 'banheiro; pintura com as cores finais; dois dutos de ar', 'caixa do S2 embutida na R05 antes da pintura; cota do dreno HB-09'],
    ['Qua 30/12', 'Jota, Império, Edison', 'banheiro; luminárias; pintura', 'S-Q4 e T-BW na face nova da R02; pontos PE e EB medidos'],
    ['28/12 a 01/01', 'a confirmar', 'pedras da cozinha do UpFloor, sem dia fechado', 'fora deste pavimento'],
    ['Sáb 02/01', 'a definir', 'limpeza, dia 1', ''], ['Seg 04/01', 'a definir', 'limpeza, dia 2', '']], [36, 64, 152, 140])
y = tabT( y, 'ORDEM NAS PAREDES NOVAS', ['Passo', 'R02 · banheiro, 15 cm', 'R05 · closet, 10 cm'], [
    ['1', 'conferir espessura, prumo e medida interna de 2,535 m', 'conferir espessura e alinhamento com a parede existente'],
    ['2', 'abrir o nicho e passar os pontos do lado do quarto', 'embutir caixa e eletroduto do S2'],
    ['3', 'impermeabilizar box e nicho', 'fechar com enchimento acústico'],
    ['4', 'revestir a face do box', 'tratar juntas'], ['5', 'pintar a face do quarto', 'pintar as duas faces']], [24, 184, 184])
F.nota(25, y, 'Sem data na agenda.', 'Piso monolítico, porta P02, porta camarão P04 e instalação das evaporadoras. A planilha antiga do cronograma previa o monolítico para 29/12, mas a agenda atual não o traz.', 380)
F.salvar(os.path.join(OUT, 'MaxHaus81_Caderno_Alternativo_REV-Z1_Final.dxf'))
