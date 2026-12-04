# R102 — modelo 3D integrado: piso Protécnica Linho e sem cortina (02/12/2026)

**Atualização 02/12: elétrica ELI-R03.** O grupo "ELI-R03 | Eletrica integrada, ar e cabeamento" foi acrescentado ao modelo. Ele tem quatro subgrupos, em três tags ELI-R03:
- evaporadoras AC-S, AC-Q1 e AC-Q4;
- linhas de AC e drenos;
- eletrodutos por circuito;
- caixas.

As 148 cenas foram preservadas. Backup em `_backup/`. Script: `2.2 Electric/2026-12-02_ELI-R03_A3_MAXCASA/_fontes/skp_eli.py`.

**Atualização 02/12: nichos do Quarto 2 conforme a Q4-R11.**
- **Nichos de livros leste** (parede do banheiro, y 2300–4550): topo a +1,95, com prateleiras a +1,00, +1,40, +1,80 e tampo a +1,93/+1,95. O AC-Q4 da ELI-R03 fica acima, de +2,08 a +2,38.
- **3º vão dos nichos suspensos oeste:** volta a +2,25, igual aos outros dois.
- Foram apagados 10 grupos antigos e criados 10 novos, nomeados com "Q4-R11". O envelope antigo do AC-Q4 já estava oculto pela Elétrica.
- Script: `_fontes/nichos_r11.py`.
- Backup do modelo anterior: `_backup/..._antes_nichos_Q4-R11_2026-12-02.skp`.
- Reaberto pela API: 148 cenas, sem cortina.

**Atualização 02/12: porta do hall conforme a Q4-R12.**
- **Porta camarão:** a porta fechada (3 folhas, 21 grupos: montantes, travessas e vidros) passou de y 4845 para **y 5065**, rente à face norte do pilar do banheiro. Só foi movida; as peças são as mesmas.
- **CT-01 do hall:** o envelope "CT-01 rede envelope 800x307" foi ocultado e renomeado como SUPERADO. O rack vai para o móvel da sala de TV (ELI-R03).
- **Limite:** o pacote aberto (x 100–220, y 5065–5745) ainda não tem cena no modelo.
- Script: `_fontes/porta_r12.py`.
- Backup: `_backup/..._antes_porta_Q4-R12_2026-12-02.skp`.
- Reaberto pela API: 148 cenas.

A R102 parte da R101 (`2026-12-01_R101_Integrado/MaxHaus_R101_Integrado_REVISAR.skp`), que fica preservada. A R101 não foi alterada.

## Decisões do usuário em 02/12
1. **Piso:** monolítico **Protécnica, cor Linho**, em todos os ambientes do Kitchen e do Living:
   - Kitchen: Quarto 2 / escritório (antiga cozinha + MaxQuintal) e o hall do quarto;
   - Living: living, jantar e hall.
2. **Cortina:** saem a cortina de veludo preto (R17) e o trilho de teto em L (CT01). A proposta foi abandonada.

## O que mudou no modelo
- **Cortina e trilho:** os grupos "R17 | Cortina veludo preto FECHADA parede inteira" e "R14 | CT01 trilho cortina em L" foram apagados do modelo, e não apenas ocultados.
- **Material novo:** "R102 | Piso monolitico Protecnica | Linho | ref oficial RGB 199 200 197". A cor é a mesma da referência oficial Protécnica Linho que já estava no modelo, usada na bancada do banheiro. Ela foi aplicada em:
  - faces do acabamento R95 dentro do Kitchen e do Living (43 faces);
  - bases Floor_Kitchen, Floor_Living_Room e Floor_Dining_Room;
  - piso do Quarto 2 vindo da R101, renomeado para "Piso monolitico Protecnica Linho | Q4 Quarto 2".
- **Não alterados:**
  - o quarto principal continua com "R95 Monolitico Linho Finensses";
  - o piso do banheiro não mudou.
- **Conferência:** o modelo foi reaberto pela API nativa 2024. Não restou nenhum grupo de cortina ou CT01, e as 148 cenas foram preservadas. `R102_Pisos_conferencia.png` mostra o material de piso em planta.

## Limites
- **Caderno de pranchas:** o caderno LayOut/PDF da R101 não foi refeito e ainda mostra a cortina e o piso antigo.
- **Cor no modelo:** a cor RGB é só para visualização. A compra segue a amostra física da Protécnica Linho.
- **Inspeção visual:** o modelo não foi aberto no SketchUp para olhar as cenas.
- **Interfaces ainda não avisadas:**
  - Elétrica, ELI-R02: comando SP-CT e motor MCT01 da cortina, circuito C04;
  - Iluminação, IL-R07: obstáculo "cortina veludo R17" usado na mira dos spots;
  - `ARQUITETURA_MASTER.md`: CT01 e MCT01.

## Regenerar
```
SU_VERSION=2024 /usr/bin/python3 -I -u _fontes/build_r102.py <saida.skp>
SU_VERSION=2024 /usr/bin/python3 -I -u _fontes/verify_r102.py <saida.skp> verif.json
```
Os scripts usam a cópia local de `su_api.py` em `_fontes/`. O SketchUp 2026 não está instalado; use o 2024.
