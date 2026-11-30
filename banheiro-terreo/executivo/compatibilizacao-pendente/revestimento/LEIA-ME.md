# Banheiro · executivos de revestimento · Propostas A e B (27/11/2026)

Dois cadernos de 15 folhas A3 (420 × 297 mm), montados no CADCraft. Cada um tem DWG, DXF
e PDF. Os dois partem da mesma base: banheiro 1420 × 2560, sem gabinete e sem prateleira,
tampo a +880 com saia de 140, espelho 1600 × 900.

## Propostas

- **A · Highlands Lake + Almond (H01).** Paredes em Highlands Lake 70 × 244. Na P3, Almond
  do tampo até o forro. Bancada revestida em Almond. Junta de 1,5 mm.
- **B · Bleu Nuit + bancada Linho.** Gouache Bleu Nuit 155 × 155 em todas as faces, na
  malha de 17/11, com junta de 2 mm. Bancada monolítica em Protécnica MR Lime Beton, cor
  Linho, sobre base cimentícia.

## Compra, já com +10%

| Item | A | B |
|---|---|---|
| Revestimento de parede, nicho e bancada | Lake: 1114 peças, 59 caixas (18,88 m²)<br>Almond: 159 peças, 9 caixas (2,88 m²) | Bleu Nuit: 810 peças, 24 caixas de 35 (20,18 m²; confirmar peças por caixa) |
| Bancada | dentro do Almond | MR Lime Beton Linho: 1,65 m² a revestir (~5,5 kg estimados; confirmar na ficha) |
| Piso Confete 1000 × 1000 | 6 placas, 3 caixas | 6 placas, 3 caixas |
| Argamassa AC-III | 135 kg, 7 sacos de 20 kg (até 9 no pior caso) | 130 kg, 7 sacos de 20 kg (até 9 no pior caso) |
| Rejunte | Lake 8 kg, Almond 1 kg, piso 1 kg | Bleu Nuit 6 kg (epóxi), piso 1 kg |
| Base da bancada | 1 placa cimentícia 12 mm de 1,20 × 2,40 | 1 placa cimentícia 12 mm de 1,20 × 2,40 |

## Fontes

- Executivo H01 de 27/11, com as peças de A
- Paginação do modelo de 17/11, com a malha de B
- Estudo Bleu Nuit Linho de 24/11 (Blender)

A memória de cálculo está nas folhas -12 e -13 de cada caderno. A lista de cortes peça a
peça está nos CSVs. Para gerar de novo: `_fontes/revest.py A|B <pasta>`.

## R1 · 27/11 (tarde) — espelho de ponta a ponta e menos cortes

- **Espelho na P3.** A faixa sem revestimento vai de ponta a ponta (de 0 a 1660), sem a
  tira de 60 mm ao lado. Na proposta A, o espelho desceu para a fiada 19: vai de +1238 a
  +2138. Na proposta B, continua de +1338 a +2238.
- **Paginação com menos cortes.** As fiadas são iguais em todas as paredes, e em cada
  parede as colunas ficam no arranjo com menos cortes, sem peças mais estreitas que 50 mm
  onde há escolha. Na A, a primeira fiada tem 66 mm.
- **Cortes nas paredes e no nicho:** A, Lake, de 510 para 364; B, Bleu Nuit, de 355 para 260.
- **Compra, com +10%:**
  - A: Lake 1075 peças (57 caixas), Almond 160 peças (9 caixas).
  - B: Bleu Nuit 830 peças (24 caixas).
- **Folha nova.** A folha -16 de cada caderno compara a R0 e a R1, face por face.
- **Arquivos.** A R1 está nos arquivos `_R1`, com a lista de cortes em
  `Cortes_Proposta_A_R1.csv` e `Cortes_Proposta_B_R1.csv`. A R0 continua na pasta.
