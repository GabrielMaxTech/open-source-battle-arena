# Estado do protótipo — 19/10/2026

## Atualização Sprint 11

Branch `feat/sprint-11-audiovisual-foundation`: carregamento corrigido no
screenpack com captura X11 real; importadores de retratos por ID, cenário em
camadas, piloto isolado de Goku e banco/mapeamento de áudio. Formatos e comandos
em [AUDIOVISUAL_IMPORT.md](AUDIOVISUAL_IMPORT.md); entrega, evidências e limites
em [SPRINT_11_AUDIOVISUAL_FOUNDATION.md](SPRINT_11_AUDIOVISUAL_FOUNDATION.md).

49 testes automatizados e validação estrutural dos quatro lutadores PASS;
quatro partidas Single Player reais X11, áudio habilitado e controles
persistentes preservados. Smoke X11 de Ki, especiais, defesa, rounds e KO
PASS após repetição isolada; detalhes e limite de temporização na entrega.
Nenhuma nova arte/áudio externa aprovada ou ativada:
fontes atuais continuam fallback. Retratos, arena, model sheet/animações de
Goku e revisão sonora/humana pendentes. Sem merge ou início de outra Sprint.

## Atualização Sprint 10

Branch `feat/sprint-10-visual-fixes`: composição limpa dos retratos Piccolo/Freeza,
numeração na moldura, introdução idle sem objetos KFM e retratos HUD com
geometria própria. Quatro lutadores e 161 slots preservados. Contrato de assets
em [ART_ASSET_CONTRACT.md](ART_ASSET_CONTRACT.md); entrega e limites em
[SPRINT_10_VISUAL_FIXES.md](SPRINT_10_VISUAL_FIXES.md). Sem merge automático.

## Atualização Sprint 9

Branch `feat/sprint-9-roster-expansion`. Catálogo BT3 reconciliado com 161 opções
em 14 páginas: quatro lutadores jogáveis (Goku, Vegeta, Piccolo Early e Freeza
Final Form), 157 bloqueados. Os 48 IDs anteriores foram mantidos e 113 opções
acrescentadas; versões, formas e famílias estão explícitas.

Piccolo e Freeza têm arquivos próprios, arte procedural original e especiais
Makankosappo/Death Beam sobre a infraestrutura compartilhada. Single Player usa
o mapa declarativo Goku ↔ Vegeta e Piccolo ↔ Freeza IA; Multiplayer aceita 16
pares e espelhos. A navegação trata a última página parcial sem pulá-la.
Goku/Vegeta, launcher e executável IKEMEN v1.0.0 permanecem intactos. Controles
locais pré-existentes preservados fora do commit.

Validação estrutural dos quatro lutadores e 41 testes automatizados: PASS.
22 partidas reais X11: 20 na matriz de seleção/IA e duas de combate, com Ki,
especiais nos dois sentidos e KO por normais de cada novo lutador. Última página
parcial e controles persistentes também verificados no desktop.
Resultados gráficos e limites: [entrega Sprint 9](SPRINT_9_ROSTER_EXPANSION.md)
e `evidence/sprint9/README.md`. Não há aceite artístico ou playtest humano;
próximo passo é revisar os quatro lutadores com duas pessoas, sem iniciar
automaticamente a Sprint seguinte.

## Atualização Sprint 8

Branch atual: `feat/sprint-8-arcade-interface`. Entrada padrão agora abre o menu
arcade com Single Player, Multiplayer Local, Options e Exit. Catálogo paginado
de 48 entradas, Goku/Vegeta habilitados; VS e resultado integrados ao motor.
Modo anterior: `./scripts/play.sh --quick-match`. Combate e controles preservados.
Veja [entrega Sprint 8](SPRINT_8_ARCADE_INTERFACE.md) para arquitetura, catálogo,
proveniência e pendências; evidências em `evidence/sprint8/`. Validação estrutural
e 39 testes passaram; sete partidas reais cobrem os seis pares/modos e um
vencedor, com controles persistentes intactos. Regressão gráfica completa
(quick-match, KO, áudio, Ki, especiais e lados invertidos): PASS. Aceite humano pendente.

## Registro da base consolidada


