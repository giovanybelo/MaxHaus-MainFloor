# MaxHaus 81 — Automação, persianas e som (conversa de 07/12/2026)

Exportado do chat com o Claude para continuar no Claude Code.
Obra: MaxHaus Mobi · Apto 81 Duplex · Bloco I · Main Floor · Rua João Baldinato, 109 · Vila Suzana · São Paulo/SP.
Cliente: Giovany Belo do Nascimento.

> Status: **estudo, nada comprado.** Decisões abertas estão marcadas como PENDENTE.

---

## 0. Contexto vindo do Drive (projeto existente)

Fontes no Drive: `CONTEXTO_COMPARTILHADO.md` e caderno `2.2 Electric/2026-12-02_ELI-R03_A3_MAXCASA` (ELI-00 a ELI-13).

- **01/12 — decisão do usuário:** sem automação Crestron. Todo comando fica local, na parede. Neutro em todas as caixas de comando (exigido pelos dimmers LED).
- **Dimmers previstos:** Legrand Pial Plus+ 611037 / 611039. São giratórios, **não conectados**: não entram no Apple Home como estão.
- **Persianas no projeto (ELI-13):** J01–J05 com comando local no montante de cada janela, motor 127 V no topo, J06 opcional. A integração ao Apple Home fica para depois. Há ~24 m de cabo PP 4×1,5 previstos.
- **Material das persianas (30/11):** Ipê/Tauari em tom noz.
- **Ar-condicionado:** AC-S (sala de TV) e AC-Q1 (quarto) ficam costas com costas na divisória. O AC-Q4 fica no Quarto 2, na parede do banheiro.
- **Rack técnico:** CT-TV, no móvel da sala de TV, com TUE BT-TV no C10. A rede Cat6 sai em estrela a partir dele.
- **Caixa S-H1 (4×4):** já está com os 6 módulos ocupados. Um módulo smart pode precisar ir no forro.
- **Forro:** o forro antigo da sala foi retirado. A sala fica com teto de concreto aparente. Há perfilado/eletrocalha preto 38×38 com tampa previsto onde houver cabo aparente.
- **Regra do usuário:** nada de marcenaria sem ordem explícita.

---

## 1. Persiana romana existente — identificação

Etiqueta no trilho (2 etiquetas do mesmo pedido):

| Campo | Valor |
|---|---|
| Produto | CORTINA ROMANA MOTOR — REQUINTE BK 7508 (provável tecido: linha Requinte, blackout, cor 7508) |
| Cliente (revenda) | DECORA CORTINAS E TAPETES |
| Pedido | 553935 · emissão 10/06/2019 · entrega 18/06/2019 |
| Medidas | LAR 2,68 × ALT 2,15 m · instalação no teto |
| Tubo | TUBOCTA 2,58 m (tubo octogonal → motor tubular) |
| Tensão | 110 V |
| Acessórios | Acessórios de romana motor marfim · base chata marfim · sem fita decorativa |
| Código | (AMT-36) AMORIM — provável código de vendedor/representante, não do motor (palpite) |
| Barcode | 80209511 |

- A etiqueta **não** informa a marca nem o modelo do motor, e o fabricante não foi identificado pela web.
- **Para descobrir:** ler o adesivo no corpo ou na cabeça do motor, ligar para a Decora com o pedido 553935, ou ver a marca no controle remoto.
- **Palpite não confirmado:** Somfy era o mais comum em romanas motorizadas no Brasil em 2019.
- **Informação do usuário:** existem **5 persianas** iguais a essa. O motor tem cabo de alimentação, mas **só funciona por controle remoto** (receptor de rádio interno). **Sem fios separados de sobe/desce.**

---

## 2. Arquitetura de automação proposta: Matter + Apple Home

O Matter permite usar Apple Home, Alexa e Google ao mesmo tempo, com instalação e programação feitas pelo próprio usuário.

