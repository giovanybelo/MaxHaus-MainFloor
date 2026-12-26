# -*- coding: utf-8 -*-
"""ELI-R03 · Elétrica integrada do MainFloor (02/12/2026) — base de dados dos pontos.

Decisões do usuário em 01/12 (R01): sem automação Crestron; todas as luzes com dimmer de parede,
exceto o Quarto 2 / escritório (antiga cozinha), que fica com interruptores liga/desliga.
R02 (01/12): não há comando no canto P02/P03; a caixa existente fica na face leste da parede do banheiro
(entrada do quarto, Q2D). B1/EX01 por dentro do banheiro, na mesma parede; T1D na entrada S-H1.
R03 (02/12): AC-S e AC-Q1 costas com costas na divisória sala de TV × quarto (x 5765–6915), linhas e dreno
na própria divisória; banheiro sem dimmer (B1, B2); cortina CT01 removida; Quarto 2 pela Q4-R10 (S1, DRV-L2, AC-Q4).

Coordenadas em mm na origem COMPAT-PB R00 (x de oeste para leste, y de sul para norte).
Alturas (h) em mm a partir do piso acabado. Python 3.9 do sistema, sem pacotes.

Fontes:
- planta base EL-006 rev.09 (transferida por escala, ±10 cm) — prevalece para o existente;
- COMPAT-PB R00 (pontos EB, tomadas da antiga cozinha, QD);
- fotos 30/11 (PE-01…09) e Caderno Alternativo A REV-X (T01…T09, T17, T20);
- IL-R07 / C02 (luminárias e circuitos) — il_r07_design.py, cópia sem alteração;
- Kitchen Q4 R05/R06 (Quarto 2: tomadas, rede, S1/S2, AC-Q4, Q4-L2).
"""

# --------------------------------------------------------------- status
STATUS = {
    'MANTER':      dict(cor='#1a8a3a', txt='mantém a função'),
    'REAPROVEITAR': dict(cor='#1f5fbf', txt='caixa/eletroduto existente com nova função'),
    'DESATIVAR':   dict(cor='#b32630', txt='isolar e identificar a caixa existente'),
    'ANULADO':     dict(cor='#c0262d', txt='não existe ou não executar'),
    'CONFERIR':    dict(cor='#e07b00', txt='depende de levantamento em obra'),
    'NOVO':        dict(cor='#b0157a', txt='ponto novo'),
    'OPCIONAL':    dict(cor='#7a4fc2', txt='reserva / opcional, decidir'),
    'SUBSTITUIDO': dict(cor='#c0262d', txt='posição anterior superada'),
}

AMB = {'EST': 'Sala de estar', 'TV': 'Sala de TV', 'HALL': 'Hall / entrada', 'BAN': 'Banheiro',
       'QP': 'Quarto principal', 'OF': 'Quarto principal · office', 'Q2': 'Quarto 2 / escritório (antiga cozinha)',
       'GER': 'Geral'}

PONTOS = []
def P(id, cat, x, y, h, amb, origem, status, funcao, circ='', cmd='', obs=''):
    PONTOS.append(dict(id=id, cat=cat, x=x, y=y, h=h, amb=amb, origem=origem, status=status,
                       funcao=funcao, circ=circ, cmd=cmd, obs=obs))

# =============================================================== 1. PONTOS DE LUZ NA LAJE (existentes)
P('EB-01', 'LUZ', 1184, 1579, 2620, 'Q2', 'base EL-006', 'REAPROVEITAR',
  'caixa de passagem da linha K2D (4 spots do MaxQuintal), acima do forro F2 +2,32', 'C03', 'S1 / S2',
  'acesso pelo furo do K4a; conferir posição ±10 cm')
P('EB-02', 'LUZ', 1184, 3908, 2620, 'Q2', 'base EL-006', 'REAPROVEITAR',
  'caixa de passagem da linha K1D (6 spots), acima do forro F1 +2,46', 'C03', 'S1',
  'acesso pelo furo do K2a; conferir posição ±10 cm')
P('EB-03', 'LUZ', 2942, 1579, 2620, 'OF', 'base EL-006', 'CONFERIR',
  'provavelmente é o mesmo ponto PE-05 das fotos (0,5 m ao sul); se forem dois, EB-03 vira tampa cega', '', '',
  'IL-R07 em aberto nº 1')
P('PE-05', 'LUZ', 2919, 1086, 2620, 'OF', 'foto 30/11', 'MANTER',
  'alimenta o par P-Q1 (office): corpo A centrado na saída (IL-R07 02/12)', 'C02', 'S-Q4')
P('EB-04', 'LUZ', 2942, 3652, 2620, 'BAN', 'base EL-006', 'MANTER',
  'alimenta os 4 spots B1 (4000K) e o exaustor EX01, acima do forro +2,33', 'C02', 'S-B')
P('EB-05', 'LUZ', 2464, 3862, 2240, 'BAN', 'base EL-006', 'MANTER',
  'ponto na parede do espelho: fitas B2 comuns 2700K (fonte 12 V na tomada existente, sem dimmer)', 'C02', 'S-B2')
