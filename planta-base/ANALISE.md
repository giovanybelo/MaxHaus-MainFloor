# Planta base x nosso projeto (MainFloor, apto 81)

Análise de 30/11/2026. Regra do Giovany: **a planta base prevalece**; paredes, portas e escadas novas do nosso projeto entram como **novas execuções**.

Fontes da base (pasta `4.1 Planta Base`): `planta_arquitetonica.pdf` (MaxHaus 1.1, anteprojeto R12), `PLANTA_HIDRAULICA.PDF` (HID-0007, pavimento tipo, 4 finais), `PLANTA_ELETRICA.PDF` (EL-006, pavimento tipo), `Memorial_4.pdf`. Os PDFs são desenho sem camada de texto: a leitura foi visual, por sobreposição em escala.

Nosso lado: prancha 01 (planta cotada, scan de 02/09), prancha 06 (elétrica), banheiro E5 (MaxHaus-Mobi).

## Mapa mental

```
PLANTA BASE x NOSSO
├── ✅ Bate
│   ├── perímetro 7,85 × 9,43 e fachadas
│   ├── esquadrias J01–J06 e porta de entrada P01
│   ├── bloco do banheiro (posição e tamanho)
│   ├── cozinha na parede oeste
│   └── quadro de luz junto à porta de entrada
├── ⚠️ Arquitetura
│   ├── D1 terraço de serviço → virou closet
│   ├── D2 parede sala/quarto ~0,55 m deslocada
│   ├── D3 porta do banheiro abre para fora
│   ├── D4 escada (não existe na base)
│   └── D5 divisória cozinha/terraço: vidro de correr x drywall
├── ⚠️ Hidráulica
│   ├── terraço: tanque, máquina, aquecedor a gás
│   ├── prumadas no shaft do banheiro (AT-B)
│   ├── box: ralo linear do E5 x memorial
│   └── tubo de drenagem junto ao banheiro
└── ⚠️ Elétrica
    ├── 8 pontos de luz embutidos na laje
    ├── tomadas no perímetro x nossas T01–T19
    ├── tomada da máquina no terraço
    └── pé-direito: 2,62 (HID) x 2,72 (EL)
```

## Arquitetura

- **Bate:** contorno, fachadas, vãos das janelas e porta de entrada caem na mesma linha da base (ver `leitura/sobreposicao-base-x-nosso.png`, nosso desenho em magenta sobre a base).
- **Unidade:** a cota “Final 1 e 2 = 3,28” da sala de estar bate com os nossos 3,26 → somos **final 1 ou 2** (confirmado: final 1, 81 I).
- **Pilar de concreto aparente** na face norte do banheiro (memorial: “pilar central”). É estrutura: não demolir. O E5 já preserva a área técnica AT-B, que é o shaft da base.
- **D1, terraço de serviço.** Na base, o canto sudoeste (onde está o nosso closet) é terraço de serviço: abertura permanente com parapeito, forro de gesso, tanque, máquina de lavar e aquecedor a gás de passagem. No nosso, ele é o closet de 5,30 m², com a J06 do piso ao teto.
- **D2, parede sala/quarto.** Base: drywall de 4,00 m com porta de abrir de ~0,70 m junto ao banheiro. Nossa: cerca de 0,55 m mais ao sul (eixo do scan), com porta de correr de 1,00 m. → nova execução.
- **D3, porta do banheiro.** Base abre para dentro; nossa P02 abre para fora. → nova execução.
- **D4, escada.** A base é unidade simples, sem escada. → nova execução (abertura de laje é estrutura e condomínio).
- **D5, closet x cozinha.** A base separa cozinha e terraço com painéis de vidro de correr; a parede entre terraço e quarto tem 0,60 + vão 0,63 + 0,90. Nosso: parede em L do closet e passagem de ~1,30 para o quarto. → nova execução.

## Hidráulica (HID-0007)

- Prumadas de esgoto, ventilação, pluvial e água no shaft entre banheiro e terraço. O E5 preserva (AT-B) ✅.
- Cozinha: água fria e quente, filtro, lava-louças na parede oeste, mesma parede da nossa ✅.
- **Terraço:** ponto de tanque, máquina e **aquecedor a gás** que alimenta a água quente da cozinha e do banho. Se o terraço continuar closet, falta lugar para isso tudo (aquecedor a gás precisa de área ventilada).
- **Box:** o memorial fala em pisobox sem ralo; o E5 tem ralo linear sem rebaixo de laje. Conferir no detalhe A/B do HID-0007.
- **Tubo de drenagem** (provavelmente do ar-condicionado) previsto junto à face do banheiro, conferir com as pranchas 05/11.

## Elétrica (EL-006)

- Quadro de luz junto à porta de entrada ✅ (igual ao nosso, que já tem o impasse da folha da porta).
- 8 pontos de luz no teto, em grade, com eletroduto **embutido na laje**. Nosso teto usa trilhos aplicados: dá para usar esses pontos como alimentação dos trilhos.
- Tomadas no perímetro, cozinha (bancada), terraço (máquina) e banheiro (ventilação). Precisam ser cruzadas com as nossas T01–T19 e S01–S10.
- Pé-direito: a hidráulica marca 2,62 (sala) e 2,33 (banho); a elétrica marca 2,72 e 2,43. Diferença interna da base, de 10 cm. Nosso medido: 2,62 na laje e 2,40 no forro do banho.

## Decisões

- **01/12/2026: terraço de serviço fica closet** (Giovany). Entra como nova execução NE-01 (ver [NOVAS_EXECUCOES.md](NOVAS_EXECUCOES.md)).

- **01/12/2026, respostas do Giovany:**
  - unidade é o **final 1 (81 I)**;
  - **não há tanque**; o **aquecedor a gás fica onde a base indica** (zona do terraço, hoje closet);
  - o box da base é comum; mantemos o **ralo linear** do nosso projeto (NE-07).

## Pendências

1. Aquecedor a gás dentro da zona do closet: garantir ventilação permanente e exaustão conforme NBR 13103 e acesso para manutenção; a marcenaria do closet não pode fechá-lo.
2. Forro do banheiro: a base dá PD 2,33 m no banho (forro de gesso); o E5 prevê forro novo a +2,50 m. Confirmar se fica como a base ou se vira nova execução.

## Pé-direito (decidido 01/12/2026: vale a planta base)

- Valor adotado: **2,62 m da laje à laje** (HID-0007 rev. 04, 09/09/2009), com piso acabado a +0,02 m sobre a laje (cota 0,00). Banho 2,33 m e terraço 2,32 m sob o forro de gesso.
- Por que não 2,72 m: a EL-006 (rev. 09) herdou a base de arquitetura de 18/03/2009 (“acertado base de arquitetura”) e não traz cotas de laje e piso. A hidráulica é a única folha que define a referência (0,00 laje / 0,02 piso) e foi refeita sobre as plantas comentadas de ago/2009. O nosso medido em campo (2,62 m na laje) confirma.
