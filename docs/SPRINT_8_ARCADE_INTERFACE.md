# Sprint 8 — interface arcade

Branch: `feat/sprint-8-arcade-interface`, criada da referência local limpa
`feat/playable-prototype-consolidation`. Sem merge, publicação ou novo motor.

## Implementação

`./scripts/play.sh` abre o screenpack `engine/data/arcade/system.def` e seu
módulo Lua localizado `engine/external/mods/-dbz-arcade.lua`. A tela inicial
oferece Single Player, Multiplayer Local, Options e Exit. Options chama o menu
nativo do IKEMEN; controles persistentes não são escritos pelo launcher/módulo.
Seleção → VS (100 frames) → luta única em Obsidian Rift → resultado → nova
seleção (confirmar) ou menu (Esc). Empates são explicitamente apresentados.
Esc durante seleção/VS retorna ao menu; durante a luta usa o pause nativo.

Single Player força o outro lutador como adversário e configura `cpuSide[2]`;
o carregador nativo chama `setCom` efetivamente. Multiplayer define ambas as
pontas humanas. Todos os quatro pares são permitidos, incluindo espelhos
usando a paleta disponível. Nos espelhos, a coloração de combate é igual;
os cursores da interface e os lados das barras continuam distintos. Não há torre, campanha ou registro de bloqueados
em select.def. Somente Goku e Vegeta continuam registrados ali.

O módulo adia a instalação do menu até `main.f_start` criar a estrutura nativa.
Antes de cada luta restaura os defaults, redefine seleção/estatísticas/rounds,
reinicializa o conjunto nativo de adversários e passa os dois personagens ao
`launchFight`. O motor continua responsável por rounds, carga, combate, IA,
áudio e pausa. Lua distribuído, executável e arquivos dos lutadores intactos.
`-time` e `-rounds` também são passados ao carregador no fluxo de menu.

## Navegação

Cada jogador usa suas direções e botões configurados no motor. No padrão:

| Ação | P1 | P2 |
| --- | --- | --- |
| Mover cursor | Setas | I/K/J/L |
| Página anterior / seguinte (ações x/y) | A / S | R / T |
| Confirmar (ação a ou Start) | Z ou Enter | F ou Shift direito |
| Retornar | Esc | Esc |

Cada lado possui sua própria grade de 3×4, página e cursor: P1 vermelho e P2
azul, ambos com rótulo. Single Player usa a área direita como retrato ampliado.
Os slots bloqueados recebem foco, mostram `EM BREVE` e rejeitam confirmação
com som de cancelamento. Nomes longos ficam completos na faixa de foco.

## Catálogo e expansão

Fonte declarativa: `assets-source/arcade/catalog.json`. Cada entrada tem id,
character (família), variant, name, portrait, order, available e fighter.
`id` e `(character, variant)` devem ser únicos. Base representa a interpretação
provisória do protótipo, sem afirmar fidelidade a uma versão específica de BT3.
Variantes são slots de catálogo, não transformações de combate.

48 entradas (quatro páginas), duas jogáveis, 46 indisponíveis:

- Página 1: Goku, Vegeta, Gohan, Piccolo, Krillin, Tien, Yamcha, Chiaotzu,
  Trunks, Goten, Gotenks, Vegito.
- Página 2: Raditz, Nappa, Bardock, Broly, Frieza, Cell, Majin Buu, Super Buu,
  Kid Buu, Dabura, Android 16, Android 17.
- Página 3: Android 18, Android 19, Dr. Gero, Captain Ginyu, Recoome, Burter,
  Jeice, Guldo, Zarbon, Dodoria, Cooler, Janemba.
- Página 4: Goku Early, Goku Mid, Goku SSJ, Goku SSJ2, Goku SSJ3, Vegeta Scout,
  Vegeta SSJ, Vegeta SSJ2, Majin Vegeta, Teen Gohan, Ult. Gohan, Trunks Sword.

É um subconjunto inspirado no catálogo BT3, não um inventário completo ou
verificado de todas as formas. Faltam, entre outros, personagens de Dragon Ball,
GT, gigantes, Oozaru, fusões adicionais, filmes e quase todas as transformações
individuais (Frieza/Cell/Buu/Broly/Cooler etc.). Há slots genéricos que ainda
precisam ser reconciliados com as versões precisas do catálogo antes de expandir.
Essa reconciliação e inclusão do restante são pendências futuras explícitas.

Gerar com `python3 scripts/build_arcade.py`. O gerador rejeita duplicações e
referências de combate em slots bloqueados; produz `catalog.lua` e `arcade.sff`.
Para habilitar outro lutador é necessário trabalho futuro de combate, fora desta
Sprint. Não basta mudar um placeholder para disponível.

## Arte, proveniência e limites

Pedra procedural de semente fixa e bustos geométricos originais, gerados com
Pillow e empacotados em SFF v1. Bloqueados usam silhuetas neutras escuras; não
são retratos autênticos de cada personagem. VS reutiliza os bustos Goku/Vegeta.
Pixel-art 320×240, janela padrão 960×720; sem resize de bitmap com suavização.
A ambientação usa pedra, molduras, dourado, vermelho e azul; sem assets MKII/BT3.
Nenhuma imagem de referência comercial veio no anexo; a direção seguiu a
descrição textual. Não houve download de imagens, áudio ou fontes.

O screenpack deriva de IKEMEN1, Ohmga Shironeko (CC-BY 3.0); fonte pequena
`default-3x5.def` credita Gacel (CC-BY 3.0). Fonte `f-6x9.def`, opções e sons
de navegação são os distribuídos pelo motor; avisos/licenças existentes mantidos.
Ver `engine/README.md` e `docs/ASSETS.md`. Não há alegação de fonte arcade
comercial original. API consultada no código oficial do projeto:
https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/script.go ; a integração
é validada contra o binário local v1.0.0, sem atualizar o engine.

## Compatibilidade e validação

`./scripts/play.sh --quick-match` preserva o lançamento direto anterior,
com flags posteriores encaminhadas intactas (inclusive config, inputs e IA).
Os smokes e a captura do spike agora pedem esse modo explicitamente.
`--menu` permanece como alias da execução padrão. Nenhum controle persistente
é sobrescrito. O modo direto continua encerrando o processo ao terminar.

Testes de regras executam o Lua real via liblua5.3, sem reimplementar seleção
em Python. Incluem todos os bloqueados nos dois lados, páginas, wrap, defaults,
espelhos, unicidade, geração reproduzível e encaminhamento de argumentos.
O módulo mantém sintaxe compatível com Lua 5.1/GopherLua do IKEMEN.
`tests/sprint8_graphics.py` requer X11 desbloqueado, injeta teclas, usa config
provisória e verifica preservação byte a byte da configuração persistente.
Evidências e resultados finais: `evidence/sprint8/README.md` e `docs/TESTING.md`.

Aceite humano de estética, navegação, áudio e uso simultâneo do teclado segue
pendente. A execução automatizada não equivale a partidas jogadas por pessoas.