P('PE-04', 'LUZ', 3000, 6085, 2620, 'HALL', 'foto 30/11 = EB-06 da base', 'MANTER',
  'alimenta o par P-H1 do hall', 'C01', 'S-H1', 'EB-06 da base (2942, 6237) é o mesmo ponto')
P('EB-07', 'LUZ', 5899, 1403, 2620, 'QP', 'base EL-006 = PE-07 das fotos', 'DESATIVAR',
  'sem luminária na IL-R07: tampa cega pintada na cor da laje', '', '')
P('PE-06', 'LUZ', 5986, 1051, 2620, 'QP', 'foto 30/11', 'MANTER',
  'alimenta o par P-Q2 (cabeceira sul): corpo A centrado na saída (IL-R07 02/12)', 'C02', 'S-Q1 / S-Q2')
P('EB-08', 'LUZ', 5901, 3908, 2620, 'TV', 'base EL-006', 'CONFERIR',
  'saída na laje a conferir; se confirmada, alimenta os pares Boxit P-T1 e P-T2', 'C01', 'S-H1',
  'IL-R07 em aberto nº 1')
P('EB-09', 'LUZ', 5901, 6237, 2620, 'TV', 'base EL-006', 'ANULADO',
  'cai sobre o vidro da claraboia (não furável): não existe na cobertura; não executar', '', '')
P('PE-02', 'LUZ', 6110, 8434, 2620, 'EST', 'foto 30/11 = EB-10 da base', 'MANTER',
  'alimenta a Zettelz Z1 com gancho desviador até (6140, 7965), sobre a mesa', 'C01', 'S-H1')
P('PE-01', 'LUZ', 5090, 8816, 2620, 'EST', 'foto 30/11', 'MANTER', 'alimenta o par P-E1', 'C01', 'S-H1')
P('PE-03', 'LUZ', 6975, 8743, 2620, 'EST', 'foto 30/11', 'MANTER', 'alimenta o par P-E2', 'C01', 'S-H1')
# novos de teto (IL-R07)
P('PN-T', 'LUZ', 4300, 3900, 2620, 'TV', 'IL-R07', 'CONFERIR',
  'alternativa ao EB-08; alimentação dos pares Boxit na sala de TV', 'C01', 'S-H1')
P('PN-Q1', 'LUZ', 3800, 950, 2620, 'OF', 'IL-R07 01/12', 'ANULADO',
  'derivação do PE-05 retirada: o par P-Q1 fica sobre o PE-05 (IL-R07 02/12)', '', '')
P('PN-Q2', 'LUZ', 6075, 2450, 2620, 'QP', 'IL-R07 01/12', 'ANULADO',
  'descida pela divisória retirada: o par P-Q2 fica sobre o PE-06 (IL-R07 02/12)', '', '')

# =============================================================== 2. COMANDOS
P('S-H1', 'CMD', 790, 6200, 1100, 'HALL', 'base EL-006 (CX 4×4, 6 módulos)', 'REAPROVEITAR',
  'entrada: H1D hall + L1D estar + L2D Zettelz + T1D Boxit da TV (3 dimmers e 1 interruptor)', 'C01', '',
  'caixa 4×4 da base junto à P01, lado da fechadura')
P('S-B', 'CMD', 3640, 3420, 1100, 'BAN', 'novo (decisão 01/12)', 'NOVO',
  'dentro do banheiro, face interna da parede leste, entre o box e a P02: B1 spots (interruptor simples, sem dimmer) + EX01 exaustor (interruptor)', 'C02', '',
  'posição em estudo; validar em obra com Bath e responsável elétrico antes de instalar')
P('S-B2', 'CMD', 2380, 4815, 1100, 'BAN', 'base EL-006 (S03)', 'REAPROVEITAR',
  'interruptor existente do banheiro, dedicado à fita do espelho (B2, sem dimmer); tomada ao lado', 'C02', '',
  'embaixo do espelho, na parede da bancada (decisão 02/12): fora do box; validar afastamentos em obra; tomada ao lado com DR (C08)')
P('S1', 'CMD', 2110, 4960, 1100, 'Q2', 'Kitchen Q4 R05', 'NOVO',
  'entrada do Quarto 2: K1D (interruptor) + K2D (interruptor paralelo), sem dimmer; 1 módulo livre', 'C03', '',
  'acesso garantido nas duas alternativas de porta')
P('S2', 'CMD', 2110, 1780, 1100, 'Q2', 'Kitchen Q4 R05', 'NOVO',
  'sofá-cama: K2D (interruptor paralelo)', 'C03', '', 'drywall nova')
P('S-Q1', 'CMD', 3800, 2600, 1100, 'QP', 'base EL-006 (caixa existente, posição indicada pelo usuário em 01/12)', 'REAPROVEITAR',
  'entrada do quarto: Q2D (dimmer 611037 + interruptor paralelo)', 'C02', '',
  'face leste da parede do banheiro, entre a parede e a folha aberta da P03 (o AC-Q1 saiu desta parede na R03)')
P('S-Q2', 'CMD', 7330, 125, 750, 'QP', 'novo (cama sul, IL-R07 02/12)', 'NOVO',
  'cabeceira sul, lado direito: Q2D (paralelo) + Q3 arandelas (dimmer 611037)', 'C02', '',
  'entre a cama (até x 7100) e o móvel (de x 7499)')