```
HomePod / Apple TV (central do Apple Home)
        │
   Apple Home  ── Alexa / Google via Matter
   ┌────┼────────────────┐
 Luzes  Persianas       Ar-condicionado
 Shelly Shelly 2PM Gen4 SwitchBot Hub 3
 Dimmer (modo cover)    (1 hub por cômodo com AC; Hub Mini Matter nos extras)
 Gen4
   └── teclas Pial Plus+ (pulsador) na parede, comando local mantido
```

- **Central:** o Apple Home precisa de HomePod ou Apple TV para automações e acesso remoto.
- **Luzes:** trocar o dimmer giratório Pial Plus+ por um **pulsador Pial Plus+ (ex. 611013)** com **Shelly Dimmer Gen4** (Matter) escondido atrás. Testar com as lâmpadas GU10 escolhidas.
- **Persianas com motor de fio sobe/desce:** **Shelly 2PM Gen4** em modo Cover, com Matter e posição em %. Dimensões 37×42×16 mm, cabe em caixa padrão.
- **AC por infravermelho:** **SwitchBot Hub 3** (certificado Works with Apple Home), que leva o IR para o Matter. O IR exige visada, então AC-S, AC-Q1 e AC-Q4 precisam de um hub cada.

### Alternativas avaliadas
- **Legrand Living Now / Matix Go (Netatmo, app Home+Control):** é a linha conectada da Legrand no Brasil, com dimmer, persianas e tomadas. Compatível com Apple Home, Alexa e Google. Mais premium e mais cara.
- **Sonoff Orb-RBS / MINI-RBS:** interruptor e módulo de persiana com Matter. Mais barato que o Shelly.
- **Positivo Casa Inteligente / Novadigital (Tuya):** baratos e fáceis de achar (o Smart Controle Universal IR custa ~R$ 100–139). Só Alexa e Google, **sem Apple Home nativo**.
- **Crestron:** não recomendado (ver seção 5).

### Ligação do Shelly Dimmer Gen4 atrás do pulsador
1. Desligar o disjuntor (ou chamar um eletricista).
2. A caixa precisa ter fase, neutro e retorno para as lâmpadas.
3. Fase → L, neutro → N, retorno da luz → O.
4. O pulsador Pial Plus+ só envia comando: um lado na fase, o outro no SW1. Ele não leva carga.
5. Encaixar o Shelly no fundo da caixa, atrás do módulo.
6. No app Shelly: entrada em modo "botão" (momentâneo) e calibração com as lâmpadas.
7. Adicionar ao Apple Home pelo código Matter.

### Ligação do Shelly 2PM Gen4 (persiana, só para motor com fio de sobe/desce)
- **Motor com fio:** 4 fios — azul (neutro), verde-amarelo (terra), marrom e preto (sobe/desce).
- **Ligação:** L = fase · N = neutro · O1 = sobe · O2 = desce · terra direto no motor.
- **Comando:** SW1 e SW2 em dois pulsadores Pial Plus+ (sobe e desce).
- **App:** modo Cover/Persiana, depois calibração.
- **NUNCA** ligar dois comandos em paralelo no mesmo motor: a fase nos dois fios ao mesmo tempo queima o motor.
- Motor de 110 V funciona normalmente em rede de 127 V.

---

## 3. Persianas — situação atual e decisão

- Os motores atuais são **só rádio**, então o Shelly não serve para eles.
- O usuário quer trocar **romana → horizontal de madeira**, aproveitando o motor. **Avaliação: não dá.**
  - A horizontal de madeira sobe/desce **e gira as lâminas**: precisa de outro trilho, outro mecanismo e outro motor.
  - Uma madeira de 2,68 × 2,15 m é bem mais pesada que tecido. O motor da romana dificilmente aguenta, e é comum o fabricante dividir em 2 peças nesse tamanho.
- **Recomendação:** comprar as persianas horizontais de madeira (Ipê/Tauari tom noz, como no projeto) **já com motor novo**:
  - com fio de sobe/desce (para Shelly 2PM Gen4), **ou**
  - com Matter/Zigbee nativo.
