# Sprint 9 — expansão do elenco

Branch `feat/sprint-9-roster-expansion`, baseada na Sprint 8. IKEMEN GO v1.0.0
preservado; sem merge automático. A configuração local pré-existente em
`engine/save/config.ini` permanece fora da entrega.

## Catálogo e seleção

161 opções de BT3, 14 páginas de 12 slots (última com cinco); quatro habilitadas,
157 bloqueadas. Foram acrescentadas 113 opções e preservados os 48 IDs antigos.
Versão e forma agora são explícitas. Inventário, fontes, reconciliação individual
e decisões: [BT3_ROSTER_AUDIT.md](BT3_ROSTER_AUDIT.md).

`assets-source/arcade/catalog.json` é a fonte da interface; `bt3-reference.json`
registra as versões/formas conferidas. O gerador verifica cobertura exata,
unicidade, ordem, parentesco de formas e disponibilidade das versões certas.
`build_arcade.py` gera os 161 retratos provisórios, catálogo Lua e configuração
de adversários. Os retratos usam desenhos geométricos, cor por família e número
legível; não são imagens comerciais nem retratos finais de cada personagem.
Os nomes completos aparecem na faixa de foco com escala ajustada ao espaço.
A troca de página usa o total de páginas e limita o cursor ao último slot válido,
inclusive na última página parcial; direções continuam com wrap por entrada.

Somente quatro arquivos de combate são registrados no select.def. Multiplayer
permite os 16 pares ordenados e espelhos; bloqueados rejeitam confirmação dos
dois jogadores. Paginação e cursores independentes seguem o contrato anterior.
Espelhos têm a mesma paleta no combate; cursores e lados das barras distinguem P1/P2.

`assets-source/arcade/opponents.json` define o Single Player:

| Jogador | Adversário IA |
|---|---|
| Goku (End, base) | Vegeta |
| Vegeta (End, base) | Goku |
| Piccolo (Early, base) | Freeza |
| Freeza (Final Form) | Piccolo |

O Lua resolve esse mapa, define `main.cpuSide[2]` e entrega a luta ao carregador
nativo, que controla a IA. Não existe redirecionamento dos novos personagens
para Goku/Vegeta. Options e launcher continuam com o comportamento anterior.

## Lutadores e geração

`engine/chars/piccolo` e `engine/chars/frieza` têm DEF/SFF/AIR/CMD/CNS próprios,
com estados e áudio derivados do KFM e seus avisos não comerciais preservados.
A movimentação, normais, defesa, dano, queda/recuperação, vitória/derrota,
rounds e KO usam os contratos compartilhados. Não há novo motor ou transformação.
Goku e Vegeta foram reconstruídos sem alteração dos arquivos versionados.

`build_characters.py` gera os quatro lutadores; `--fighters piccolo frieza`
permite reconstrução incremental. `roster_art.py` produz fontes PNG RGBA e
manifests com hashes, origens e bindings por pose. O pipeline SFF v2 existente
consome essas fontes. Sprites de corpo são procedurais, ajustados às poses e
caixas AIR herdadas. Piccolo tem pele verde, roupa roxa, antenas, orelhas e
silhueta esguia; Freeza final tem corpo branco, detalhes roxos e cauda. Poses e
coreografias são provisórias, sem aceite artístico. Os SFF não são editados à mão.

Cada personagem tem um especial (mesmo comando quarto de lua + soco forte):

| Lutador / especial | Dano | Velocidade | Startup | Recovery após emissão | Ki |
|---|---:|---:|---:|---:|---:|
| Piccolo / Makankosappo | 175 | 8 | 30 ticks | 30 ticks | 1000 |
| Freeza / Death Beam | 120 | 11 | 12 ticks | 20 ticks | 1000 |

Valores em `assets-source/combat.json`. Makankosappo usa espiral amarela/roxa;
Death Beam usa agulha rosa/branca. Ki começa em zero, carrega até 3000 e reseta
por round. O custo é pago uma vez ao entrar; sofrer dano interrompe startup ou
recovery sem reembolso. Antes da emissão, interrupção impede o projétil; depois
da emissão, o projétil independente continua. Não há invulnerabilidade nova.
Projéteis podem ser defendidos de pé/agachado, sem dano de chip, conforme o
contrato existente. Não há voo livre, técnicas extras ou transformações.

## Validação e limites

Resultados e evidências: [evidence/sprint9/README.md](../evidence/sprint9/README.md).
PASS: validação dos quatro lutadores, 41 testes automatizados, 20 partidas de
seleção/IA, duas partidas completas de combate com Ki/especiais/defesa nos
dois sentidos e KO por normais dos dois novos lutadores, e navegação gráfica
da página 14. Nenhuma mudança nos controles persistentes.
Os testes estruturais cobrem os quatro SFF, todos os bindings AIR, hashes e
colisões; testes Lua reais cobrem bloqueados, 16 pares, quatro adversários IA,
paginação, handoff e encaminhamento do launcher. Os smokes X11 usam configurações
temporárias e teclas injetadas; não constituem playtest humano.

Aceite humano de arte, áudio, ritmo, equilíbrio, contato, teclado simultâneo e
usabilidade permanece pendente. Não se afirma equivalência aos movesets de BT3.
Próximo passo recomendado: jogar o checklist com duas pessoas e revisar apenas
problemas reproduzíveis antes de aprovar a apresentação. Não iniciar outra Sprint.