P('S-Q4', 'CMD', 3530, 2160, 1100, 'OF', 'base EL-006', 'REAPROVEITAR',
  'office: Q1D (dimmer 611037)', 'C02', '', 'interruptor da base na face sul da parede do banheiro')
P('SP-12', 'CMD', 7720, 7680, 1100, 'EST', 'novo', 'NOVO', 'persianas J01 e J02 (sobe/desce)', 'C04', '',
  'montante entre J01 e J02')
P('SP-3', 'CMD', 7720, 4780, 1100, 'TV', 'novo', 'NOVO', 'persiana J03 (sobe/desce)', 'C05', '', 'montante norte da J03')
P('SP-4', 'CMD', 7720, 2400, 1100, 'QP', 'novo', 'NOVO', 'persiana J04 (sobe/desce)', 'C06', '', 'montante norte da J04, sobre o móvel')
P('SP-5', 'CMD', 3700, 125, 1100, 'OF', 'novo', 'NOVO', 'persiana J05 (sobe/desce)', 'C06', '', 'montante leste da J05, sobre a mesa')
P('SP-CT', 'CMD', 4650, 9305, 1100, 'EST', 'novo', 'ANULADO', 'cortina CT01 removida (decisão 02/12): sem comando', '', '', 'não executar')
P('SP-6', 'CMD', 130, 1600, 1100, 'Q2', 'novo', 'OPCIONAL', 'persiana/blackout J06 (se motorizada)', 'C07', '')


# =============================================================== 3. TOMADAS E PONTOS DE FORÇA
# sala de estar
P('T01', 'TOM', 7720, 6971, 300, 'EST', 'Caderno Alt. A', 'MANTER', 'TUG · mesa / aparador', 'C04', '',
  'conferir se fica sob o peitoril da J02')
P('T-EST', 'TOM', 5887, 9305, 800, 'EST', 'base EL-006 (caixa deitada h 0,80)', 'REAPROVEITAR',
  'TUG da estante (régua interna)', 'C04')