Versão: consolidação jogável de Goku × Vegeta, IKEMEN GO v1.0.0 Linux x86_64.
Branch: `feat/playable-prototype-consolidation`. Arte e combate da Sprint 7
preservados; aceite humano pendente. Executável: `engine/Ikemen_GO_Linux`;
entrada portátil: `./scripts/play.sh -rounds 2 -time 99`, com áudio habilitado.
Roteiro, controles e formulário de aceite: [DEMO_CHECKLIST.md](DEMO_CHECKLIST.md).

## Base e decisões

Referências locais inspecionadas (sem fetch/publicação remota nesta etapa):

| Referência | Commit | Uso |
| --- | --- | --- |
| feat/sprint-7-animation-quality | d7d3236 | Base funcional do combate e arte atual |
| spike/3d-to-2d-walk | 59f1bd8 | PoC Blender isolada, reutilizável |
| spike/3d-to-2d-art-validation | 36bfd3e | Ponto de criação da branch; preserva ambas as PoCs |

A referência atual descende da Sprint 7. A comparação de Goku/Vegeta, binário,
launcher, select.def e combat.json não apresenta diferenças contra ela; os
scripts e testes existentes também não foram substituídos pelos spikes (somente
scripts/spike3d foi acrescentado). Assim se preserva a base funcional e os
experimentos sem merge ou migração dos lutadores. O menu continua com os
personagens atuais; PoCs não entram no fluxo normal de demonstração.

Blender permanece em `scripts/spike3d/`, fontes em `assets-source/spike3d*`,
lutadores isolados em `engine/chars/spike3d*` e evidências em `evidence/spike3d*`.
As decisões e instruções permanecem em [spike técnico](SPIKE_3D_TO_2D.md) e
[validação artística](SPIKE_3D_TO_2D_ART_VALIDATION.md). NO-GO para ampliar produção
artística com os recursos atuais; não repetir renderização/investigação neste marco.
Nenhum novo personagem, animação, transformação, alteração de motor ou refatoração.
Avisos KFM e licenças preservados; uso não comercial conforme os avisos existentes.

## Validação desta consolidação

- `python3 tests/validate.py` e `python3 -O tests/validate.py`: PASS; 861 sprites,
  670 frames AIR, 604 frames herdados alinhados por personagem; hash do motor fixado.
- `python3 scripts/audit_animations.py --complete`: PASS; 637 bindings por
  personagem, sem ações essenciais ausentes. Não aprova coreografia/qualidade humana.
- `python3 -m unittest discover -s tests -p 'test_*.py' -v`: PASS, 31 testes.

Resultados de reconstrução e execução gráfica: ver atualização em
[TESTING.md](TESTING.md) e evidências em `evidence/consolidation/`.
Reconstrução idêntica ao versionado; regressão X11 completa aprovada em 214,70 s,
incluindo dois KOs com áudio, teclas, Ki/projéteis e ordem inversa dos lutadores.
RSS máximo abaixo de 347 MiB. Os arquivos históricos de teste foram restaurados.
A tentativa gráfica no sandbox não acessou X11; execução no desktop autorizada.
Os smokes injetam teclas e validam telemetria; não constituem partida por pessoas.

## Pendências e próximo marco

**Bloqueantes técnicos identificados: nenhum nos cenários testados.** Nenhuma
correção de código necessária. O bloqueio para declarar aceite final é a sessão
humana ainda não realizada; não há comprovação de qualidade audível ou equilíbrio.

Aceite humano obrigatório: resposta dos comandos, ghosting, ritmo, balanceamento,
qualidade audível, animações/contato e apresentação; partidas 2–0 e 2–1, empate
e timeout. Caminhadas e coreografias continuam provisórias. Não há correção de
combate autorizada apenas por preferência estética ou teste humano ainda ausente.

Próximo marco: executar e registrar o checklist com duas pessoas no hardware da
demonstração; priorizar somente bloqueantes reproduzíveis e correções pequenas.
Se aprovado, congelar essa versão para demonstração. Expansão artística,
transformações ou mudanças amplas exigem nova decisão de escopo. Sem merge
automático; esta entrega é uma branch com commit local.