- **Se alguma romana ficar:** identificar o protocolo do controle (Somfy RTS → TaHoma; rádio genérico 433 MHz → ponte RF) a partir de uma foto do controle.
- **PENDENTE:** foto do controle remoto atual · escolha do fabricante da persiana de madeira · tipo de motor.

---

## 4. Som — caixas existentes

### Inventário (fotos de 07/12)
- **Caixas LHT / Loud** ("Loudspeaker for Home Theater", 8 ohms), passivas, de embutir, com divisor de frequência.
  - Uma é tipo central (2 woofers + tweeter).
  - Outra é uma caixa de madeira com woofer TW Series e tweeter (caixa comum, não sub).
- **Quantidade:** 5 na sala + subwoofer + 3 no quarto.
- **Subwoofer:** **ativo** (informação do usuário).
- **Fiação no forro:** **não existe mais** e o usuário **não quer manter**. O forro foi retirado. A posição antiga das 3 caixas do quarto é desconhecida.

### Caminhos avaliados
- **A. Sem fio de verdade — RECOMENDADO.** Vender as LHT e trocar por caixas com Wi-Fi, que só precisam de tomada.
  - **Apple:** Apple TV 4K + HomePods (a Apple anuncia o par Apple TV + HomePod como seu melhor surround). AirPlay, Siri e Apple Home nativos.
  - **Sonos:** soundbar + Sub + traseiras. AirPlay 2 e Alexa.
  - O sub ativo atual não entra (HomePod e Sonos não usam sub de outra marca).
- **B. Híbrido.** Receiver no rack CT-TV + 3 caixas frontais junto da TV (cabos curtos) + kit de surround sem fio para as 2 traseiras (só tomada perto da caixa). Aproveita as LHT e o sub ativo. Se algum cabo precisar passar, usar o perfilado preto aparente já previsto. As LHT precisam de uma caixa acústica para ficar fora do teto.
- **C. Amplificador com AirPlay ao lado de cada par** (ex.: WiiM Amp, Sonos Amp), na tomada, com cabo curto. Bom para o quarto, só música.

**Sugestão:** caminho A na sala e no quarto (par estéreo no quarto). Vender as LHT e o MC3.
**PENDENTE:** escolher entre Apple (Apple TV + HomePods) e Sonos para a sala, com preços no Brasil.

---

## 5. Crestron existente

- **Processador:** Crestron **MC3** (série 3), PN 6504278, SN 11498022, Windows Embedded CE 6.0, fonte PW-2420RU, montado no México.
  - Descontinuado e sem atualizações de firmware/segurança desde ~2023.
  - O Crestron Home OS só roda em processadores 4-Series (CP4-R, MC4-R, PC4-R, DIN-AP4-R), então o MC3 não roda.
- **Tela de parede:** Crestron com 10 botões (TODAY, DAY ◀▶, TIME ▲▼, CLOSE, MORE, ▲▼, SELECT). Registrada no Drive como Isys 3,6" (provável TPS-4L, descontinuada). Ela só faz o que o MC3 estiver programado para fazer.
- **Não há dimmer Crestron na casa.** A foto que parecia "dimmer" é o processador MC3. Hoje o Crestron não controla nenhuma luz.
- **Para integrar:** seria preciso o programa SIMPL original e um programador certificado criando uma ponte sob medida para Apple/Alexa/Google. Fica caro, depende de terceiros e trava a casa num equipamento sem suporte.
- **Recomendação:** aposentar o MC3 e a tela e **vender** (há mercado de usados).

### Substituto da tela de parede
- **Apple HomeView:** tela de 7", versões de mesa e de parede, US$ 299 nos EUA (lançada em 13/11/2026). Funciona com Matter e Apple Home, controla luzes, persianas, termostato e câmeras. A versão de parede usa suportes Schneider Home vendidos à parte (a partir de US$ 59,95). **Não está à venda no Brasil**, teria que ser importada.
- **iPad fixo na parede** com o app Casa: alternativa disponível no Brasil.

---

