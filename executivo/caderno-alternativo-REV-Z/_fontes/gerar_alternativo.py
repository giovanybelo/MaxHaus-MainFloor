# -*- coding: utf-8 -*-
"""Caderno Alternativo · REV. Z · Executivo Final: 15 pranchas A3 em DXF, montadas e impressas no CADCraft.
Uso: python3 gerar_alternativo.py [pasta_saida]. Requer ezdxf e reportlab (só para medir texto)."""
import sys
from base import *
from desenhos import *
import eletrica_eli_r03 as EL
import iluminacao_il_r10 as IL

OUT = sys.argv[1] if len(sys.argv) > 1 else '..'
F = Folha('CA', 'Caderno Alternativo · REV. Z EXECUTIVO FINAL', 15, REVS)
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
y = F.tab(XR, y, 'O QUE MUDOU DA REV. W PARA A REV. Z', ['Item', 'REV. W', 'REV. Z'], [
    ['Parede do closet (R05)', 'passagem aberta de 1,27 m para o quarto', 'fechada até a parede do banheiro, 1,37 m de parede nova'],
    ['Parede do fundo do box (R02)', '0,10 m', '0,15 m; os 5 cm a mais entram no Quarto 1'],
    ['Cozinha e closet antigos', 'dois ambientes, com a parede R04 entre eles', 'um só ambiente, o Quarto 2; a R04 não é executada'],
    ['Entrada do Quarto 2', 'aberta para a sala', 'porta camarão P04, 3 folhas, rente ao pilar'],
    ['Porta do banheiro (P02)', 'vão de 0,80 × 2,15 m', 'vão de 0,70 × 2,10 m, com complemento de 0,10 m (R06)'],
    ['Forro do banheiro', '2,50 m', '2,33 m, pela planta base'],
    ['Cortina CT01 da sala', 'trilho em curva', 'retirada'],
    ['Iluminação', 'projeto FAS', 'IL-R10, trilhos pretos na laje'],
], [46, 62, 76])
F.nota(XR, y, 'Como a parede de 15 cm foi posicionada.', 'Você informou a espessura. A posição é a do fundo do box, onde o executivo do banheiro já pedia pelo menos 15 cm por causa do nicho. '
       'O desenho mantém o banheiro com 1,42 × 2,56 m acabados, que é a base da paginação aprovada, e leva os 5 cm para o lado do quarto. Falta confirmar de que lado a parede cresceu (ponto 1).', LR)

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
P.cota([100, 2134, 2284, 4845, 5065, 6640, 7480], 2750, hor=False)
P.cota([100, 3056, 3156, 7480, 9331], 5400, hor=False)
P.cota([100, 910, 2284], 1880, hor=False)
P.cota([2134, 3384, 3484, 4184, 4845], 4600, hor=False, ref=3772)
P.cota([3772, 4002, 4902, 7749], 2300)
F.leg(25, 21, [('cx', '#111111', 'Parede existente'), ('hac', NOVA, 'Parede nova: R02 (15 cm), R05 (10 cm), R06 (10 cm)')])
y = F.tab(XR, 256, 'PAREDES NOVAS', ['Parede', 'Comprimento', 'Espessura', 'Altura', 'Onde'], [
    ['R02', '1,43 m', '0,15 m', '2,62 m', 'fundo do box, entre banheiro e closet do Quarto 1, com arremate de 5 cm na quina leste'],
    ['R05', '1,37 m', '0,10 m', '2,62 m', 'entre Quarto 2 e closet do Quarto 1; fecha o vão de 1,27 m e o trecho de 0,10 m até o banheiro'],
    ['R06', '0,10 m', '0,10 m', 'vão da porta', 'lado sul do vão da P02']], [18, 27, 23, 25, 91])
y = F.tab(XR, y, 'PORTAS E PASSAGENS', ['Porta', 'Vão', 'Abertura e posição'], [
    ['P01 · entrada', '1,00 × 2,29 m', 'existente'],
    ['P02 · banheiro', '0,70 × 2,10 m', 'abre para o hall, anti-horário, dobradiça no batente norte (R07 FINAL). Sentido a confirmar, ver prancha 12'],
    ['P03 · Quarto 1', '0,90 × 2,10 m', 'abre para o quarto; a 0,23 m da parede do banheiro'],
    ['P04 · Quarto 2', '2,04 m', 'camarão, 3 folhas de ~0,68 m; recolhe a oeste, para o hall'],
    ['Escada', '3,02 × 0,84 m', '11 degraus, existente']], [36, 32, 116])
