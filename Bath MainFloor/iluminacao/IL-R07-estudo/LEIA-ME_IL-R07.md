# IL-R07 · Iluminação sobre a planta base · Quarto 2 e banheiro · 01/12/2026

Substitui a IL-R06, que fica como histórico. É estudo e aguarda o "aprovado". Nada foi comprado nem enviado, e o R100 não foi alterado.

**Base:** COMPAT-PB R00 (a planta base prevalece) e Kitchen Estudo 04 rev.4. Living, hall e quarto seguem a IL-R06 sem mudança: 5 pares de Square Out, trilho na sala de TV, Zettelz e arandelas.

## O que entrou

- **Quarto 2** (antiga cozinha + MaxQuintal): duas linhas de 5 embutidos, da porta de serralheria do hall até o centro do MaxQuintal, onde fica o sofá-cama.
  - **Posição:** linhas em x 820 e x 1420, a ±30 cm do eixo entre paredes. Pares em y 4615, 3747, 2879, 2010 e 1142.
  - **Luminária:** Stella Spot Square MR16, embutido recuado e direcionável, preto (STH8915PTO). Lâmpada GU10 de 36°, 2700K, dimerizável. IRC 90 nos 6 focos da bancada e dos nichos; econômicas nos 4 do MaxQuintal.
  - **Mira:**
    - linha oeste: na bancada, ~330 lx;
    - linha leste: nos nichos de livros, inclinada 27°, ~395 lx;
    - MaxQuintal: um foco desce no sofá-cama; o K5b mira o nicho +1,10, para não bater no rosto de quem deita.
  - **Circuitos:** K1D (bancada, 6 focos, ~42 W) e K2D (MaxQuintal, 4 focos, ~28 W). Os dois com dimmer Pial Plus+ 611039.
  - **Alimentação:** pontos EB-02 e EB-01 da base, com eletroduto no forro (+2,46 e +2,32).
- **Banheiro** (forro +2,33 da base): 4 spots de teto no mesmo modelo de antes, em **4000K**:
  - B1a: 1 Tiny IP65 no centro do box;
  - B1b e B1c: 2 Halo na frente da bancada, flanqueando o espelho;
  - B1d: 1 Halo entre a bacia e a porta P02.
  - Circuito B1, liga/desliga, alimentado pelo EB-04.
- **Espelho:** fitas LED de 24 V, 2700K, IRC 90, IP65, com 1,60 m cada:
  - F1 no topo (+2,24);
  - F2 na base (+1,34).
  - Ficam no ponto que já existe (EB-05). Circuito B2, liga/desliga. A fonte de 24 V fica no forro, com acesso.
- **Sala de TV:** o EB-08 da base cai sobre a linha do trilho TR-T. Se existir na laje, alimenta o trilho e o PN-T sai.

## Compra

Total estimado: **R$ 11.543,10**, contra R$ 7.350,10 da IL-R06.

| Parcela | Valor |
|---|---|
| Quarto 2 (10 embutidos, lâmpadas e 2 dimmers) | R$ 2.168 |
| Banheiro (spots e fitas) | R$ 2.025 |

- **Spots do banheiro:** estão com o preço FAS de referência (Halo R$ 370, Tiny R$ 525). A alternativa Stella Round recuado 7 W IRC 90 custa ~R$ 205, mas muda o furo de 53 mm.
- **Embutido STH8915PTO:** estimado em R$ 70, porque não achei o preço publicado. Cotar.

## Arquivos

- `Abrir_IL-R07.html`: a seção 0 resume o que mudou.
- `IL-R07_Planta_Base.dwg` / `.dxf` / `.pdf` (CADCraft, 663 entidades): cortes novos SC-4 e SC-5 (Quarto 2) e SC-6 (banheiro).
- `MaxHaus_IL-R07_Feixes.skp`: SketchUp 2024 nas coordenadas do R100. Importar na origem e ocultar a tag "00 contexto". Tem 30 feixes.
- `_fontes/`: `design.py`, `draw.py`, `pagina.py`, `skp_feixes.py`, `su_api.py`, `resultado.json`.

## Em aberto

1. **Pontos EB da base:** conferir na laje (±10 cm), sobretudo:
   - o EB-08, que elimina o PN-T;
   - o EB-03, que a base põe ~0,5 m ao norte do PE-05 das fotos.
2. **Preço e estoque** do STH8915PTO (10 peças) e versão 4000K dos spots Halo e Tiny.
3. **Montagem das fitas** no espelho de 160 × 90 (perfil embutido ou atrás da borda) e alçapão da fonte.
4. **Pendências já abertas:**
   - teste do dimmer;
   - programa do Crestron;
   - Hometree;
   - AT-A em dormitório (Kitchen).
