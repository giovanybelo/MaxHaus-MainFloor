# MaxHaus 81 I · MainFloor · Compatibilização com a planta base (COMPAT-PB R00, 01/12/2026)

**Regra:** a planta base da incorporadora prevalece. Tudo o que o nosso projeto faz diferente dela é **nova execução (NE)**.

Modelo: `MaxHaus81_MainFloor_COMPAT-PB_R00.dwg/.dxf` (mm, mesmas coordenadas do R100 e do Caderno Alternativo A REV-X: x de oeste para leste, y de sul para norte; 7849 × 9432). Montado sobre o Alternativo A REV-X + IL-R06, aberto e salvo no CADCraft.

## Folhas

| Folha | Conteúdo | Onde fica |
|---|---|---|
| CPB-01 | planta mestre, todas as camadas | 7.1 AutoCAD |
| CPB-02 | hidráulica da base (HID-0007 rev.04) sobre o projeto | 7.1 AutoCAD, 4.1 Kitchen |
| CPB-03 | elétrica da base (EL-006 rev.09) + iluminação IL-R06 + reservas T/S | 7.1 AutoCAD, 2.1 Lightining |
| CPB-04 | banheiro | 3.1 Bath |
| CPB-05 | cozinha e closet (antigo terraço) | 4.1 Kitchen |
| CPB-06 | iluminação IL-R06 sobre a base | 2.1 Lightining |

## Camadas novas

- `BASE-ARQ` (tracejado magenta): onde a base é diferente (drywall do quarto, vidro de correr cozinha/terraço, parede 0,60 | 0,63 | 0,90, vão P02 da base)
- `BASE-HID` (azul): HB-01…09, pontos da hidráulica da base
- `BASE-ELE` (verde): EB-01…10 pontos de luz embutidos na laje, tomadas de bancada e máquina, QD
- `NE-TAG` (vermelho): NE-01…08
- `A-PORTA-NOVA`, `A-PAR-COMPL`: nova P02
- `NOTA-PD`: pé-direito

## Decisões aplicadas (Giovany, 01/12/2026)

- Unidade: **final 1 (81 I)**.
- **Pé-direito da base:** 2,62 m laje a laje, piso acabado +0,02. **Banho: forro a 2,33** (substitui o +2,50 do E5). Terraço/closet: forro 2,32.
- **P02 como a base:** folha 0,70 × 2,10, abre **para dentro, sentido horário**, dobradiça no batente norte (lado do vaso). O vão passa de 0,80 para 0,70 com complemento de 0,10 m de parede no lado sul. A folha aberta encosta na bacia pouco antes de 90°: prever batedor.
- **Closet fica** no lugar do terraço (NE-01). **Sem tanque.** **Aquecedor a gás na mesma posição da base** (AT-A).
- **Ralo linear do box mantido** (NE-07).

## Novas execuções

| ID | O quê |
|---|---|
| NE-01 | closet no lugar do terraço de serviço |
| NE-02 | drywall do quarto no eixo atual (base ~0,13 m ao norte) |
| NE-03 | porta do quarto P03 |
| NE-04 | porta do banheiro P02: giro como a base, largura 0,70 |
| NE-05 | escada |
| NE-06 | paredes do closet (base: vidro de correr e parede 0,60 \| 0,63 \| 0,90) |
| NE-07 | ralo linear do box |
| NE-08 | cuba da cozinha ~0,45 m ao sul do ponto de água/esgoto da base |

## Limites

- Os PDFs da base não têm texto nem vetor utilizável: os pontos HB/EB foram transferidos por escala a partir das folhas do pavimento tipo, com erro de ±10 cm. Conferir em obra antes de furar.
- Tomadas perimetrais da base não foram redesenhadas uma a uma: ver EL-006.
- Os executivos anteriores (E5, Highlands, IL-R06, Estudos 01–03 da cozinha) não foram apagados; esta revisão os compatibiliza com a base e prevalece onde divergir.

`_fontes`: `master.py` (monta o DXF), `render.py` + `sheets.json` (gera as folhas).
