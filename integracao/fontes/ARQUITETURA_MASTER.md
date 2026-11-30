# MaxHaus 81 — Central Mestre de Arquitetura, Interiores & Obra (`ARQUITETURA_MASTER.md`)

> **LEIA ESTE ARQUIVO ANTES DE QUALQUER AÇÃO NESTA PASTA.**  
> Ele centraliza todo o contexto técnico, decisões aprovadas, cronograma por caminho crítico, arquitetura de abas (CAD + SketchUp) e regras de governança para conduzir **100% do projeto aqui no Antigravity**.

---

## 1. Identificação do Imóvel & Premissas Gerais

- **Imóvel:** Apartamento Cobertura Duplex nº 81, Bloco I — **Condomínio MaxHaus Mobi** (Rua João Baldinato, 109 — Vila Suzana / Butantã, São Paulo/SP · Matrícula `200.476` do 18º RI · Vagas 138, 139 e 140).
- **Proprietários / Moradores:** **Giovany Belo do Nascimento** & **Jairo de Faria Paiva Júnior**.
  - *Impacto direto em projeto:* posição dedicada do **Office do Jairo (`P03`)** no quarto (`14,08 m²`), automação residencial multi-usuário (**Apple Home prioritário + Alexa via Matter Multi-Admin**).
- **Geometria e Orientação do Térreo (`1. MainFloor`):**
  - **Área útil total:** `60,30 m²` (Sala de estar `5,90 m²` · Sala de TV `22,32 m²` · Cozinha `9,82 m²` c/ faixa da entrada · Banheiro `3,80 m²` · Closet `4,38 m²` · Quarto `14,08 m²` c/ posição do office `P03` · Escada).
  - **Pé-direito:** `2,62 m` em laje maciça de concreto aparente (após demolição `D07` do forro existente); exceção única no **Banheiro** com forro novo resistente à umidade a **`2,40 m`** (`R03`, plenum de `0,22 m` para exaustor `EX01` e embutidos).
  - **Claraboia (`1,92 × 3,00 m` = `5,76 m²`):** fundo de vidro estrutural da piscina do pavimento superior sobre a Sala de TV / Mesa — **ESTRITAMENTE NÃO FURÁVEL** (apoios somente no concreto periférico).
  - **Norte verdadeiro:** `126°` no sentido horário a partir do topo da prancha (fachada `J01`–`J04` recebe sol da tarde/noroeste na nomenclatura térmica da Prancha 05; conferir incidência horária nas automações solares).
  - **Coordenada Mestre Unificada:** origem `(0,0)` idêntica ao modelo 3D `R54` (`2026-10-29_R54_Living`), usada em **metros** no SketchUp (`.skp`) e multiplicada por **`1000` (milímetros)** no CADCraft (`.dwg`/`.dxf`).

---

## 2. Regras Inegociáveis de Governança (Herdadas de `AGENTS.md` + Decisões de 29/10/2026)

1. **Armazenamento Único em Nuvem (Arquitetura):** todos os arquivos de `3. Architecture` ficam **exclusivamente no Google Drive** (`~/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/3. Architecture`). *Não espelhar `3. Architecture` no iCloud (a regra das duas nuvens do `../AGENTS.md` aplica-se apenas à pasta jurídica/compra).*
2. **Pastas Versionadas & Rastreabilidade (`_fontes/`):**
   - Nunca sobrescreva revisões congeladas anteriores. Cada nova entrega ou revisão cria sua subpasta/versão (`R01`, `R02`...) contendo um diretório `_fontes/` com os scripts geradores (`.py`, `.scr`, `.rb`).
   - **Escrita atômica obrigatória:** grave primeiro em arquivo temporário, valide integridade e depois mova (`os.replace` / `shutil.move`) para o caminho final — jamais abra `ZipFile(caminho, 'w')` sobre arquivo aberto.
   - Normalize caminhos com acento em `unicodedata.normalize('NFC', ...)` ao comparar strings entre macOS e Google Drive.
3. **Ambiente Python & Pacotes:**
   - **Não instale pacotes** sem autorização explícita do Giovany.
   - O Python nativo do sistema (`/usr/bin/python3`) é **Python 3.9.6** (já possui `openpyxl 3.1.5` instalado): não use `match/case` nem tipagem `str | None` em scripts destinados ao Python do sistema.