## 6. Pendências consolidadas

- [ ] Foto do controle remoto das romanas (marca/protocolo).
- [ ] Definir fabricante e motor das persianas horizontais de madeira (com fio sobe/desce ou Matter nativo).
- [ ] Escolher o sistema de som da sala: Apple TV + HomePods × Sonos (pedir comparação com preços no Brasil).
- [ ] Quarto: par estéreo sem fio (HomePod ou Sonos).
- [ ] Confirmar o modelo dos aparelhos de AC (se tiverem Wi-Fi nativo, o hub IR pode ser dispensável).
- [ ] Trocar os dimmers giratórios Pial Plus+ por pulsador + Shelly Dimmer Gen4 (testar com as GU10).
- [ ] Ver espaço na S-H1 (6 módulos ocupados). Se não couber, Shelly no forro perto das luzes.
- [ ] Central do Apple Home (HomePod mini / Apple TV 4K).
- [ ] Tela de parede: HomeView importada × iPad.
- [ ] Vender MC3, tela Crestron e caixas LHT (se seguir o caminho A).
- [ ] Atualizar a ELI-13 (persianas) e a ELI-07 (composição dos comandos) com as decisões acima, quando fechadas.

---

## 7. Fontes consultadas

- SwitchBot Hub 3 — https://www.switch-bot.com/products/switchbot-hub-3
- SwitchBot Hub 3 certificado Works with Apple Home — https://9to5mac.com/2025/07/01/switchbot-hub-3-gains-works-with-apple-home-certification/
- SwitchBot: IR para Matter — https://ca.switch-bot.com/pages/Matter
- SwitchBot: Matter no Apple Home (exige HomePod/Apple TV) — https://support.switch-bot.com/hc/en-us/articles/28615495530519
- Shelly 2PM Gen4 — https://www.shelly.com/it/products/shelly-2pm-gen4
- Shelly Matter (inclui Dimmer Gen4) — https://www.shelly.com/es/collections/matter
- Shelly 2PM Gen4 (dimensões, instalação atrás do interruptor) — https://www.domadoo.fr/pt/zigbee-devices/8186-shelly-2-pm-gen4-modulo-de-comutacao-duplo-com-wi-fi-zigbee-e-matter-com-medicao-do-consumo-3800238070748.html
- Sonoff Orb-RBS (Matter, persiana) — https://sonoff.tech/pt-br/products/sonoff-matter-over-wifi-smart-roller-shutter-wall-switch-orb-rbs
- Legrand Living Now (Brasil) — https://assets.legrand.com/webf/br/catalogues/Br_Pt_cat%20livingnow.pdf
- Acessórios compatíveis com Apple Home — https://www.apple.com/br/home-app/accessories/
- Positivo Smart Controle Universal — https://www.casasbahia.com.br/smart-controle-universal-wi-fi-positivo-casa-inteligente-cobertura-360-alcance-8m-alimentacao-micro-usb/p/1577516002
- Crestron Home OS 4 (só 4-Series) — https://restrepoinnovations.com/blog/crestron-home-os-4-review-elite-pro-dealer.html
- Crestron Home com HomeKit/Alexa/Google — https://www.ravepubs.com/crestron-updates-crestron-home-platform/
- Apple HomeView disponível — https://www.iclarified.com/103494/apple-homeview-smart-display-now-available-for-299
- HomeView: Matter e Apple Home — https://paraibabusiness.com.br/apple-lanca-homeview-a-us-299-com-siri-ai-brasil-fica-fora-da-estreia/
- HomeView/HomePod mini 2 fora do Brasil — https://www.folhape.com.br/economia/apple-amplia-aposta-em-casa-conectada-com-novos-dispositivos-e/518073/
- Apple TV + HomePod surround — https://www.techrepublic.com/article/news-apple-homeview-smart-home-lineup/
- Drive: `CONTEXTO_COMPARTILHADO.md` · `MaxHaus81_ELI-R03_Eletrica_Integrada_A3_MAXCASA.pdf`
