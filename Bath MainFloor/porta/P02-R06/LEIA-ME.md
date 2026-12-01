# Porta P02 · R06 (01/12/2026)

Proposta azul com visor circular de vidro aramado, nas medidas da planta base (COMPAT-PB R00, CPB-04).

- **Vão 700 × 2103**, folha **694 × 2088 × 40** (mesma convenção da R04: folha = vão − 6 mm).
- **Abre para dentro do banheiro, sentido horário** visto em planta; dobradiças no batente **norte** (lado da bacia). Complemento de parede de 0,10 no lado sul.
- Visor Ø400, eixo a 1550 do piso, centrado na folha. Vidro aramado 6 mm.
- Ferragens em **níquel escovado**. Puxador de 300 mm **nas duas faces** (novo: quem está dentro precisa puxar), tranqueta interna, 3 dobradiças.
- A folha encosta na bacia por volta de 89° (estimativa pela CPB-04, ±10 cm): **batedor ou limitador para parar a ~85°**, sem furar a impermeabilização.
- Cor desenhada: **Suvinil Estrela Intensa R671** (P1). Alternativas (Suvinil e Coral) e cor sob medida na pasta `../2026-12-01_Paleta_Porta_Suvinil_Coral`.

Arquivos: `Pranchas_P02_R06_A3.pdf` (elevações 1:10, planta do giro 1:10, especificação) com PNGs, `Especificacoes_R06.json`, `_fontes/gerar_porta_r06.py` (lê a cor da paleta).

**Pendências:** vão real e tipo de batente (0,70 entre alvenarias com batente embutido, ou ~0,77–0,78 se o batente for comum); modelo da bacia; cor final por amostra física; modelar a paginação peça a peça do Gouache no complemento de parede (no R100 ele está com o material liso). R04/R05 em `_Old` ficam como histórico.

## Integração no R100 (01/12/2026)
`2026-11-27_R100/MaxHaus_R100.skp` atualizado em lugar pelo `_fontes/integrar_r100.py`: grupo novo da porta R06 (com complemento, verga, retorno norte, perfil 700 e arco de giro); porta, retornos e perfil antigos ocultados e renomeados "SUBSTITUIDO R06". Backup em `2026-11-27_R100/_backup/`. Conferido por reabertura via SDK 2024 (`Integracao_R100_Verificacao.json`); sem conferência visual no aplicativo.