4. **Controle Humano de Envio:** nada é enviado diretamente a fornecedores (FAS, Portinari, Monofloor, empreiteiras, instaladores) nem ao condomínio. Redija propostas, memoriais e cadernos; o **Giovany revisa e envia**.
5. **Fluxo por Aprovação Explícita:** nenhuma etapa executiva subsequente avança como "fechada" sem o *"aprovado"* explícito do Giovany no chat.
6. **Rigor Visual ArchViz ([diretor-visualizacao-arquitetonica.md](file:///Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My%20Drive/10.%20MaxHaus/3.%20Architecture/diretor-visualizacao-arquitetonica.md)):**
   - Proibido usar adjetivos vazios (*cozy, luxury, stunning, 8k*). Descreva **física, geometria, lente e materialidade PBR literal** (concreto aparente estucado, **piso em porcelanato retificado contínuo em todo o apartamento** c/ junta mínima nivelada, porcelanato esmaltado de parede/bancada *Portinari Autoria `7,7 × 24 cm` Bold NAT*, *MDF Freijó*, madeira *cerejeira `50 mm`*, vidro *canelado vertical*, *aço inox escovado*).
   - Travar sempre uma das 3 tipologias: **A. Ortogonal Zenital `90°`** (plantas/pochoir), **B. Axonometria Cutaway / Clay Render** (maquetes técnicas de instalações/impermeabilização), **C. Perspectiva Cônica 2-Point Tilt-Shift** (observador `1,60 m`, lente `24mm` p/ ambientes compactos como Banheiro/Closet e `35mm` p/ Living/Quarto).

---

## 3. Decisões Estratégicas Travadas (Atualizado em 02/11/2026 — Base `R64` + Reabertura `IL`)

| Tema | Decisão Oficial Vigente | Impacto imediato nas Abas CAD / SketchUp |
| :--- | :--- | :--- |
| **1. Base 3D Integrada (`R64` de 02/11) & Banheiro** | Base oficial 3D passou a ser **`2026-11-02_R64_Sem_Reserva_ATB/MaxHaus_R64_Sem_Reserva_ATB_SKP2024.skp`**: removida a reserva volumétrica estimada `AT-B` (`930×150 mm` da `R46`; parede oeste do box restaurada em `X = -1,683 m`, largura do box `1,4281 m`); parede norte estrutural do banheiro em concreto `22 cm` (`Concret.skp`); interior do banheiro com paginação `75 × 155 mm` Bleu Nuit/Nuage (`R58`), porta `#0D2135` com **cava nas duas faces**; Living fechado com **Sofá Doble** (`265×170×81` bouclé cinza), **Tapete Duo** (`2,50×3,00 m`), **Mesa Saarinen Ø `1,20 m`** (base preta/pau-ferro), **Buffet 3 módulos Tauari `TR002`** e **persianas Imbuia `50 mm`**. Parede entre closet e quarto (junto ao office) será demolida. | Sincronizar a próxima revisão do CAD Mestre (`Master R03`) com a geometria `R64` (sem bloco `AT-B`, parede norte `22 cm`, remoção da divisória closet/office e mobiliário `R60–R64`). |
| **2. Persianas (`J01`–`J05`) e Cortina (`CT01`) no Apple Home** | **Motorização 127 V cabeada** nas 5 persianas de madeira Imbuia `50 mm` + motorização do trilho `CT01` (sem baterias). Espera `T18` + `S10` da claraboia mantida pronta para motorização em 2027/28. | Manter os **6 pontos elétricos 127 V dedicados** (`MP01` a `MP05` + `MCT01`) na **Aba `06_ELETRICA_INFRA`** e integrar ao desenho do protocolo **Apple Home** em elaboração em `02/11`. |
| **3. Cozinha (Armários Aéreos + Infra Fase 1)** | **100% da infraestrutura embutida (circuitos elétricos dedicados `CZ01–CZ05` + pontos hidráulicos/esgoto)** executada na Fase 1 antes do porcelanato geral. Em `01/11`, definido que a cozinha terá **armários aéreos com perfil de LED sob o aéreo** iluminando a bancada. | Manter `CZ01–CZ05` + espera elétrica para o perfil LED sob o armário aéreo nas Abas `02`, `06` e `07`. |
| **4. Iluminação Executiva (Novo Conceito 01–02/11 — Sem FAS)** | **Orçamento FAS `22593` e conceito de trilhos + 30/40 spots descartados em `02/11/2026`** (compra livre de mercado). Novo conceito minimalista: **plafons de sobrepor orientáveis de foco recuado** (ref. *Save Energy Boxit 2 AR70 / dicroica / AR111* branco) nos **12 pontos `☒`** da planta `_referencias_planta_pontos_homepods_20261102.png`: Sala de Estar `2` (`P01` cancelado; focos p/ mesa ou estante norte), Hall `1` (foco buffet Tauari), Sala de TV `2` (foco assento sofá Doble a partir do lado da TV, fora da claraboia), Cozinha `2` (+ LED sob aéreo), Banheiro `2` (bancada/vaso + box, somados ao espelho c/ LED indireto cima/baixo), Closet `1`, Quarto `2` (office + cama c/ luz geral indireta suave / estudo tela tensionada) + **luz nos degraus da escada**. | Redesenhar a **Aba `07_ILUMINACAO_EXECUTIVO`** (`E2–E4` reabertas) no `Master R03` assim que o desenho do fluxo **Apple Home** subir. |
| **5. Automação Apple Home (Posição Atualizada dos Hubs em 02/11)** | Confirmado **Apple Home** como plataforma central (*desenho funcional sendo subido pelo Giovany em `02/11`*). Nova distribuição física dos 4 hubs/áudio: **2× HomePod (2ª geração)** nas pontas da TV (drywall do quarto) + **2× HomePod mini** nas duas pontas da estante da parede norte da Sala de Estar. | Atualizar `AU-HOMEPOD-THREAD`, circuitos, módulos e cenas na **Aba `08_AUTOMACAO_APPLE_HOME`** assim que o Giovany enviar o desenho do protocolo. |
| **6. Piso Geral do Apartamento (Porcelanato)** | **Monofloor Lilit Pro descartado.** Todo o pavimento térreo (`60,30 m²` líquidos → `~69 a 70 m²` c/ perda, casa + banheiro/box em cota única sem degrau) receberá **Porcelanato** (`~15–17 mm` peça + `AC-III` dupla colagem; conferir folga sob `P01`). | Criar malha executiva de paginação geral na **Aba `04`** assim que o formato/SKU do porcelanato geral entrar. |

---

## 4. Arquitetura Espelhada das 10 Abas (CAD `.dwg` ↔ SketchUp `.skp`)

Todo o projeto executivo do Térreo converge para **10 Abas padronizadas** (Layouts/Grupos de Layers no CADCraft e Cenas/Tags equivalentes no SketchUp):

| Aba | Código da Aba | Prefixo de Layers / Tags | Tipologia ArchViz 3D | Escopo Técnico Central |
| :-: | :--- | :--- | :--- | :--- |
| **00** | `00_BASE_ARQUITETURA` | `A-*` | `A` Zenital + `B` Clay | Levantamento aferido (`60,30 m²`), vãos `J01–J06`, `P01–P03`, `AT-A`, `AT-B` e claraboia não furável. |
| **01** | `01_DEMOLICAO_CIVIL` | `DM-*`, `CV-*` | `B` Axonometria Antes×Depois | Retirada 100% do forro (`D07`), demolição banheiro até laje (`D03/D04`), parede `R01` reforçada e box `R02`. |
| **02** | `02_HIDRAULICA_GAS` | `HI-*`, `GAS-*` | `B` Raio-X Instalações | Água fria/quente (derivação cuba), shaft `AT-B`, ralos `R1` (`720mm`) e `R2` (`100×100`), gás `AT-A` (NBR 13103) + infra Cozinha F1. |
| **03** | `03_IMPERMEAB_BANHEIRO` | `IM-*` | `B` Corte Explodido Camadas | Laje → regularização caimento 1–2% → sistema cimentício flexível + tela poliéster (piso, box `2,40m`, rodapé, nicho, bancada) → teste 72h. |
| **04** | `04_PAGINACAO_PISO_BANHO` | `PG-*` | `A` Elevações `P1–P6` + Piso | Paginação geral do **Piso em Porcelanato (`60,30 m²`, cota única)** + paredes/nicho/bancada do banheiro em **Portinari Autoria (`77,5 × 241 mm`)**. |
| **05** | `05_TETO_LAJE_FORRO` | `TETO-*` | `A` Teto Refletido + Corte | Laje aparente `2,62 m` restaurada, forro RU banheiro `2,40 m` (`R03`), perfil autoportante `PF1` e trilho cortina `CT01`. |
| **06** | `06_ELETRICA_INFRA` | `EL-*` | `B` Teto/Paredes Tubulação | Quadro `QE`, perfilados aparentes na laje, tomadas `T01–T19`, `T-AQ` 220V, circuitos dedicados Cozinha F1, espera `T18` e **6 pontos 127V persianas/cortina (`MP01–MP05`, `MCT01`)**. |
| **07** | `07_ILUMINACAO_EXECUTIVO` | `IL-C01`..`IL-C17`, `IL-NOTA` | `A` Luminotécnico + `C` IES | 17 circuitos oficiais (`E2 R01` + `E3 R01`): `TR1–TR7` + 2 trilhos `1,0m` mesa (`TM-N`/`TM-S`), spots dimerizáveis `2700K`/`3000K`, 2 Halos `3000K` e 6 balizadores. |
| **08** | `08_AUTOMACAO_APPLE_HOME` | `AU-*` | `B` Topologia Zonas/Thread | Posição dos 4 HomePods, pulsadores inox `S01–S10`, micromódulos dimmer/relé Matter, motores 127V das persianas e matriz de cenas. |
| **09** | `09_MARCENARIA_INTERIORES` | `MC-*`, `DEC-*`, `PT-*` | `C` Perspectiva 2-Point `24/35mm` | Pacote `MC12` (painel TV + cabeceira + porta mimetizada), porta circular banheiro, sofá/tapete definidos, pintura e persianas cerejeira `50 mm`. |

---

## 5. Ferramentas Locais Conectadas ao Antigravity

- **CAD 2D (`cadcraft` MCP — `127.0.0.1:7979`):** edição e geração de `.dwg` / `.dxf` em milímetros (`coordenada_R54_m × 1000`). Scripts `.scr` gerados em Python em `_fontes/`.
- **SketchUp 3D (`SketchUpAPI.framework` — `/Applications/SketchUp 2024` e `2026`):** leitura e gravação direta de `.skp`, grupos, materiais, Tags e Cenas via `ctypes` Python (referência: `1. MainFloor/2026-10-29_R54_Living/_fontes/su_api.py`).
- **Render Físico 3D (`blender` MCP + scripts Blender):** renderização PBR direta da geometria exportada do `.skp` (referência: `2026-10-29_R53_Highlands/_fontes/render_blender.py`).
- **Planilhas & Cronograma (`openpyxl 3.1.5` no `/usr/bin/python3`):** atualização programática e atômica de:
  - Cronograma Mestre de Arquitetura & Obra: [`0. Gestao e Cronograma/MaxHaus81_Cronograma_Mestre_Arquitetura.xlsx`](file:///Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My%20Drive/10.%20MaxHaus/3.%20Architecture/0.%20Gestao%20e%20Cronograma/MaxHaus81_Cronograma_Mestre_Arquitetura.xlsx)
  - Planilha Financeira Geral: [`../MaxHaus81_Obra_Investimento_Compras.xlsx`](file:///Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My%20Drive/10.%20MaxHaus/MaxHaus81_Obra_Investimento_Compras.xlsx)

---

## 6. Mapa Rápido de Pastas em `3. Architecture/`

- `0. Gestao e Cronograma/` — Cronograma Mestre (`.xlsx`), controle das 10 Abas e scripts geradores em `_fontes/`.
- `1. MainFloor/`
  - `1.1. Caderno MainFloor Alternativo/` — 14 pranchas base Alt. A REV. Q + cadernos de fornecedores `FO1` a `FO8`.
  - `1.2. Caderno MainFloor/` — Histórico REV. O / P / Q.
  - `1.3 Paginação/` — Caderno técnico anterior do banheiro (`R2`) — *aguardando recálculo para Portinari Autoria*.
  - `1.4 Proporsal/` — Orçamentos de fornecedores (FAS, Monofloor, Portobello, Bali Madeiras, Moldd, Dunelli, Home Mobily).
  - `1.5 Lightining/` — Fluxo executivo de Iluminação (`FLUXO_APROVACAO_IL.md`), etapa atual `IL_E1` (`R03`) evoluindo com Elétrica e Apple Home.
  - `2026-10-29_R53_Highlands/` e `2026-10-29_R54_Living/` — Modelos `.skp` mais recentes com geometria base oficial do térreo, porta circular do banheiro, 5 persianas cerejeira `50 mm` e estudos de sofá/tapete.
- `2. UpFloor/` — Reservado para a Fase 2 (pavimento superior / piscina / área gourmet).
- `_Assets/`, `_Real Images/`, `_Reference/`, `_Export/` — Biblioteca de blocos `.skp`, fotos reais da vistoria e referências visuais.
