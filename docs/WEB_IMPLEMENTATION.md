# Primeira adaptação para navegador

## Decisão técnica

O projeto de origem distribui um executável Linux x86_64 do IKEMEN GO v1.0.0,
com bibliotecas nativas, arquivos SFF, AIR, CNS, CMD, Lua e áudio. Um navegador
não executa esse binário. O motor upstream depende de Go e bibliotecas nativas
(SDL2, FFmpeg, libxmp); um port WebAssembly completo requer adaptar essas
integrações. Referência: https://github.com/ikemen-engine/Ikemen-GO/blob/v1.0.0/BUILDING.md.

O usuário escolheu explicitamente execução integral no navegador, descartando
streaming do jogo Ubuntu. Esta entrega mantém o motor nativo intacto e adiciona
uma implementação TypeScript independente para o subconjunto básico de combate.
Não é uma compilação do IKEMEN para WebAssembly, nem uma implementação geral de
MUGEN/CNS/Lua. A equivalência exata do motor permanece um trabalho futuro.

## Reaproveitamento real

- SFF PNG32 gerado: exportação sem modificar a origem; corte de transparência,
  preservação de origem, flips, offsets e composição em atlas PNG.
- AIR: todas as ações, tempos, Loopstart, caixas Clsn1 e Clsn2 resolvidas pelo
  parser existente `air_geometry.frames`.
- CNS: primeiro HitDef dos 12 normais básicos, incluindo dano, guarda,
  hitpause, hitstun e empurrão. Não há avaliação geral de triggers/controllers.
- `combat.json`: Ki inicial, carga e dano/velocidade/startup/recovery dos quatro
  especiais, custo 1.000 e máximo 3.000 conforme a camada existente.
- SND: WAVs originais de KFM exportados, licenciados e ativados por Web Audio
  após interação. A seleção usa o banco comum, sem importar sons comerciais.
- Cenário Obsidian: as duas camadas do SFF procedural original exportadas.
- Catálogo: 161 entradas, mesmos IDs, quatro jogáveis, mapa de adversários atual.

O exportador inclui SHA256 de AIR e SFF por personagem no manifesto. O arquivo
publicado fica independente dos diretórios nativos em tempo de execução.

## Simulação e interface

Angular gerencia menu, seleção, opções e navegação. Canvas 2D renderiza a arena.
A simulação pura avança a 60 ticks/s, dirigida por um acumulador em
requestAnimationFrame. Não há tráfego por frame, serviços de backend ou acesso
a disco durante o combate. Recursos são carregados por HTTP estático antes da
luta. Áudio também é carregado antes da primeira partida.

As caixas de colisão são transformadas pela posição e direção de cada lutador.
Colisões de normais, projéteis e defesa são calculadas localmente. Comandos de
meia-lua usam um histórico curto de direções relativas ao lado. O atalho D/Y é
uma adição explícita desta versão, remapeável. Não há replay nem promessa de
compatibilidade de replay ou determinismo entre engines/plataformas diferentes.

Round: 99 segundos, 1.000 HP, duas vitórias encerram a partida; empate repete
sem ponto. Ki e vida reiniciam a cada round. IA local simples com PRNG fixo,
sem serviço externo. Blur/aba oculta pausa e limpa teclas. Controles web são
armazenados sob `dbz-web-controls-v1`; `engine/save/config.ini` não é escrito.

## Diferenças conhecidas / limites

- Não interpreta todos os estados, comandos, triggers ou controllers KFM.
- Throws, supers KFM, cancels/combos específicos, juggling e recoveries completos
  não foram portados. O power KFM não é implementado; o Ki DBZ está implementado.
- HitDefs múltiplos e reposicionamentos condicionais de alguns normais foram
  simplificados para um contato por execução e primeiro conjunto de parâmetros.
- Física, prioridades simultâneas, pushboxes, knockdown e guard stun são
  adaptações simples; não se afirma paridade de frame data ou equilíbrio.
- IA nova e simplificada, não é a IA Lua/CNS do motor original.
- Câmera fixa e apresentação/HUD/menu web próprios; não executa screenpack Lua,
  zoom/parallax/câmera ou telas do IKEMEN com equivalência pixel a pixel.
- Efeitos de contato são desenhados no Canvas. Sprites e áudio herdados continuam
  provisórios; qualidade visual/audível e jogabilidade precisam de revisão humana.
- Desktop com teclado; sem touch/gamepad, autenticação, online, ranking ou backend.
- Acesso por HTTP(S) é necessário para carregar assets; abrir index.html via
  file:// não é suportado. Não há service worker/instalação offline nesta rodada.

## Validação

`npm test` cobre os 16 pares, colisões, dano por contato, defesa alta/baixa,
Ki, quatro especiais, interrupção sem reembolso, comandos dos dois lados,
rounds/KO/timeout/empate, repetibilidade de inputs e IA até fim de partida.

`npm --prefix web run test:browser` cobre interface real no Chrome headless,
entrada por teclado e renderização, áudio decodificado, pausa em perda de foco,
remapeamento persistente, navegação de catálogo e execução sem novos requests
após carregamento da partida. Evidências automáticas podem ser geradas em
`web/test-results/`. Não substitui duas pessoas jogando.