P('HP-E1', 'TOM', 5300, 9305, 1200, 'EST', 'novo', 'NOVO', 'TUG · HomePod mini oeste, atrás do aparelho', 'C04')
P('HP-E2', 'TOM', 7000, 9305, 1200, 'EST', 'novo', 'NOVO', 'TUG · HomePod mini leste, atrás do aparelho', 'C04')
P('MCT01', 'MOT', 4520, 9250, 2500, 'EST', 'decisão 02/11', 'ANULADO', 'cortina CT01 removida (decisão 02/12): sem motor', '', '', 'não executar')
P('MP01', 'MOT', 7720, 7860, 2500, 'EST', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J01', 'C04', 'SP-12')
P('MP02', 'MOT', 7720, 7500, 2500, 'EST', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J02', 'C04', 'SP-12')
# sala de TV
P('TV-S', 'TOM', 6326, 3215, 1250, 'TV', 'novo', 'NOVO', '2×TUG atrás da TV + passagem 1" até o rack', 'C05', '',
  'drywall da divisória; painel recortado atrás da TV')
P('RK-1', 'TOM', 5300, 3215, 300, 'TV', 'novo', 'NOVO', '2×TUG atrás do rack (oeste) · HomePod oeste', 'C05')
P('RK-2', 'TOM', 6900, 3215, 300, 'TV', 'novo', 'NOVO', '2×TUG atrás do rack (leste) · HomePod leste / sub', 'C05')
P('T02', 'TOM', 7720, 4920, 300, 'TV', 'Caderno Alt. A', 'MANTER', 'TUG · ponta leste do sofá (abajur, carregador)', 'C05')
P('T03', 'TOM', 7720, 3530, 300, 'TV', 'Caderno Alt. A', 'MANTER', 'TUG · ponta leste do rack', 'C05')
P('TP-01', 'TOM', 6200, 6150, 0, 'TV', 'novo', 'OPCIONAL', 'caixa de piso no encosto do sofá (2×TUG + USB)', 'C05', '',
  'só se o contrapiso novo permitir')
P('MP03', 'MOT', 7720, 4580, 2500, 'TV', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J03', 'C05', 'SP-3')
# hall
P('T-H1', 'TOM', 2977, 5090, 300, 'HALL', 'base EL-006 (espera seca)', 'REAPROVEITAR', 'TUG do hall (aspirador)', 'C05', '',
  'espera seca da base no pé da parede de concreto')
P('BT-3', 'TOM', 130, 5084, 1100, 'HALL', 'base (tomada de bancada)', 'DESATIVAR',
  'atrás do pacote da porta camarão (Q4-R12): tampa cega', '')
P('BT-4', 'TUE', 130, 5197, 1100, 'HALL', 'base (tomada de bancada)', 'DESATIVAR', 'atrás do pacote da porta camarão (Q4-R12): tampa cega; o rack foi para a sala de TV', '')
P('BT-5', 'TUE', 130, 5623, 1100, 'HALL', 'base (tomada de bancada)', 'DESATIVAR', 'atrás do pacote da porta camarão (Q4-R12): tampa cega', '')
P('BT-TV', 'TUE', 6100, 3215, 300, 'TV', 'novo (decisão 02/12: rack técnico na sala de TV)', 'NOVO', 'TUE do rack técnico no móvel da TV: roteador, switch PoE, nobreak', 'C10', '',
  'dentro do móvel, com ventilação; independente das TUG RK-1/RK-2')
# quarto principal
P('TQ-L', 'TOM', 4950, 125, 600, 'QP', 'novo (cama sul)', 'NOVO', '2×TUG + USB · criado esquerdo (parede sul)', 'C06')
P('TQ-R', 'TOM', 7190, 125, 600, 'QP', 'novo (cama sul)', 'NOVO', '2×TUG + USB · criado direito (parede sul)', 'C06')
P('PE-08', 'TOM', 5470, 125, 300, 'QP', 'foto 30/11', 'REAPROVEITAR', 'caixa baixa existente: sobe a +1,20 para a arandela AQ-E (IL-R07 02/12)', 'C02')
P('TV-Q', 'TOM', 6076, 3040, 1250, 'QP', 'novo (TV na divisória norte, IL-R07 02/12)', 'NOVO', '2×TUG atrás da TV do quarto', 'C06', '',
  'divisória drywall, face do quarto; AC-Q1 acima (+2,18)')
P('PE-09', 'TOM', 7093, 125, 300, 'QP', 'foto 30/11', 'REAPROVEITAR', 'caixa baixa existente: sobe a +1,20 para a arandela AQ-D (IL-R07 02/12)', 'C02')
P('T04', 'TOM', 7560, 125, 300, 'QP', 'Caderno Alt. A + base', 'MANTER', 'TUG · canto sudeste, sobre o móvel', 'C06')
P('MP04', 'MOT', 7720, 2220, 2500, 'QP', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J04', 'C06', 'SP-4')
P('AQ-E', 'TOM', 5470, 125, 1200, 'QP', 'IL-R07 02/12 (PE-08)', 'NOVO',
  'arandela esquerda, parede sul · chave na peça, dimmer Q3 no S-Q2', 'C02', 'S-Q2 + peça')
P('AQ-D', 'TOM', 7093, 125, 1200, 'QP', 'IL-R07 02/12 (PE-09)', 'NOVO',
  'arandela direita, parede sul · chave na peça, dimmer Q3 no S-Q2', 'C02', 'S-Q2 + peça')
# office
P('T-OF1', 'TOM', 3000, 125, 300, 'OF', 'novo', 'NOVO', '2×TUG sob o peitoril da J05 · mesa', 'C06')
P('T-OF2', 'TOM', 4400, 125, 300, 'OF', 'novo', 'NOVO', '2×TUG + USB · mesa, lado leste', 'C06')
P('T-OFb', 'TOM', 2300, 125, 300, 'OF', 'base EL-006', 'REAPROVEITAR', 'TUG · montante oeste da J05 (luminária, impressora)', 'C06')
P('T-BW', 'TOM', 2577, 2160, 300, 'OF', 'base EL-006', 'REAPROVEITAR', 'TUG · face sul da parede do banheiro (aspirador, armário)', 'C06')
P('T07', 'TOM', 2450, 1810, 300, 'OF', 'Caderno Alt. A', 'CONFERIR',
  'posição sem parede no layout atual (antigo closet): se estava em parede demolida, eliminar', '')
P('MP05', 'MOT', 3590, 125, 2500, 'OF', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J05', 'C06', 'SP-5')
# banheiro
P('T17', 'TOM', 2265, 4659, 1100, 'BAN', 'Caderno Alt. A + base', 'MANTER', 'TUG do lavatório (IP44, tampa)', 'C08')
P('T-BS', 'TOM', 2265, 3501, 1100, 'BAN', 'base EL-006', 'CONFERIR', 'se for tomada: TUG do secador, ponta sul da bancada', 'C08')
P('T20', 'TUE', 3226, 4815, 600, 'BAN', 'Caderno Alt. A (aprovado)', 'NOVO', 'TUE do toalheiro elétrico, atrás da bacia', 'C09')
P('EX01', 'TUE', 3056, 3534, 2330, 'BAN', 'Caderno Alt. A / Bath', 'MANTER', 'exaustor no forro +2,33 (temporizador)', 'C02', 'S-B')
P('HX', 'TOM', 3530, 3889, 1100, 'BAN', 'base EL-006 (símbolo hexagonal)', 'CONFERIR',
  'símbolo sem legenda (campainha/sinal?): sem função prevista → tampa cega', '')
# Quarto 2 (antiga cozinha + MaxQuintal)
P('T-Q2a', 'TOM', 130, 2750, 950, 'Q2', 'Kitchen Q4 R05', 'NOVO', '2×TUG da bancada (ponta sul)', 'C07')
P('T08', 'TOM', 130, 3380, 1100, 'Q2', 'Caderno Alt. A (cozinha)', 'REAPROVEITAR', '2×TUG da bancada', 'C07', '',
  'caixa até +1,15: abaixo do nicho (+1,25). Acima disso, rebaixar a +0,95')
P('T09', 'TOM', 130, 3730, 1100, 'Q2', 'Caderno Alt. A (cozinha)', 'REAPROVEITAR', '2×TUG + USB da bancada', 'C07', '', 'idem T08')
P('BT-1', 'TOM', 130, 4033, 1100, 'Q2', 'base (par de tomadas de bancada)', 'REAPROVEITAR', '2×TUG da bancada', 'C07', '', 'idem T08')
P('BT-2', 'TOM', 130, 4629, 1100, 'Q2', 'base (tomada de bancada)', 'REAPROVEITAR', '2×TUG da bancada (ponta norte)', 'C07', '', 'idem T08')
P('T-SW', 'TOM', 130, 1450, 300, 'Q2', 'Kitchen Q4 R05', 'NOVO', '2×TUG · sofá-cama, lado oeste', 'C07')
P('T-SE', 'TOM', 2110, 930, 300, 'Q2', 'base EL-006 (Kitchen marcava y 1150)', 'REAPROVEITAR', '2×TUG · sofá-cama, lado leste', 'C07')
P('T05', 'TOM', 2110, 4680, 300, 'Q2', 'Caderno Alt. A + base', 'REAPROVEITAR', 'TUG junto à porta do hall', 'C07', '',
  'altura a conferir; se estiver a +1,10, fica no fundo do nicho')
P('T06', 'TOM', 2110, 4180, 1100, 'Q2', 'Caderno Alt. A', 'REAPROVEITAR', 'tomada no fundo do nicho de livros', 'C07', '', 'altura a conferir')
P('T-NB', 'TOM', 2110, 3407, 300, 'Q2', 'base EL-006', 'REAPROVEITAR', 'TUG sob o nicho leste', 'C07')
P('T-NU', 'TOM', 2110, 2335, 1100, 'Q2', 'base EL-006 (caixa de interruptor)', 'REAPROVEITAR', 'tomada USB no nicho leste', 'C07')
P('T-AQ', 'TUE', 400, 1780, 1100, 'Q2', 'existente (Kitchen)', 'MANTER', 'TUE do aquecedor a gás AT-A, dentro da torre', 'C11', '',
  'acesso pela porta de manutenção')
P('MQ', 'TOM', 171, 1960, 1100, 'Q2', 'base (máquina)', 'DESATIVAR', 'ponto da máquina: tampa cega dentro da torre', '')
P('DRV-L2', 'TUE', 380, 4700, 2250, 'Q2', 'Kitchen Q4 R05', 'NOVO', 'RESERVA (decisão 02/12): a fita Q4-L2 saiu; caixa com tampa e eletroduto seco até o S1, sem fiação', '', '', 'luz futura, só espera elétrica')
P('MP06', 'MOT', 1950, 150, 2320, 'Q2', 'novo', 'OPCIONAL', 'motor da persiana J06, no forro F2', 'C07', 'SP-6')

# =============================================================== 4. REDE E SINAIS
P('QD', 'QD', 1350, 7080, 1500, 'HALL', 'existente', 'MANTER',
  'quadro de distribuição: novos disjuntores, DR 30 mA e DPS', '', '', 'a folha da P01 passa sobre o quadro: conferir')
P('CX-SIN', 'REDE', 1050, 7080, 1500, 'HALL', 'base EL-006 (caixa si/te/tv)', 'MANTER',
  'chegada da operadora; Cat6/fibra até o rack técnico da sala de TV', '', '', 'posição a conferir junto ao QD')
P('CT-01', 'REDE', 500, 5510, 1100, 'HALL', 'Kitchen (até R11)', 'ANULADO',
  'armário técnico do hall saiu (porta camarão Q4-R12): o rack vai para a sala de TV (CT-TV)', '', '')
P('CT-TV', 'REDE', 6000, 3300, 250, 'TV', 'decisão 02/12', 'NOVO',
  'rack técnico no móvel da sala de TV: roteador Wi-Fi, switch PoE 8p, patch panel, nobreak; centro da casa', 'C10', '',
  'móvel com fundo ventilado; chegada da CX-SIN pelo hall')
P('R-TV', 'REDE', 6480, 3215, 1250, 'TV', 'estudo anterior', 'OPCIONAL', 'ponto atrás da TV da sala fora dos quatro enlaces', '')
P('R-RK', 'REDE', 5450, 3215, 300, 'TV', 'novo', 'NOVO', '2×RJ45 no rack da sala · terminações RJ01 e RJ02', '')
P('R-T03', 'REDE', 7720, 3420, 1300, 'TV', 'base EL-006 (sinais)', 'CONFERIR',
  'tubulação seca de sinais junto ao T03: se existir, é a rota da sala até a CX-SIN', '')
P('R-QTV', 'REDE', 6300, 3040, 1250, 'QP', 'novo (TV norte)', 'NOVO', '1×RJ45 atrás da TV do quarto', '')
P('R-OF', 'REDE', 3200, 125, 300, 'OF', 'estudo anterior', 'OPCIONAL', 'ponto do office do quarto principal fora dos quatro enlaces', '')
P('R-OFb', 'REDE', 2300, 200, 1300, 'OF', 'base EL-006 (sinais)', 'REAPROVEITAR', 'caixa e duto secos no montante da J05, sem Cat6 nesta etapa', '')
P('R-Q2', 'REDE', 130, 3850, 950, 'Q2', 'Kitchen Q4-R12', 'NOVO', '1×RJ45 na mesa do Quarto 2', '', '', 'enlace direto ao CT-TV pelo forro F1, trajeto a conferir')
P('R-Q2N', 'REDE', 2110, 3211, 1300, 'Q2', 'base EL-006 (sinais)', 'OPCIONAL', 'RJ45 no fundo do nicho (impressora / ponto de acesso)', '')
P('R-Q2S', 'REDE', 2070, 125, 1300, 'Q2', 'base EL-006 (sinais)', 'DESATIVAR', 'tampa cega; tubo seco fica como reserva', '')
P('R-EST', 'REDE', 6030, 9305, 800, 'EST', 'base EL-006 (caixa TV)', 'REAPROVEITAR', 'caixa e duto secos de reserva, sem Cat6 nesta etapa', '')
P('R-H1', 'REDE', 3080, 5090, 300, 'HALL', 'base EL-006 (espera seca)', 'OPCIONAL', 'RJ45 de reserva no hall', '')
P('AP-1', 'REDE', 1120, 4300, 2460, 'Q2', 'novo', 'OPCIONAL', 'ponto de acesso Wi-Fi PoE no forro F1', '')
P('AP-2', 'REDE', 5000, 3215, 2300, 'TV', 'novo', 'OPCIONAL', 'ponto de acesso Wi-Fi PoE sobre o painel', '', '', 'cabo pela divisória')
P('ES', 'LUZ', 3100, 6700, 300, 'HALL', 'decisão 02/11 (fora da IL-R07)', 'OPCIONAL',
  'eletroduto de reserva para balizadores nos degraus da escada', '')

# =============================================================== 5. AR-CONDICIONADO
AC = [
    dict(id='AC-S', amb='TV', btu='18.000', circ='C12', box=(5765, 6915, 3156, 3376), h=(2220, 2550),
         face='sala de TV, divisória com o quarto, sobre a TV (eixo x 6340), costas com o AC-Q1',
         dreno='dreno conjunto com o AC-Q1 na divisória, caimento ≥ 1 % → HB-09 (parede do banheiro)',
         rota=[(6340, 3266), (6340, 3116), (2190, 3116), (1700, 3116)]),
    dict(id='AC-Q1', amb='QP', btu='12.000', circ='C13', box=(5765, 6915, 2839, 3059), h=(2180, 2480),
         face='quarto, divisória norte, acima da TV (eixo x 6340), costas com o AC-S',
         dreno='dreno conjunto com o AC-S → HB-09',
         rota=[(6340, 2949), (6340, 3096), (2190, 3096), (1700, 3096)]),
    dict(id='AC-Q4', amb='Q2', btu='9.000', circ='C14', box=(1900, 2140, 2400, 3200), h=(2080, 2380),
         face='Quarto 2, parede divisória com o banheiro (decisão 02/12), sopra para oeste',
         dreno='desce na própria parede até a prumada AT-B do banheiro (y 2729)',
         rota=[(2020, 2800), (1700, 2800)]),
]
TRONCO_AC = [(1700, 3116), (1700, 100), (1700, -450)]   # forro Q2 → verga da J06 → condensadora
AC_ANTIGOS = [('AC01', (4504, 5018, 6295, 6466)), ('AC02', (5464, 5978, 194, 365))]
AC_R02 = [('AC-S R02', (3950, 4950, 3156, 3396)), ('AC-Q1 R02', (3772, 4012, 2220, 3020))]   # posições superadas na R03
DRENO_AC = [(6340, 3106), (3722, 3106), (3722, 2658), (3710, 2658)]   # dreno conjunto AC-S + AC-Q1 → HB-09
DRENO_Q4 = [(2020, 2800), (2190, 2800), (2190, 2729), (2371, 2729)]   # AC-Q4 → AT-B
DRENOS = [('HB-09', 3710, 2658), ('HB-01 tamponado', 381, 4703), ('AT-B', 2371, 2729)]

# =============================================================== 6. CIRCUITOS (QD)
CIRCUITOS = [
    ('C01', 'Iluminação social: L1D estar, L2D Zettelz, H1D hall, T1D Boxit TV', '127', '10', '1,5', 'Ver carga LED', 'DR'),
    ('C02', 'Iluminação quarto (dimmer: Q1D, Q2D, Q3) + banheiro sem dimmer (B1, B2, EX01)', '127', '10', '1,5', 'Ver carga LED', 'DR'),
    ('C03', 'Iluminação Quarto 2, sem dimmer: K1D, K2D', '127', '10', '1,5', '~80 W', 'DR'),
    ('C04', 'TUG sala de estar + motores MP01, MP02', '127', '20', '2,5', '~800 W', 'DR'),
    ('C05', 'TUG sala de TV + hall + motor MP03', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C06', 'TUG quarto + office + motores MP04, MP05', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C07', 'TUG Quarto 2 (bancada, sofá-cama, nichos) + MP06 opcional', '127', '20', '2,5', '~1.500 W', 'DR'),
    ('C08', 'TUG banheiro (lavatório, secador)', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C09', 'TUE toalheiro T20', '127', '10', '2,5', '~150 W', 'DR'),
    ('C10', 'TUE rack técnico na sala de TV (rede, nobreak)', '127', '16', '2,5', '~400 W', 'DR'),
    ('C11', 'TUE aquecedor a gás AT-A', '127', '10', '2,5', '~100 W', 'DR'),
    ('C12', 'AC-S sala, 18.000 BTU', '220', '20', '2,5', '~1.800 W', 'DR rec.'),
    ('C13', 'AC-Q1 quarto, 12.000 BTU', '220', '16', '2,5', '~1.200 W', 'DR rec.'),
    ('C14', 'AC-Q4 Quarto 2, 9.000 BTU', '220', '16', '2,5', '~900 W', 'DR rec.'),
    ('R1', 'Reserva: fechamento da claraboia (2027/28)', '—', '—', '—', '—', ''),
    ('R2', 'Reserva: balizadores da escada', '—', '—', '—', '—', ''),
]

# =============================================================== 7. COMPOSIÇÃO DOS COMANDOS
COMANDOS = [
    ('S-H1', 'Hall, entrada (P01)', '4×4 existente', '+1,10',
     'H1D dimmer 611037 · L1D dimmer 611039 · L2D interruptor (Zettelz, E27 comum) · T1D dimmer 611039 (Boxit da TV)'),
    ('S-B', 'Banheiro, dentro, parede leste junto à P02', '4×2 nova', '+1,10', 'B1 interruptor simples · EX01 interruptor (temporizador no exaustor) · 1 módulo livre'),
    ('S-B2', 'Banheiro, embaixo do espelho (parede da bancada)', '4×2 existente', 'existente', 'B2 interruptor da fita do espelho · tomada ao lado alimenta a fonte 12 V'),
    ('S1', 'Quarto 2, entrada', '4×2 nova', '+1,10', 'K1D interruptor · K2D interruptor paralelo · 1 módulo livre (tampa)'),
    ('S2', 'Quarto 2, sofá-cama', '4×2 nova', '+1,10', 'K2D interruptor paralelo · 2 módulos livres (tampa)'),
    ('S-Q1', 'Quarto, entrada (parede do banheiro)', '4×2 existente', '+1,10', 'Q2D dimmer 611037 + interruptor paralelo'),
    ('S-Q2', 'Quarto, cabeceira dir.', '4×2 nova', '+0,75', 'Q2D interruptor paralelo · Q3 dimmer 611037 (arandelas)'),
    ('S-Q4', 'Quarto, office', '4×2 existente', '+1,10', 'Q1D dimmer 611037'),
    ('SP-12', 'Sala de estar, montante J01/J02', '4×2 nova', '+1,10', 'persiana J01 · persiana J02'),
    ('SP-3', 'Sala de TV, montante J03', '4×2 nova', '+1,10', 'persiana J03'),
    ('SP-4', 'Quarto, montante J04', '4×2 nova', '+1,10', 'persiana J04'),
    ('SP-5', 'Office, montante J05', '4×2 nova', '+1,10', 'persiana J05'),
    ('SP-6', 'Quarto 2 (opcional)', '4×2 nova', '+1,10', 'persiana J06, se motorizada'),
    ('Q3', 'Arandelas do quarto', 'na peça', '+1,20', 'chave da própria peça liga/desliga cada arandela; a intensidade vem do dimmer no S-Q2'),
]

# =============================================================== 8. PENDÊNCIAS
PENDENCIAS = [
    ('Levantamento', 'Conferir em obra todos os pontos da base (±10 cm), sobretudo EB-03 × PE-05, EB-08, T07, T-BS, HX, CX-SIN e R-T03.'),
    ('Levantamento', 'Abrir o QD: identificar os circuitos da antiga cozinha (forno, micro, bancada, máquina) e a capacidade do ramal. O circuito 220 V da cozinha, se existir, pode alimentar o AC-Q4.'),
    ('Levantamento', 'Altura real das tomadas da antiga bancada (T08, T09, BT-1, BT-2): até +1,15 ficam; acima disso conflitam com o nicho (+1,25) e descem a +0,95.'),
    ('Ar', 'Local da condensadora (tri-split ou 2 aparelhos) fora da J06: aprovar com o condomínio e confirmar o furo na verga.'),
    ('Ar', 'Capacidades 18.000 / 12.000 / 9.000 BTU são estimativas: o instalador dimensiona.'),
    ('Ar', 'R03: AC-S e AC-Q1 costas com costas na divisória drywall sala de TV × quarto (x 5765–6915, eixo 6340). Linhas, cabos PP e dreno sobem juntos dentro da divisória e correm a +2,45/+2,55 sobre a verga da P03 até o plenum do banheiro.'),
    ('Ar', 'Dreno conjunto: ~3,0 m da evaporadora ao HB-09 com caimento ≥ 1 % (≥ 30 mm). Medir a cota do HB-09: se ficar acima de +2,10, levar ao AT-B pelo forro do banheiro ou usar minibomba de dreno.'),
    ('Ar', 'Medidas das evaporadoras (1,15 × 0,22 desenhadas pela marcação do usuário): confirmar com o modelo; deixar ≥ 0,15 livre até a laje para retorno do ar.'),
    ('Ar', 'Folga do forro F1 (+2,46): Kitchen indicou cerca de 107 mm úteis. Três pares de linhas isoladas cabem lado a lado, com ~50 mm de altura.'),
    ('Layout', 'IL-R07 de 02/12: cama com cabeceira ao sul (y 125–2425) e TV do quarto na divisória norte. TQ-L, TQ-R e S-Q2 passam para a parede sul; TV-Q e R-QTV vão para a divisória, abaixo do AC-Q1.'),
    ('Lighting', 'Arandelas AQ-E / AQ-D nas caixas existentes PE-08 / PE-09 (parede sul), subindo a +1,20. Pares P-Q1 e P-Q2 sobre PE-05 e PE-06: PN-Q1 e PN-Q2 anulados.'),
    ('Lighting', 'Verificar carga LED e compatibilidade dos dimmers com os modelos escolhidos, sobretudo L1D e T1D, com 8 GU10 cada. Validar Q2D em paralelo e o comando de Q3 com o modelo das arandelas.'),
    ('Lighting', 'Decisão 01/12: tudo dimerizado exceto o Quarto 2. R03: banheiro também sem dimmer (B1 e B2). Lâmpadas dimerizáveis só nos circuitos com dimmer; Q3 com E27 dimerizável e chave da peça mecânica.'),
    ('Lighting', 'Quarto 2 sem dimmer: K1D simples e K2D paralelo. Reaproveitar as 10 lâmpadas do Quarto 2 e as 4 do banheiro.'),
    ('Kitchen', 'S1, S2 e as tomadas do Quarto 2 seguem a Q4 R05. O T-SE reaproveita a caixa da base em y ~930 (Kitchen marcava 1150).'),
    ('Living', 'Recorte do painel Ipê/Tauari só para a caixa atrás da TV: o S-TV saiu e T1D é comandado na entrada (S-H1). Os HomePods ficam sobre o rack.'),
    ('Living', 'R03: o AC-S fica sobre a TV (+2,22 a +2,55), com linha e dreno dentro da divisória. Interface com o painel: só quando o usuário decidir a marcenaria (regra 02/12). Cortina CT01 e motor MCT01 saíram (02/12).'),
    ('Lighting', 'R03: AC-Q1 sobre a TV do quarto (divisória norte, +2,18 a +2,48); TV até +1,88. Os fachos Q2a/Q2b miram a cabeceira sul, longe do AC. Zettelz (L2D) com lâmpada E27 comum: interruptor no S-H1, sem dimmer.'),
    ('Bath', 'S-B dentro do banheiro, na parede leste, para B1 e EX01. A posição em planta está em estudo. Validar a posição e os afastamentos com Bath e o responsável elétrico antes da instalação.'),
    ('Lighting', 'O caderno IL-R07 ainda lista S-TV. Para T1D, vale a decisão elétrica anterior de acionar no S-H1. B1 fica no S-B interno e Q2D no S-Q1 / S-Q2.'),
    ('Bath', 'R03: as linhas do AC-S e do AC-Q1 entram juntas no plenum do banheiro (+2,33) pela parede leste em y ~3106 e seguem a oeste até x 2190, paralelas ao duto Ø100 do EX01 (y 3534) sem cruzá-lo. O dreno desce na parede leste até o HB-09.'),
    ('Bath', 'R03 (decisão 01/12): banheiro sem dimmer. B1 no S-B com interruptor simples; fita do espelho B2 no interruptor existente, com a fonte 12 V na tomada ao lado (sem S-B2 novo). Interruptor e tomada ficam embaixo do espelho, na parede da bancada, fora dos volumes 0/1/2; tomada com DR (decisão 02/12).'),
    ('Kitchen', 'R03 (02/12): AC-Q4 vai para a parede divisória com o banheiro (x 1900–2140, y 2400–3200, +2,08 a +2,38) e sopra para oeste. Kitchen Q4-R11: tomada 220 V do AC antigo (parede oeste) retirada; HB-01 só tamponado. Dreno na própria parede até a prumada AT-B.'),
    ('Kitchen', 'Q4-R12 (02/12): porta camarão em y 5065, rente à face norte do pilar, de x 2140 à parede oeste; 3 folhas de 0,68 com pacote a oeste (x 100–220, y 5065–5745). S1 em (2110, 4960). BT-3, BT-4 e BT-5 atrás do pacote: tampa cega. O armário técnico saiu do hall: rack na sala de TV (CT-TV + TUE BT-TV, C10).'),
    ('Kitchen', 'Q4-R12: porta y 5065, S1 y 4960, DRV-L2 como reserva seca. R-Q2 na parede oeste à altura da bancada, com um Cat6 direto do rack da sala.'),
    ('Escopo', 'Pontos marcados OPCIONAL (TP-01, AP-1, AP-2, ES, MP06, SP-6, R-Q2N, R-H1) só entram com o "aprovado".'),
]

PONTOS_ID = {p['id']: p for p in PONTOS}
