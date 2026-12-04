# -*- coding: utf-8 -*-
"""ELI-R01 · Elétrica integrada do MainFloor (01/12/2026) — base de dados dos pontos.

Decisões do usuário em 01/12 (R01): sem automação Crestron; todas as luzes com dimmer de parede,
exceto o Quarto 2 / escritório (antiga cozinha), que fica com interruptores liga/desliga.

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
    'DESATIVAR':   dict(cor='#8a8a8a', txt='tampa cega; fiação retirada até a caixa anterior'),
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
  'caixa de passagem da linha K1D (6 spots) e da fita Q4-L2, acima do forro F1 +2,46', 'C03', 'S1',
  'acesso pelo furo do K2a; conferir posição ±10 cm')
P('EB-03', 'LUZ', 2942, 1579, 2620, 'OF', 'base EL-006', 'CONFERIR',
  'provavelmente é o mesmo ponto PE-05 das fotos (0,5 m ao sul); se forem dois, EB-03 vira tampa cega', '', '',
  'IL-R07 em aberto nº 1')
P('PE-05', 'LUZ', 2919, 1086, 2620, 'OF', 'foto 30/11', 'MANTER',
  'alimenta o par P-Q1 (office) via PN-Q1, eletroduto aparente 1,0 m', 'C02', 'S-Q4')
P('EB-04', 'LUZ', 2942, 3652, 2620, 'BAN', 'base EL-006', 'MANTER',
  'alimenta os 4 spots B1 (4000K) e o exaustor EX01, acima do forro +2,33', 'C02', 'S-B')
P('EB-05', 'LUZ', 2464, 3862, 2240, 'BAN', 'base EL-006', 'MANTER',
  'ponto na parede do espelho: fitas B2 (fonte 24 V no forro, com acesso)', 'C02', 'S-B2')
P('PE-04', 'LUZ', 3000, 6085, 2620, 'HALL', 'foto 30/11 = EB-06 da base', 'MANTER',
  'alimenta o par P-H1 do hall', 'C01', 'S-H1', 'EB-06 da base (2942, 6237) é o mesmo ponto')
P('EB-07', 'LUZ', 5899, 1403, 2620, 'QP', 'base EL-006 = PE-07 das fotos', 'DESATIVAR',
  'sem luminária na IL-R07: tampa cega pintada na cor da laje', '', '')
P('PE-06', 'LUZ', 5986, 1051, 2620, 'QP', 'foto 30/11', 'DESATIVAR',
  'sem luminária na IL-R07: tampa cega', '', '')
P('EB-08', 'LUZ', 5901, 3908, 2620, 'TV', 'base EL-006', 'CONFERIR',
  'cai sobre a linha do trilho TR-T: se existir na laje, alimenta o trilho e o PN-T não é feito', 'C01', 'S-TV',
  'IL-R07 em aberto nº 1')
P('EB-09', 'LUZ', 5901, 6237, 2620, 'TV', 'base EL-006', 'ANULADO',
  'cai sobre o vidro da claraboia (não furável): não existe na cobertura; não executar', '', '')
P('PE-02', 'LUZ', 6110, 8434, 2620, 'EST', 'foto 30/11 = EB-10 da base', 'MANTER',
  'alimenta a Zettelz Z1 com gancho desviador até (6140, 7965), sobre a mesa', 'C01', 'S-H1')
P('PE-01', 'LUZ', 5090, 8816, 2620, 'EST', 'foto 30/11', 'MANTER', 'alimenta o par P-E1', 'C01', 'S-H1')
P('PE-03', 'LUZ', 6975, 8743, 2620, 'EST', 'foto 30/11', 'MANTER', 'alimenta o par P-E2', 'C01', 'S-H1')
# novos de teto (IL-R07)
P('PN-T', 'LUZ', 4300, 3900, 2620, 'TV', 'IL-R07', 'CONFERIR',
  'só se o EB-08 não existir: descida pela divisória + 0,74 m aparente até o TR-T', 'C01', 'S-TV')
P('PN-Q1', 'LUZ', 3800, 950, 2620, 'OF', 'IL-R07', 'NOVO', 'par P-Q1 (office), derivação do PE-05', 'C02', 'S-Q4')
P('PN-Q2', 'LUZ', 6075, 2450, 2620, 'QP', 'IL-R07', 'NOVO', 'par P-Q2 (cabeceira), descida pela divisória + 0,61 m aparente', 'C02', 'S-Q1 / S-Q2')

# =============================================================== 2. COMANDOS
P('S-H1', 'CMD', 790, 6200, 1100, 'HALL', 'base EL-006 (CX 4×4, 6 módulos)', 'REAPROVEITAR',
  'entrada: H1D hall + L1D estar + L2D Zettelz (3 dimmers) + 2 módulos livres', 'C01', '',
  'caixa 4×4 da base junto à P01, lado da fechadura')
P('S-TV', 'CMD', 3890, 3215, 1100, 'TV', 'novo', 'NOVO',
  'sala de TV: T1D trilho (dimmer 611039) + 1 módulo livre', 'C01', '',
  'no painel Ipê/Tauari, entre o banheiro e a P03: recorte de marcenaria')
P('S-B', 'CMD', 3800, 3330, 1100, 'BAN', 'base EL-006 (S04)', 'REAPROVEITAR',
  'fora do banheiro: B1 spots (dimmer 611039) + EX01 exaustor (interruptor, temporizador)', 'C02', '',
  'conferir: a caixa fica junto ao complemento de 0,10 m da P02')
P('S-B2', 'CMD', 2380, 4815, 1100, 'BAN', 'base EL-006 (S03)', 'REAPROVEITAR',
  'dentro do banheiro, ponta norte da bancada: B2 fitas do espelho (dimmer 611039)', 'C02', '',
  'fonte 24 V das fitas dimerizável por corte de fase (TRIAC); caixa fora da área do box')
P('S1', 'CMD', 2110, 4960, 1100, 'Q2', 'Kitchen Q4 R05', 'NOVO',
  'entrada do Quarto 2: K1D (interruptor) + K2D (interruptor paralelo) + Q4-L2 (interruptor), sem dimmer', 'C03', '',
  'acesso garantido nas duas alternativas de porta')
P('S2', 'CMD', 2110, 1780, 1100, 'Q2', 'Kitchen Q4 R05', 'NOVO',
  'sofá-cama: K2D (interruptor paralelo)', 'C03', '', 'drywall nova')
P('S-Q1', 'CMD', 4965, 3030, 1100, 'QP', 'novo', 'NOVO',
  'entrada do quarto / cabeceira esquerda: Q2D (dimmer 611037 + paralelo)', 'C02', '',
  'lado da fechadura da P03 (vão 4002–4902)')
P('S-Q2', 'CMD', 7180, 3030, 750, 'QP', 'novo', 'NOVO',
  'cabeceira direita: Q2D (paralelo) + Q3 arandelas (dimmer 611037)', 'C02', '')
P('S-Q4', 'CMD', 3530, 2160, 1100, 'OF', 'base EL-006', 'REAPROVEITAR',
  'office: Q1D (dimmer 611037)', 'C02', '', 'interruptor da base na face sul da parede do banheiro')
P('SP-12', 'CMD', 7720, 7680, 1100, 'EST', 'novo', 'NOVO', 'persianas J01 e J02 (sobe/desce)', 'C04', '',
  'montante entre J01 e J02')
P('SP-3', 'CMD', 7720, 4780, 1100, 'TV', 'novo', 'NOVO', 'persiana J03 (sobe/desce)', 'C05', '', 'montante norte da J03')
P('SP-4', 'CMD', 7720, 2400, 1100, 'QP', 'novo', 'NOVO', 'persiana J04 (sobe/desce)', 'C06', '', 'montante norte da J04, sobre o móvel')
P('SP-5', 'CMD', 3700, 125, 1100, 'OF', 'novo', 'NOVO', 'persiana J05 (sobe/desce)', 'C06', '', 'montante leste da J05, sobre a mesa')
P('SP-CT', 'CMD', 4650, 9305, 1100, 'EST', 'novo', 'NOVO', 'cortina CT01 (abre/fecha)', 'C04', '', 'ou controle RF do motor')
P('SP-6', 'CMD', 130, 1600, 1100, 'Q2', 'novo', 'OPCIONAL', 'persiana/blackout J06 (se motorizada)', 'C07', '')


# =============================================================== 3. TOMADAS E PONTOS DE FORÇA
# sala de estar
P('T01', 'TOM', 7720, 6971, 300, 'EST', 'Caderno Alt. A', 'MANTER', 'TUG · mesa / aparador', 'C04', '',
  'conferir se fica sob o peitoril da J02')
P('T-EST', 'TOM', 5887, 9305, 800, 'EST', 'base EL-006 (caixa deitada h 0,80)', 'REAPROVEITAR',
  'TUG da estante (régua interna)', 'C04')
P('HP-E1', 'TOM', 5300, 9305, 1200, 'EST', 'novo', 'NOVO', 'TUG · HomePod mini oeste, atrás do aparelho', 'C04')
P('HP-E2', 'TOM', 7000, 9305, 1200, 'EST', 'novo', 'NOVO', 'TUG · HomePod mini leste, atrás do aparelho', 'C04')
P('MCT01', 'MOT', 4520, 9250, 2500, 'EST', 'decisão 02/11', 'NOVO', 'motor 127 V da cortina CT01 (canto noroeste)', 'C04', 'SP-CT')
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
  'cai no alinhamento da porta de correr do Quarto 2: tampa cega', '')
P('BT-4', 'TUE', 130, 5197, 1100, 'HALL', 'base (tomada de bancada)', 'REAPROVEITAR', 'TUE do armário técnico (rack, nobreak)', 'C10')
P('BT-5', 'TUE', 130, 5623, 1100, 'HALL', 'base (tomada de bancada)', 'REAPROVEITAR', 'TUE do armário técnico (2ª)', 'C10')
# quarto principal
P('TQ-L', 'TOM', 5160, 3030, 600, 'QP', 'novo', 'NOVO', '2×TUG + USB · criado esquerdo', 'C06')
P('TQ-R', 'TOM', 6990, 3030, 600, 'QP', 'novo', 'NOVO', '2×TUG + USB · criado direito', 'C06')
P('PE-08', 'TOM', 5470, 125, 300, 'QP', 'foto 30/11 + base (5634)', 'REAPROVEITAR',
  'caixa baixa atrás da TV: passagem para o TV-Q + TUG', 'C06')
P('TV-Q', 'TOM', 5700, 125, 1250, 'QP', 'novo (derivado do PE-08)', 'NOVO', '2×TUG atrás da TV do quarto', 'C06', '',
  'subida de 0,95 m antes do revestimento de tijolos')
P('PE-09', 'TOM', 7093, 125, 300, 'QP', 'foto 30/11', 'REAPROVEITAR', 'TUG lateral da TV / reserva', 'C06')
P('T04', 'TOM', 7560, 125, 300, 'QP', 'Caderno Alt. A + base', 'MANTER', 'TUG · canto sudeste, sobre o móvel', 'C06')
P('MP04', 'MOT', 7720, 2220, 2500, 'QP', 'decisão 02/11', 'NOVO', 'motor 127 V da persiana J04', 'C06', 'SP-4')
P('AQ-E', 'TOM', 5110, 3030, 1200, 'QP', 'IL-R06/R07 (proposta de ajuste)', 'NOVO',
  'arandela esquerda · chave na peça liga/desliga, dimmer Q3 no S-Q2', 'C02', 'S-Q2 + peça',
  'IL-R07 a pôs em x 4870, dentro do vão da P03 (4002–4902): proposta x 5110')
P('AQ-D', 'TOM', 7040, 3030, 1200, 'QP', 'IL-R06/R07 (proposta de ajuste)', 'NOVO',
  'arandela direita · chave na peça liga/desliga, dimmer Q3 no S-Q2', 'C02', 'S-Q2 + peça', 'simétrica ao eixo da cama (6075)')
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
P('DRV-L2', 'TUE', 380, 5000, 2250, 'Q2', 'Kitchen Q4 R05', 'NOVO', 'driver da fita Q4-L2, no topo do nicho (com tampa)', 'C03', 'S1')
P('MP06', 'MOT', 1950, 150, 2320, 'Q2', 'novo', 'OPCIONAL', 'motor da persiana J06, no forro F2', 'C07', 'SP-6')

# =============================================================== 4. REDE E SINAIS
P('QD', 'QD', 1350, 7080, 1500, 'HALL', 'existente', 'MANTER',
  'quadro de distribuição: novos disjuntores, DR 30 mA e DPS', '', '', 'a folha da P01 passa sobre o quadro: conferir')
P('CX-SIN', 'REDE', 1050, 7080, 1500, 'HALL', 'base EL-006 (caixa si/te/tv)', 'MANTER',
  'chegada da operadora; liga-se ao armário técnico', '', '', 'posição a conferir junto ao QD')
P('CT-01', 'REDE', 500, 5510, 1100, 'HALL', 'novo', 'NOVO',
  'armário técnico no ex-nicho da geladeira: roteador, switch PoE 8p, patch panel, nobreak', 'C10', '',
  'ventilação na porta; ligar à CX-SIN')
P('R-TV', 'REDE', 6480, 3215, 1250, 'TV', 'novo', 'NOVO', '2×RJ45 Cat6 atrás da TV', '')
P('R-RK', 'REDE', 5450, 3215, 300, 'TV', 'novo', 'NOVO', '1×RJ45 atrás do rack (Apple TV / console)', '')
P('R-T03', 'REDE', 7720, 3420, 1300, 'TV', 'base EL-006 (sinais)', 'CONFERIR',
  'tubulação seca de sinais junto ao T03: se existir, é a rota da sala até a CX-SIN', '')
P('R-QTV', 'REDE', 5850, 125, 1250, 'QP', 'base EL-006 (sinais, 5634)', 'REAPROVEITAR', '1×RJ45 atrás da TV do quarto', '')
P('R-OF', 'REDE', 3200, 125, 300, 'OF', 'novo (derivado da base)', 'NOVO', '2×RJ45 da mesa do office', '')
P('R-OFb', 'REDE', 2300, 200, 1300, 'OF', 'base EL-006 (sinais)', 'REAPROVEITAR', 'passagem da rede do office (montante da J05)', '')
P('R-Q2', 'REDE', 130, 3850, 950, 'Q2', 'Kitchen Q4 R05', 'NOVO', '2×RJ45 + USB da bancada', '', '', 'cabo pelo forro F1 até o armário técnico')
P('R-Q2N', 'REDE', 2110, 3211, 1300, 'Q2', 'base EL-006 (sinais)', 'OPCIONAL', 'RJ45 no fundo do nicho (impressora / ponto de acesso)', '')
P('R-Q2S', 'REDE', 2070, 125, 1300, 'Q2', 'base EL-006 (sinais)', 'DESATIVAR', 'tampa cega; tubo seco fica como reserva', '')
P('R-EST', 'REDE', 6030, 9305, 800, 'EST', 'base EL-006 (caixa TV)', 'REAPROVEITAR', 'RJ45 de reserva na estante', '')
P('R-H1', 'REDE', 3080, 5090, 300, 'HALL', 'base EL-006 (espera seca)', 'OPCIONAL', 'RJ45 de reserva no hall', '')
P('AP-1', 'REDE', 1120, 4300, 2460, 'Q2', 'novo', 'OPCIONAL', 'ponto de acesso Wi-Fi PoE no forro F1', '')
P('AP-2', 'REDE', 5000, 3215, 2300, 'TV', 'novo', 'OPCIONAL', 'ponto de acesso Wi-Fi PoE sobre o painel', '', '', 'cabo pela divisória')
P('ES', 'LUZ', 3100, 6700, 300, 'HALL', 'decisão 02/11 (fora da IL-R07)', 'OPCIONAL',
  'eletroduto de reserva para balizadores nos degraus da escada', '')

# =============================================================== 5. AR-CONDICIONADO
AC = [
    dict(id='AC-S', amb='TV', btu='18.000', circ='C12', box=(3950, 4950, 3156, 3396), h=(2220, 2550),
         face='sala, sobre a porta P03 e o painel', dreno='forro do banheiro → prumada AT-B (caixa sifonada)',
         rota=[(4450, 3276), (4450, 3106), (2190, 3106), (1700, 3106)]),
    dict(id='AC-Q1', amb='QP', btu='12.000', circ='C13', box=(3772, 4012, 2220, 3020), h=(2150, 2450),
         face='quarto, parede leste do banheiro', dreno='HB-09: dreno de AC da planta base, na própria parede',
         rota=[(3892, 2620), (3722, 2620), (2190, 2620), (1700, 2620)]),
    dict(id='AC-Q4', amb='Q2', btu='9.000', circ='C14', box=(100, 340, 4200, 5000), h=(2000, 2300),
         face='Quarto 2, parede oeste (Kitchen Q4)', dreno='HB-01: esgoto da antiga cuba, com sifão',
         rota=[(220, 4600), (1700, 4600)]),
]
TRONCO_AC = [(1700, 4600), (1700, 100), (1700, -450)]   # forro Q2 → verga da J06 → condensadora
AC_ANTIGOS = [('AC01', (4504, 5018, 6295, 6466)), ('AC02', (5464, 5978, 194, 365))]
DRENOS = [('HB-09', 3710, 2658), ('HB-01', 381, 4703), ('AT-B', 2371, 2729)]

# =============================================================== 6. CIRCUITOS (QD)
CIRCUITOS = [
    ('C01', 'Iluminação social: L1D estar, L2D Zettelz, H1D hall, T1D trilho TV', '127', '10', '1,5', '~85 W', 'DR'),
    ('C02', 'Iluminação quarto + banheiro, com dimmer: Q1D, Q2D, Q3, B1, B2; EX01', '127', '10', '1,5', '~120 W', 'DR'),
    ('C03', 'Iluminação Quarto 2, sem dimmer: K1D, K2D, Q4-L2', '127', '10', '1,5', '~100 W', 'DR'),
    ('C04', 'TUG sala de estar + motores MP01, MP02, MCT01', '127', '20', '2,5', '~800 W', 'DR'),
    ('C05', 'TUG sala de TV + hall + motor MP03', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C06', 'TUG quarto + office + motores MP04, MP05', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C07', 'TUG Quarto 2 (bancada, sofá-cama, nichos) + MP06 opcional', '127', '20', '2,5', '~1.500 W', 'DR'),
    ('C08', 'TUG banheiro (lavatório, secador)', '127', '20', '2,5', '~1.200 W', 'DR'),
    ('C09', 'TUE toalheiro T20', '127', '10', '2,5', '~150 W', 'DR'),
    ('C10', 'TUE armário técnico (rede, nobreak)', '127', '16', '2,5', '~400 W', 'DR'),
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
     'H1D dimmer 611037 · L1D dimmer 611039 · L2D dimmer 611037 · 2 módulos livres'),
    ('S-TV', 'Sala de TV, painel', '4×2 nova', '+1,10', 'T1D dimmer 611039 · 1 módulo livre'),
    ('S-B', 'Banheiro, por fora', '4×2 existente', '+1,10', 'B1 dimmer 611039 (2 módulos) · EX01 interruptor (temporizador no exaustor)'),
    ('S-B2', 'Banheiro, dentro', '4×2 existente', '+1,10', 'B2 dimmer 611039 das fitas do espelho (fonte 24 V dimerizável) · 1 módulo livre'),
    ('S1', 'Quarto 2, entrada', '4×2 nova', '+1,10', 'K1D interruptor · K2D interruptor paralelo · Q4-L2 interruptor (sem dimmer)'),
    ('S2', 'Quarto 2, sofá-cama', '4×2 nova', '+1,10', 'K2D interruptor paralelo · 2 módulos livres (tampa)'),
    ('S-Q1', 'Quarto, entrada / cabeceira esq.', '4×2 nova', '+1,10', 'Q2D interruptor paralelo + dimmer 611037'),
    ('S-Q2', 'Quarto, cabeceira dir.', '4×2 nova', '+0,75', 'Q2D interruptor paralelo · Q3 dimmer 611037 (arandelas)'),
    ('S-Q4', 'Quarto, office', '4×2 existente', '+1,10', 'Q1D dimmer 611037'),
    ('SP-12', 'Sala de estar, montante J01/J02', '4×2 nova', '+1,10', 'persiana J01 · persiana J02'),
    ('SP-3', 'Sala de TV, montante J03', '4×2 nova', '+1,10', 'persiana J03'),
    ('SP-4', 'Quarto, montante J04', '4×2 nova', '+1,10', 'persiana J04'),
    ('SP-5', 'Office, montante J05', '4×2 nova', '+1,10', 'persiana J05'),
    ('SP-CT', 'Sala de estar, parede norte', '4×2 nova', '+1,10', 'cortina CT01'),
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
    ('Ar', 'Folga do forro F1 (+2,46): Kitchen indicou cerca de 107 mm úteis. Três pares de linhas isoladas cabem lado a lado, com ~50 mm de altura.'),
    ('Layout', 'Lado esquerdo da cama: só ~0,15 m entre a cabeceira (x 5050) e o vão da P03 (até x 4902). Não cabe criado-mudo; TQ-L, AQ-E e S-Q1 ficam juntos no canto. Alternativa: deslocar a cama ~0,30 m para leste.'),
    ('Lighting', 'AQ-E da IL-R07 em x 4870 cai dentro do vão da P03 (4002–4902). Proposta: arandelas em x 5110 e 7040.'),
    ('Lighting', 'Testar o dimmer Pial Plus+ com as lâmpadas escolhidas antes de comprar: 611037 com 2 lâmpadas, Q2D ligado ao interruptor paralelo e Q3 com a chave da peça.'),
    ('Lighting', 'Decisão 01/12: tudo dimerizado exceto o Quarto 2. Especificar lâmpadas e fontes dimerizáveis em B1 (Tiny IP65 e Halo 4000K), B2 (fonte 24 V das fitas, corte de fase/TRIAC) e Q3 (E27 dimerizável; chave da peça mecânica, não eletrônica).'),
    ('Lighting', 'Quarto 2 sem dimmer: K1D e K2D viram interruptor simples e paralelo (a IL-R07 previa 611039). Os nomes seguem os da IL-R07; as lâmpadas não precisam ser dimerizáveis.'),
    ('Kitchen', 'S1, S2 e as tomadas do Quarto 2 seguem a Q4 R05. O T-SE reaproveita a caixa da base em y ~930 (Kitchen marcava 1150).'),
    ('Living', 'Recorte do painel Ipê/Tauari para o S-TV e para a caixa atrás da TV. Os HomePods ficam sobre o rack, nas pontas da TV.'),
    ('Bath', 'Linhas do AC-S e AC-Q1 passam no plenum do forro +2,33: compatibilizar com os spots B1, o EX01 e o duto.'),
    ('Escopo', 'Pontos marcados OPCIONAL (TP-01, AP-1, AP-2, ES, MP06, SP-6, R-Q2N, R-H1) só entram com o "aprovado".'),
]