y = F.tab(XR, y, 'FACES INTERNAS', ['Ambiente', 'Medidas principais', 'Área m²'], [
    ['Quarto 1', '5,51 × 2,96 m no maior trecho; 2,03 m entre J05 e a parede R02', br(A['Quarto 1 com closet'])],
    ['Quarto 2', '2,04 × 4,97 m até a porta camarão', br(A['Quarto 2 / escritório'])],
    ['Banheiro', '1,43 × 2,56 m entre paredes; 1,42 × 2,56 m acabado', br(A['Banheiro'])],
    ['Sala de TV', '3,98 × 4,32 m', br(A['Sala de TV'])],
    ['Sala de estar', '3,26 × 1,85 m', br(A['Sala de estar'])],
    ['Hall e escada', '2,42 m do pilar do banheiro à parede norte', br(A['Hall e escada'])]], [36, 118, 30], dir_=(2,))
F.nota(XR, y, 'Espessura da R05.', 'Você informou 15 cm só para a parede do banheiro. A R05 segue os 10 cm da parede existente e do Q4-R12. Se ela também foi levantada com 15 cm, o Quarto 2 ou o closet perde 5 cm.', LR)

# ============================================================ 02
F.nova('02', 'Demolição e construção', 'O que sai, o que entra e o que foi cancelado em relação à REV. W.', 'escala 1:50', 'não registra o andamento', RP)
demolicao(F)
F.leg(25, 21, [('tr', DEM, 'Sai'), ('hac', NOVA, 'Parede nova'), ('tr', '#9e9e9e', 'Cancelado, não executar')])
y = F.tab(XR, 256, 'DEMOLIÇÃO E RETIRADA', ['ID', 'Serviço', 'Situação na REV. Z'], [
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
F.nova('03', 'Piso', 'O monolítico passa a ser a definição do pavimento; o porcelanato da antiga opção B saiu.', 'escala 1:50', 'banheiro em porcelanato', RP)
piso(F)
lin = A['Sala de estar'] + A['Sala de TV'] + A['Hall e escada'] + A['Quarto 2 / escritório']
y = F.tab(XR, 256, 'QUADRO DE ÁREAS', ['Sistema', 'Onde', 'Área m²'], [
    ['Monolítico Protécnica Linho', 'sala de estar, sala de TV, hall e Quarto 2', br(lin)],
    ['Monolítico, cor a confirmar', 'Quarto 1 com o closet', br(A['Quarto 1 com closet'])],
    ['Eliane Silex Branco 90 × 90', 'banheiro, box incluído, sem descontar a AT-B', br(A['Banheiro'])],
    ['Total', '', br(TOT)]], [58, 96, 30], dir_=(2,))
y = F.nota(XR, y, 'Linho no Quarto 2, hall e living.', 'Decisão de 02/12. As áreas são líquidas entre paredes, sem descontar a AT-A nem a projeção da escada, e sem perda.', LR)
y = F.nota(XR, y, 'Quarto 1.', 'Continua no monolítico, como nas duas opções da REV. W. A cor Linho está registrada só para os outros ambientes, então a cor daqui segue a confirmar.', LR)
y = F.nota(XR, y, 'Banheiro.', 'Eliane Silex Branco 90 × 90, escolhido em 25/12 no lugar do Confete WH. Comprar o acabamento natural (NA, cód. 8069174), indicado para área molhada; o polido não serve para o box. A paginação do piso precisa ser refeita para placas de 90 cm.', LR)
y = F.nota(XR, y, 'Junto das paredes novas.', 'R02 e R05 precisam estar prontas antes do monolítico, para o piso encostar nelas sem recorte. Na porta camarão o piso segue contínuo; o trilho é superior.', LR)
F.nota(XR, y, 'O que caiu.', 'Opção B, com porcelanato no banheiro, cozinha e closet, e a transição em curva de raio 0,70 m no hall.', LR)

# ============================================================ 04
F.nova('04', 'Paredes novas — detalhe', 'Ampliação do encontro entre a parede de 15 cm do banheiro e a parede que fecha o closet.', 'planta 1:20 · corte 1:20', 'folha nova na REV. Z', RP)
detalhe_paredes(F)
XX, LL = 238, 168
y = F.tab(XX, 256, 'POSIÇÃO DAS PAREDES (mm)', ['Parede', 'x', 'y', 'Espessura'], [
    ['R02 · banheiro', '2240 a 3672', '2134 a 2284', '150'], ['Arremate da R02', '3672 a 3772', '2134 a 2184', '50 de avanço'],
    ['R05 · closet', '2140 a 2240', '910 a 2284', '100']], [48, 40, 40, 40])
y = F.nota(XX, y, 'Por que a R02 cresce para o quarto.', 'A paginação aprovada do banheiro depende dos 2,56 m internos, com box de 0,92 m. Se a parede tivesse crescido para dentro, sobrariam 2,51 m e os cortes do box mudariam.', LL)
y = F.nota(XX, y, 'O nicho agora cabe.', 'O nicho tem 11,8 cm de fundo e não cabia nos 10 cm da REV. W. Com 15 cm restam 3,2 cm atrás dele. Confirmar com a Jota se esse fundo basta para fixação e impermeabilização.', LL)
y = F.nota(XX, y, 'Altura do nicho.', 'De +1077 a +1546 mm, alinhado às juntas do azulejo (PG-R00). Esta medida substitui os 400 mm de altura do EB-R02.', LL)
y = F.nota(XX, y, 'O que mede menos no quarto.', 'O trecho do closet entre a J05 e a R02 passa de 2,08 para 2,03 m.', LL)
y = F.nota(XX, y, 'Pontos elétricos nas paredes novas.', 'R05: comando S2 do Quarto 2 (y 1780, h 1,10 m), na face oeste. R02: tomada T-BW e comando S-Q4 na face do quarto, que avançam 5 cm com a parede.', LL)
F.tab(XX, y, 'MEDIR EM OBRA', ['Medida', 'Desenho', 'Medido'], [
    ['Espessura da R02 pronta', '0,15 m', ''], ['Banheiro, do fundo do box à parede norte', '2,56 m', ''],
    ['Closet, da parede da J05 à R02', '2,03 m', ''], ['Espessura da R05', '0,10 m', ''], ['Comprimento da R05', '1,37 m', '']], [92, 36, 40])

# ============================================================ 05
F.nova('05', 'Teto: laje aparente, iluminação e ar-condicionado', 'Iluminação pela IL-R10 (26/12) e evaporadoras pela ELI-R03. O projeto FAS e a cortina CT01 saíram.', 'escala 1:50', 'forro só no banheiro, a 2,33 m, e no Quarto 2', RP)
luz_ar(F)
m = IL.metros()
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
F.nota(XR, y, 'A posição das paredes novas não muda a luz.', 'O plafon do closet (PE-05) fica a 1,05 m da R02 e a 0,68 m da R05.', LR)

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
y = F.nota(XR, y, 'O que as paredes novas mudam.', 'S-Q4 e T-BW ficam na R02 e avançam 5 cm para o quarto. S2 fica na R05, que precisa receber caixa e eletroduto antes de fechar. A T07 estava no antigo closet, sem parede hoje: conferir e eliminar.', LR)
y = F.nota(XR, y, 'Atrás da porta camarão.', 'BT-3, BT-4 e BT-5 ficam cobertas pelas folhas recolhidas e saem de uso, com tampa cega.', LR)
F.nota(XR, y, 'Duas revisões ainda diferentes.', 'A ELI-R03 é de 02/12 e a IL-R10 é de 26/12. Onde divergem, os comandos de luz desta folha seguem a IL-R10, e as arandelas da cabeceira ficaram de fora porque ela não as traz.', LR)

# ============================================================ 07
F.nova('07', 'Quadro de esquadrias e portas', 'Todas na mesma escala. Larguras das janelas pelo levantamento; alturas informadas por você.', 'escala 1:50', 'seis janelas · quatro portas', RP)
F.faixa((3,))
amb = {'J01': 'sala de estar', 'J02': 'sala de TV', 'J03': 'sala de TV', 'J04': 'Quarto 1', 'J05': 'closet do Quarto 1', 'J06': 'Quarto 2'}
for i, j in enumerate(JANELAS):
    esq(F, 28 + (i % 3) * 64, 198 - (i // 3) * 74, j[0], j[6], j[7], 2.25 - j[7], amb[j[0]], folhas=2)
for x, a in zip((28, 66, 104, 148), [('P01', 1.0, 2.29, 'entrada, existente'), ('P02', .7, 2.10, 'banheiro'), ('P03', .9, 2.10, 'Quarto 1'), ('P04', 2.04, 2.40, 'Quarto 2, camarão')]):
    esq(F, x, 46, a[0], a[1], a[2], 0, a[3], AZUL if a[0] in ('P02', 'P04') else PRETO, 3 if a[0] == 'P04' else 1, '#f2f2f2')
y = F.tab(XR, 256, 'PORTAS', ['ID', 'Vão (m)', 'Definição', 'Situação'], [
    ['P01', '1,00 × 2,29', 'entrada', 'existente'],
    ['P02', '0,70 × 2,10', 'folha 694 × 2088 × 40 mm, visor redondo Ø 400 com vidro aramado, níquel escovado, Suvinil Estrela Intensa R671', 'mudou: era 0,80 × 2,15'],
    ['P03', '0,90 × 2,10', 'de abrir, para o quarto', 'igual à REV. W'],
    ['P04', '2,04 de vão', 'camarão de 3 folhas de ~0,68 m, serralheria preta e vidro aramado, trilho superior', 'nova']], [16, 28, 94, 46])
y = F.tab(XR, y, 'JANELAS', ['ID', 'Largura × altura', 'Ambiente', 'Persiana'], [
    [j[0], '%s × %s m' % (br(j[6]), br(j[7])), amb[j[0]], 'motor opcional' if j[0] == 'J06' else 'motor 127 V'] for j in JANELAS], [22, 50, 66, 46])
y = F.nota(XR, y, 'Altura da P04.', 'Os 2,40 m do desenho são representação: o Q4-R12 não fixa a altura e deixa em aberto a viga ou laje que recebe o trilho superior. Medir antes de encomendar.', LR)
y = F.nota(XR, y, 'P02 e o hall.', 'A folha aberta ocupa o hall ao norte do vão, de x 3772 a 4466. O sentido de abertura está na lista de confirmações da prancha 12.', LR)
F.nota(XR, y, 'Larguras.', 'As cotas da planta usam o levantamento ao centímetro: J02 1,88, J03 1,02, J04 e J05 1,18, J06 1,98 m. Conferir no vão antes de fabricar persianas.', LR)

# ============================================================ 08
F.nova('08', 'Banheiro: planta detalhada', 'Layout do executivo EB-R02 com a parede de 15 cm no fundo do box.', '1,42 × 2,56 m acabado', 'planta 1:20 · forro a 2,33 m', RP)
banheiro(F)
XX, LL = 206, 200
y = F.tab(XX, 256, 'O QUE VALE NA REV. Z', ['Item', 'Definição', 'Fonte'], [
    ['Parede do fundo do box (R02)', '15 cm, no lugar do vidro D06; face interna mantida', 'sua mensagem de 26/12'],
    ['Forro (R03)', '2,33 m, resistente à umidade', 'planta base, 01/12'], ['Porta P02', '0,70 × 2,10 m, para o hall', 'P02 R07'],
    ['Box', '0,92 m; vidro fixo + correr; AT-B de 0,25 × 0,90 m', 'EB-R02'], ['Ralo do box', 'linear de 900 mm, de parede a vidro, encostado na AT-B', 'PG-R00'],
    ['Bancada', '1,64 × 0,40 m, topo a 0,88 m, revestida em Gouache Nuage', 'decisão de 24/12'],
    ['Espelho', '1,60 × 0,90 m, sobre o azulejo', 'EB-R02 e PG-R00'], ['Exaustor EX01', 'no forro, comando no S-B', 'ELI-R03'],
    ['Toalheiro T20', 'ponto novo a +0,60 m, atrás da bacia, com DR', 'ELI-R03']], [54, 100, 46])
y = F.tab(XX, y, 'MEDIDAS POR FORA, FACE LESTE', ['Trecho, de sul para norte', 'REV. W', 'REV. Z'], [
    ['Parede até o vão da P02', '1,20 m', '1,25 m, mais 0,10 m do complemento R06'], ['Vão da P02', '0,80 m', '0,70 m'],
    ['Parede ao norte do vão', '0,88 m', '0,88 m'], ['Total', '2,88 m', '2,93 m']], [70, 40, 90])
y = F.nota(XX, y, 'Impermeabilização.', 'A R02 é parede de box: impermeabilizar com rodapé virado, incluindo o fundo, a base e as laterais do nicho, antes do revestimento.', LL)
y = F.nota(XX, y, 'Se a parede cresceu para dentro.', 'O banheiro teria 2,51 m, o box ficaria com 0,87 m e a paginação PG-R00 precisaria ser refeita no fundo do box. É a primeira medida a conferir.', LL, cor=DEM)
F.nota(XX, y, 'Detalhamento.', 'Hidráulica, elevações e paginação continuam no EB-R02 e na PG-R00. Esta folha não os substitui.', LL)

# ============================================================ 09
F.nova('09', 'Base de medição', 'Áreas recalculadas com as paredes novas, pelas faces do desenho.', br(TOT) + ' m² entre paredes', 'sem perda', RP)
y = tabE( 256, 'AMBIENTES', ['Ambiente', 'Piso m²', 'Perímetro m', 'Altura m', 'Parede bruta m²'], [
    [k, br(v), br(perim(AMB[k])), '2,33' if k == 'Banheiro' else '2,62', br(perim(AMB[k]) * (2.33 if k == 'Banheiro' else 2.62), 1)] for k, v in A.items()], [60, 30, 34, 28, 38], dir_=(1, 2, 3, 4))
y = F.nota(25, y, 'Como ler.', 'O perímetro inclui os limites abertos entre sala de estar, sala de TV e hall, e a parede bruta não desconta portas nem janelas. Para comprar tinta, desconte os vãos e os lados abertos.', 180)
y = tabE( y, 'PAREDES NOVAS', ['Parede', 'Área por face m²', 'Volume m³', 'Acabamento'], [
    ['R02', br(1.432 * 2.62), br(1.432 * 2.62 * .15, 3), 'banheiro: Gouache Bleu Nuit; quarto: pintura'],
    ['R05', br(1.374 * 2.62), br(1.374 * 2.62 * .1, 3), 'pintura nas duas faces; a do closet tem 3,21 m² livres']], [30, 40, 34, 86], dir_=(1, 2))
F.nota(25, y, 'Pintura.', 'As duas paredes somam %s m² de pintura nova: a face da R02 no quarto com o arremate, a face da R05 no Quarto 2 e o trecho dela livre no closet, já sem o encontro com a R02. Conferir com a Império se estão no escopo combinado.' % br((1.432 + .1 + 1.374 + 1.224) * 2.62), 180)
y = F.tab(216, 256, 'COMPARAÇÃO COM A REV. W', ['Área', 'REV. W m²', 'REV. Z m²', 'Motivo'], [
    ['Cozinha + closet antigos', '14,20', '%s + hall' % br(A['Quarto 2 / escritório']), 'o Quarto 2 vai até a P04; o resto da cozinha virou hall'],
    ['Quarto 1', '15,07', br(A['Quarto 1 com closet']), 'a R02 tira 0,08 m²; o restante é a leitura pelas faces'],
    ['Banheiro', '3,64', br(A['Banheiro']), 'faces brutas; acabado continua 3,64'],
    ['Pavimento', '60,14', br(TOT), 'soma pelas faces do desenho, não pelo scan']], [46, 26, 34, 84])
y = F.tab(216, y, 'DECISÕES EM VIGOR', ['Assunto', 'Decisão', 'Data'], [
    ['Parede do banheiro', '15 cm', '26/12'], ['Parede do closet', 'fechada', '26/12'], ['Iluminação', 'IL-R10', '26/12'],
    ['Bancada do banheiro', 'Gouache Nuage', '24/12'], ['Piso do banheiro', 'Eliane Silex Branco 90 × 90', '25/12'],
    ['Automação', 'Matter e Apple Home, sem Crestron', '07/12'], ['Porta do Quarto 2', 'camarão, rente ao pilar', '02/12'],
    ['Piso do Quarto 2, hall e living', 'Protécnica Linho', '02/12'], ['Cortina CT01', 'retirada', '02/12'],
    ['Ar-condicionado', 'três evaporadoras da ELI-R03', '02/12'], ['Pé-direito', '2,62 m; banheiro 2,33 m', '01/12'],
    ['Cozinha deste pavimento', 'desativada, vira Quarto 2', '01/12']], [66, 98, 26])

# ============================================================ 10
F.nova('10', 'Banheiro: louças, metais e revestimentos', 'Resumo das escolhas em vigor. Quantidades de compra na lista do banheiro e na PG-R00.', 'forro a 2,33 m', '', RP)
y = tabE( 256, 'ACABAMENTOS', ['Onde', 'Definição', 'Situação'], [
    ['Paredes', 'Portobello Gouache Bleu Nuit 15,5 × 15,5 cm, rejunte epóxi Cobalto de 2 mm', 'definido'],
    ['Bancada', 'Portobello Gouache Nuage (não mais Linho monolítico)', 'definido em 24/12'],
    ['Piso', 'Eliane Silex Branco 90 × 90 natural (NA, 8069174), 2 caixas de 2,43 m²', 'escolhido em 25/12, comprar'],
    ['Metais', 'níquel escovado', 'definido'], ['Prateleira', 'Tauari', 'definido'],
    ['Porta P02', 'Suvinil Estrela Intensa R671, acetinado', 'definido'], ['Forro', '2,33 m', 'definido']], [34, 116, 40])
y = tabE( y, 'LOUÇAS E EQUIPAMENTOS', ['Item', 'Nota'], [
    ['Bacia', 'modelo a definir; confere água a +0,20 m e esgoto existente'], ['Chuveiro', 'de teto, ponto novo; monocomando na face da AT-B'],
    ['Ralo do box', 'linear de 900 mm, encostado na AT-B (PG-R00)'], ['Nicho', '1,17 m de largura × 11,8 cm de fundo, na parede R02'], ['Toalheiro', '127 V, circuito próprio com DR']], [34, 156])
y = F.tab(216, 256, 'O QUE A PAREDE DE 15 CM MUDA NOS REVESTIMENTOS', ['Parte', 'Efeito'], [
    ['Azulejo do banheiro', 'nenhum, se a face interna ficou onde estava: o vão continua 2,56 m'], ['Nicho', 'passa a caber com o fundo de 11,8 cm'],
    ['Quantidade de compra', 'sem mudança'], ['Face do quarto', 'pintura; 5 cm mais perto da J05']], [54, 136])
y = F.nota(216, y, 'Paginação.', 'A PG-R00 continua valendo para as paredes. A bancada em Nuage precisa de paginação própria, e a do piso também, por causa da placa de 90 cm. As duas entram na próxima revisão do banheiro.', 190)
F.nota(216, y, 'Documentos que ainda mostram a versão anterior.', 'EB-R02, PG-R00 e a lista de compras citam Linho e Confete. Para bancada e piso, vale esta folha.', 190)

# ============================================================ 11
F.nova('11', 'Ar-condicionado e exaustão', 'Resumo da ELI-R03. As capacidades são estimativas; o instalador dimensiona.', '3 evaporadoras · 1 exaustor', 'substitui AC01, AC02 e a coifa CF01', RP)
y = tabE( 256, 'EVAPORADORAS', ['ID', 'Ambiente', 'BTU/h', 'Circuito', 'Dreno'], [
    ['AC-S', 'sala de TV, sala de estar e hall', '18.000', 'C12 · 220 V', 'pela divisória até o HB-09'], ['AC-Q1', 'Quarto 1', '12.000', 'C13 · 220 V', 'junto com o AC-S'],
    ['AC-Q4', 'Quarto 2', '9.000', 'C14 · 220 V', 'pela parede até a AT-B']], [18, 58, 24, 32, 58])
y = F.nota(25, y, 'Linhas.', 'As três seguem pelo plenum do banheiro e pelo forro do Quarto 2 até a verga da J06. O local da condensadora depende do condomínio.', 180)
y = F.nota(25, y, 'Dreno do AC-S e do AC-Q1.', 'São cerca de 3 m com caimento de 1%. Medir a cota do HB-09: acima de +2,10 m, o dreno vai para a AT-B ou precisa de bomba.', 180)
F.nota(25, y, 'Dutos em obra.', 'O Micael está agendado para 29/12 para resolver os dois dutos de ar.', 180)
v = 3.64 * 2.33                          # mesma base da REV. W: 3,64 m² acabados
y = F.tab(216, 256, 'EXAUSTÃO DO BANHEIRO', ['Dado', 'REV. W', 'REV. Z'], [
    ['Altura do forro', '2,50 m', '2,33 m'], ['Volume', '9,10 m³', br(v) + ' m³'], ['Vazão para 10 trocas por hora', '91,0 m³/h', br(v * 10, 1) + ' m³/h'], ['Exaustor EX01 (EB-R02)', '', '≥ 100 m³/h a 50 Pa, Ø100']], [80, 50, 60], dir_=(1, 2))
y = F.nota(216, y, 'Coifa.', 'A CF01 saiu com a cozinha deste pavimento. O furo que ela pediria acima da J06 deixa de ser necessário para a coifa.', 190)
y = F.nota(216, y, 'Aquecedor a gás AT-A, agora dentro de um dormitório.', 'Com a passagem do closet fechada, o Quarto 2 fica com a J06 e a porta camarão como únicas aberturas. '
           'O Q4-R12 já aponta que a NBR 13103 exige aparelho de câmara estanque ou ventilação direta para fora. Um instalador credenciado precisa avaliar antes de o ambiente ser usado para dormir.', 190, cor=DEM)
F.nota(216, y, 'Parede R05 e ventilação.', 'Antes o ar circulava do antigo closet para o quarto pelo vão de 1,27 m. Fechar esse vão muda a condição em que o aquecedor foi avaliado na REV. W.', 190, cor=DEM)

# ============================================================ 12
F.nova('12', 'Pendências e pontos a confirmar', 'O que ainda impede usar o caderno sem conferência, por ordem de urgência.', '4 confirmações suas · 8 conferências em obra', '', RP)
F.faixa((1, 2, 3, 4))
y = tabT( 256, 'PRECISA DA SUA CONFIRMAÇÃO', ['Nº', 'Assunto', 'Como está desenhado', 'O que muda se for diferente'], [
    ['1', 'Lado em que cresceu a parede de 15 cm', 'para o Quarto 1; banheiro com 2,56 m', 'banheiro com 2,51 m, box com 0,87 m e nova paginação no fundo do box'],
    ['2', 'Espessura da parede do closet (R05)', '10 cm, como a parede existente', 'com 15 cm, o Quarto 2 ou o closet perde 5 cm'],
    ['3', 'Sentido da porta P02', 'para o hall, anti-horário (R07 FINAL, 01/12)', 'há registro de "para dentro, horário" (R06), e a IL-R10 desenha assim; muda batente e giro'],
    ['4', 'Cor do monolítico no Quarto 1', 'a confirmar', 'compra e emenda na P03']], [10, 84, 108, 190])
y = tabT( y, 'CONFERIR EM OBRA', ['Nº', 'Assunto', 'Responsável sugerido', 'Quando'], [
    ['5', 'Aquecedor a gás dentro do Quarto 2 fechado: aparelho, ventilação e chaminé (NBR 13103)', 'instalador credenciado', 'antes de usar o Quarto 2 para dormir'],
    ['6', 'Fundo do nicho: restam 32 mm de parede atrás dele', 'Jota Revestimentos', 'antes do revestimento'],
    ['7', 'Caixa e eletroduto do S2 dentro da R05; S-Q4 e T-BW na face nova da R02', 'Edison, eletricista', 'antes de fechar e pintar'],
    ['8', 'Viga ou laje que recebe o trilho da porta camarão', 'serralheria', 'antes de encomendar'],
    ['9', 'Isolamento dos pontos de gás, água e esgoto da antiga cozinha', 'Gilmar, encanador', 'na etapa do encanamento'],
    ['10', 'Cota do dreno HB-09 e local da condensadora', 'Micael, ar-condicionado', 'na etapa dos dutos'],
    ['11', 'Pontos da laje PE e EB, com tolerância de 10 a 15 cm', 'Edison, eletricista', 'antes dos trilhos'],
    ['12', 'Comandos da IL-R10 sobre a ELI-R03, inclusive S-Q4 e arandelas', 'projeto', 'antes das luminárias']], [10, 190, 82, 110])
y = tabT( y, 'RESOLVIDO DESDE A REV. W', ['Assunto', 'Como ficou'], [
    ['Entrada do closet pelo vão do quarto', 'encerrado: a passagem foi fechada e o closet passa a ser o trecho do Quarto 1 ao sul do banheiro'],
    ['Nicho maior que a parede do box', 'a parede de 15 cm comporta o nicho; altura fechada em +1077 a +1546 (PG-R00)'],
    ['Piso do banheiro', 'escolhido em 25/12: Eliane Silex Branco 90 × 90; falta comprar e refazer a paginação'], ['Descarte da coifa', 'encerrado: não há mais cozinha neste pavimento'],
    ['Porcelanato e monolítico rentes', 'encerrado: porcelanato fora dos ambientes secos'], ['Linha da cortina CT01', 'encerrado: cortina retirada']], [110, 282])

# ============================================================ 13
F.nova('13', 'Quarto 2 — planta e porta camarão', 'Antiga cozinha mais o antigo closet, agora fechado para o Quarto 1.', 'escala 1:30', 'substitui a folha do quarto adaptável', RP)
quarto2(F)
XX, LL = 150, 256
y = F.tab(XX, 256, 'DEFINIÇÕES', ['Item', 'Definição', 'Fonte'], [
    ['Ambiente', 'um só, 2,04 × 4,97 m, da J06 até a porta camarão', 'Q4-R12'], ['Parede para o Quarto 1 (R05)', 'fechada, 1,37 m de parede nova, em drywall acústico', 'Q4-R12 e sua mensagem de 26/12'],
    ['Porta do hall (P04)', 'rente ao pilar (y 5065); recolhe junto à parede oeste e ocupa o hall até y 5745', 'Q4-R12'],
    ['Piso', 'monolítico Protécnica Linho, contínuo com o hall', 'decisão de 02/12'], ['Luz', '10 embutidos redondos existentes, liga e desliga em S1 e S2', 'IL-R10'],
    ['Ar', 'AC-Q4 na parede do banheiro, a +2,08 m', 'ELI-R03'], ['Pontos da antiga cozinha', 'água, esgoto e gás isolados', 'Q4-R12']], [62, 140, 54])
y = F.nota(XX, y, 'Aquecedor a gás.', 'Fica na posição da planta base, dentro do ambiente. Ver o item 5 da prancha 12 antes de definir o uso como dormitório.', LL, cor=DEM)
y = F.nota(XX, y, 'Isolamento acústico.', 'A R05 separa dois quartos. O Q4-R12 pede drywall acústico; a caixa do S2 e as tomadas dos dois lados não devem ficar costas com costas.', LL)
y = F.nota(XX, y, 'Sem marcenaria.', 'Bancada, nichos e sofá-cama do caderno Q4-R12 não aparecem aqui. Marcenaria só entra com pedido seu.', LL)
F.nota(XX, y, 'O quarto adaptável da REV. W.', 'Dependia da cortina CT01, retirada em 02/12. A folha saiu do caderno. A claraboia continua na prancha 05, sem fixação no vidro.', LL)

# ============================================================ 14
F.nova('14', 'Programação da obra', 'Etapas da sua agenda, consultada em 26/12, com o que as paredes novas exigem em cada uma.', '28/12 a 04/01', 'a agenda vale sobre esta folha', RP)
y = tabT( 256, 'AGENDA', ['Data', 'Equipe', 'Etapa', 'Conferir por causa da REV. Z'], [
    ['Seg 28/12', 'Império, Jota, Gilmar', 'forração do piso; encanamento final de gás e água; tratamento do teto e do concreto; acabamentos do banheiro', 'medir a R02 e o banheiro antes do revestimento; isolar os pontos da antiga cozinha'],
    ['Ter 29/12', 'Jota, Império, Micael', 'banheiro; pintura com as cores finais; dois dutos de ar', 'caixa do S2 embutida na R05 antes da pintura; cota do dreno HB-09'],
    ['Qua 30/12', 'Jota, Império, Edison', 'banheiro; luminárias; pintura', 'S-Q4 e T-BW na face nova da R02; pontos PE e EB medidos'],
    ['28/12 a 01/01', 'a confirmar', 'pedras da cozinha do UpFloor, sem dia fechado', 'fora deste pavimento'],
    ['Sáb 02/01', 'a definir', 'limpeza, dia 1', ''], ['Seg 04/01', 'a definir', 'limpeza, dia 2', '']], [36, 64, 152, 140])
y = tabT( y, 'ORDEM NAS PAREDES NOVAS', ['Passo', 'R02 · banheiro, 15 cm', 'R05 · closet, 10 cm'], [
    ['1', 'conferir espessura, prumo e medida interna de 2,56 m', 'conferir espessura e alinhamento com a parede existente'],
    ['2', 'abrir o nicho e passar os pontos do lado do quarto', 'embutir caixa e eletroduto do S2'],
    ['3', 'impermeabilizar box e nicho', 'fechar com enchimento acústico'],
    ['4', 'revestir a face do box', 'tratar juntas'], ['5', 'pintar a face do quarto', 'pintar as duas faces']], [24, 184, 184])
F.nota(25, y, 'Sem data na agenda.', 'Piso monolítico, porta P02, porta camarão P04 e instalação das evaporadoras. A planilha antiga do cronograma previa o monolítico para 29/12, mas a agenda atual não o traz.', 380)
F.salvar(os.path.join(OUT, 'MaxHaus81_Caderno_Alternativo_REV-Z_Final.dxf'))
