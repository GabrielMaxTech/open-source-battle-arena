# Sprint 10 — correções visuais

Branch `feat/sprint-10-visual-fixes`, baseada na referência local
`feat/sprint-9-roster-expansion`. Sem merge ou alteração do IKEMEN GO v1.0.0.
Configuração personalizada preexistente em `engine/save/config.ini` excluída.

## Causas e correções

- Seleção: `build_arcade.py` desenhava o busto genérico (com cabelo de Vegeta)
  antes de colar Piccolo/Freeza com máscara alpha. A transparência revelava o
  corpo anterior, também nas formas bloqueadas dessas famílias. O canvas agora
  é reinicializado antes da composição específica. Não era acúmulo de PNG nem
  ordem dos animDraw: os pixels extras estavam gravados no próprio SFF.
- Números: removidos dos bitmaps de todos os 161 slots. O Lua desenha o número
  ao lado da miniatura e acima do retrato ampliado. VS/resultado não carregam
  número embutido na imagem. Bloqueados continuam provisórios e identificados
  por nome/forma; não foi produzida arte definitiva.
- Introdução: o estado 191 herdava a coreografia de quebra de madeira do KFM.
  Seus Explods 191/192 eram preenchidos pelo gerador com corpos provisórios,
  causando figuras flutuantes/deslocadas. Substituído por espera de 30 ticks,
  animação idle atual, velocidade zero e retorno ao estado 0. Estado 191 fica
  disponível para futuras introduções específicas. Golpes/IA não foram alterados.
- HUD: os sprites 9000 usavam corpo/canvas e origem de combate, inclusive
  320×320 nos novos lutadores. Agora são derivados da pose idle atual,
  dimensionados em canvases próprios 25×25 e 48×48, origem (0,0). Nenhum
  sprite de combate válido foi ocultado e nenhuma camada do motor foi mudada.
- Importação: manifests artísticos de Piccolo/Freeza deixam de ser sobrescritos
  quando `generator` não é o gerador procedural. Contrato de produção em
  [ART_ASSET_CONTRACT.md](ART_ASSET_CONTRACT.md).

## Validação e limites

As sete capturas mencionadas não foram anexadas à conversa. Foram consultados
código, documentação e evidências existentes em `evidence/sprint9/`.
As verificações executadas e as capturas novas estão registradas abaixo. Smokes com teclas injetadas não equivalem a playtest humano.

- `python3 scripts/build_arcade.py` e `python3 scripts/build_characters.py`:
  assets reconstruídos pelos geradores, sem edição manual de SFF.
- `python3 tests/validate.py`: PASS nos quatro lutadores (861 sprites,
  670 frames AIR, 604 poses alinhadas por lutador) e hash IKEMEN fixado.
  Retratos HUD agora têm verificação própria de origem e dimensões.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 43 testes PASS.
  Inclui comparação integral dos pixels de todos os retratos Piccolo/Freeza
  com a composição esperada, introdução sem Explods, navegação dos 161 slots,
  bloqueados nos dois lados, handoff/IA e 16 pares locais no Lua real.
- `python3 tests/sprint10_graphics.py`: PASS, quatro partidas Single Player
  reais, nomes/IA verificados na telemetria, sete capturas X11 de seleção,
  introdução e combate. O roteiro reutiliza as salvaguardas da Sprint 8;
  configuração descartável, sincronização de fases via probe e saída normal.
- Tentativas iniciais corrigidas no roteiro: captura por tempo fixo pegava
  carregamento; sequência de saída assumia cursor no modo local. Só a execução
  final e suas imagens foram mantidas. Nenhuma alteração de motor para testes.

Evidências compactas: `evidence/sprint10/validation.txt`, `result.json`,
`flow.log`, `engine.log` e PNGs. As capturas foram inspecionadas: retratos sem
corpo genérico por trás, introdução com poses atuais e retratos HUD pequenos.
Lutadores saltando durante a fase ativa são sprites de combate válidos e podem
cruzar a área das barras; não foram ocultados artificialmente.

## Pendências

Revisão humana da arte, controles simultâneos e áudio segue pendente; não houve
partida jogada por pessoa. Sem acesso às sete imagens originalmente citadas,
não há comparação individual antes/depois dessas imagens. A matriz de 16
pares em desktop permanece evidência histórica da Sprint 9; nesta Sprint foi
coberta por testes Lua e quatro partidas Single Player. Nenhuma atualização de
arte definitiva, transformação, novo lutador, Blender, merge ou Sprint seguinte.

Regressão adicional final: `python3 tests/sprint2_smoke.py --fighters piccolo
frieza --ko-finish --output evidence/sprint10/beams`: PASS no motor real,
Ki até 3000, custo 1000, projéteis, dano/defesa, medidores, reset e KO por
normais. Trace, resultado e uma captura em `beams/`; oito capturas no total.
Comparação RGBA dos SFF contra a referência: somente 9000,0 e 9000,1 mudaram
nos quatro lutadores; todos os sprites de combate preservados byte a byte nos
pixels decodificados. O SHA256 dos controles persistentes permanece
`5b0087589c7acafe6ff1ee01da614f2936a9c9cc6ccb50ef5296e262f0d49af2`.
