# MaxHaus 81 · Quarto 2 · Executivo Q4-R12 (02/12/2026)

A R12 é a R11 com a **porta do hall na posição decidida pelo Giovany em 02/12**: "A porta do hall fica rente à parede fixa de coluna até a parede onde ficava a geladeira". As folhas dobram da esquerda para a direita (vista do hall), e são **3 folhas**. São 9 pranchas. A R11 fica preservada.

## O que mudou da R11 para a R12
- **Porta camarão:**
  - fica em **y 5065**, rente à face norte do pilar do banheiro, do pilar (x 2140) até a parede oeste (x 100);
  - tem 3 folhas de ~0,68 em serralheria preta com vidro aramado;
  - o pacote fica na ombreira oeste e dobra para o hall junto à parede oeste (x 100–220, y 5065–5745);
  - o giro da 1ª folha vai até **y 5745**.
  - O pilar (x 2140–2240, y 4845–5065) foi desenhado na planta.
- **Armário técnico CT-01 (rack, switch, nobreak):** sai do hall e vai para o móvel da sala de TV, com TUE própria no C10 (decisão do usuário, via Elétrica). Entre o fim do giro (y 5745) e a parede norte (y 5867) sobram 0,12, o que não comporta armário. A Elétrica define o novo lugar do rack e da TUE dele.
- **BT-3, BT-4 e BT-5** (parede oeste do hall, y 5084 / 5197 / 5623): ficam atrás do pacote e passam a ser desativadas, com tampa cega.
- **S1:** volta para a face oeste do pilar (x 2110, y 4960, +1,10), do lado do quarto, oposto ao pacote, como propôs a Elétrica. Os arcos de comando foram refeitos.
- **Quarto:** é a R11. A bancada continua até y 4790, agora 0,27 antes da porta. Os nichos ficam como estão; o usuário pediu que sejam o último passo. O AC-Q4 continua na parede do banheiro.
- **Pranchas:**
  - Q4-01, Q4-02 e Q4-03 (planta);
  - Q4-04 e Q4-09 (forro: porta em y 5065);
  - Q4-05 (linha da porta na elevação);
  - Q4-07 (estudo sem o armário);
  - Q4-08 (quadros).

## Interfaces
- **Elétrica (ELI-R03):**
  - novo lugar do CT-01 e da TUE do rack;
  - BT-3, BT-4 e BT-5 desativadas;
  - S1 em (2110, 4960);
  - porta e pacote nas coordenadas acima.
- **Iluminação (IL-R07):** S1 de volta em y 4960; K1a/K1b a 0,45 da porta. A fita Q4-L2 não muda.
- **Modelo 3D R102:** atualizado em 02/12. A porta está em y 5065 e o CT-01 do hall ficou oculto e marcado como SUPERADO. O rack vai para o móvel da sala de TV (Elétrica, C10).

## Pendências
- Viga ou laje para o trilho superior da porta.
- Aquecedor AT-A em dormitório (NBR 13103).
- Condensadora.
- Medidas em obra.
- Novo lugar do rack.

## Como regenerar

```
/usr/bin/python3 _fontes/prep_base_r09.py && /usr/bin/python3 _fontes/prep_base_r10.py && /usr/bin/python3 _fontes/prep_forro_r06.py && /usr/bin/python3 _fontes/prep_base_r11.py && /usr/bin/python3 _fontes/q4_cad.py .
```

O `prep_base_r10.py` espelha o estudo da porta da base (prancha Q4-07). O `q4_cad.py` desenha a porta em planta, o armário CT-01 e o giro da folha. As revisões R07, R08 e R09 ficam preservadas nas pastas delas.
