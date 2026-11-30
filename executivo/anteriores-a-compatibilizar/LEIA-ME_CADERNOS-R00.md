# MaxHaus 81 · MainFloor · Cadernos montados no CADCraft (17/11/2026)

Os três cadernos da pasta `7.1 AutoCAD/BASE` foram remontados no CADCraft. Cada um tem
um DWG com um layout por folha, o mesmo desenho em DXF e um PDF A3 para imprimir a 100%.
Os textos e quadros vêm das folhas BASE, com as medidas atualizadas. Os desenhos foram
refeitos num modelo único, em mm.

| Arquivo | Folhas | Base |
|---|---|---|
| `MaxHaus81_Banheiro_Executivo_E5` | BE-01 a BE-20 | Executivo do Banheiro E4 + paginação do modelo de 17/11 |
| `MaxHaus81_Caderno_Alternativo_A_REV-X` | AL-01 a AL-15 (22 folhas) | Caderno Alternativo A REV. W |
| `MaxHaus81_Cozinha_Piso_C2` | CP-01 a CP-06 | Caderno de Piso C1 |

Para gerar de novo, use `_fontes/gerar.py e5|al|c1 <pasta>`. Também estão em `_fontes`:
- `Banheiro_Paginacao_Atual_A3.pdf` (o anexo do cliente)
- `paginacao_17-11.json` (a geometria extraída do anexo)

## O que a paginação de 17/11 mudou no banheiro

- **Medida interna: 1420 × 2560.** São 2880 por fora, menos 100 da parede sul (R02) e
  220 da parede norte. A parede de 22 cm cresce para dentro do banheiro, e a sala de TV
  volta a 21,14 m². Isto corrige a EX-R03, que empurrava a parede para a sala.
- **Área técnica AT-B: 900 × 250.** O box tem 920 e o vidro fica 20 mm adiante da área
  técnica.
- **Bancada em Corian branco, sem cerâmica.** Vai de 1640 a 400 e tem topo a +880 e saia
  de 140. A antiga BE-19 (bancada revestida) saiu: a BE-19 agora é a paginação do nicho
  (N1 a N5), e a BE-09 foi reescrita.
- **Espelho 1600 × 900.** Vai de +1338 a +2238.
- **Paginação das paredes (BE-12 a BE-17) e do nicho (BE-19).** Foi redesenhada peça por
  peça a partir do anexo. A versão A mostra juntas e cortes; a versão B, o número
  fiada.coluna.
  - Bleu Nuit: 809 peças, 14,71 m² líquidos.
  - Nuage: 47 peças, 0,54 m² líquidos.
- **Piso (BE-11): S1 a S4, B1, B2 e o complemento da P02.** Ralo R2 em posição
  provisória, ao lado do vaso.

## Alternativo A: plantas separadas e cortes por cômodo

A antiga planta de cotas completa virou três folhas:
- AL-01: cotas gerais
- AL-01A: faces internas e espessuras
- AL-01B: vãos, portas e escada

As folhas AL-01C a AL-01G trazem um cômodo cada, com as cotas só daquele cômodo e dois
cortes (sala de estar, sala de TV, cozinha, closet e quarto).

A AL-15 traz três axonometrias, de sudeste, noroeste e sudoeste. A BE-20 traz a do
banheiro. As axonometrias mostram:
- só paredes, esquadrias, laje, áreas técnicas e a escada, sem móveis nem revestimentos;
- os degraus encostados na face sul da parede norte, subindo de leste para oeste;
- as faces pintadas em ordem de profundidade exata, o que corrige os degraus que
  apareciam entrando nas paredes.

## A conferir

- **Vão da P02.** A medida de obra põe o vão de 1100 a 1900 a partir do fundo do box. O
  modelo da paginação o põe 7 mm mais ao sul (de 1107 a 1907). A paginação da P4 segue o
  modelo.
- **Base do gabinete.** O acabamento ainda não foi definido e não foi presumido.
- **C2 sem desenho refeito.** CP-03 a CP-06 são transferência direta das folhas do C1.
  A geometria da cozinha não mudou.
- **Quantidades do Alternativo A.** As áreas e quantidades do scan (60,30 m²) seguem como
  estavam. As do banheiro foram atualizadas na AL-10 e na AL-11.
