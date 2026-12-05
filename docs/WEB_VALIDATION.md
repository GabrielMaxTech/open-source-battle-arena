# Validação da primeira versão web — 05/12/2026

Resultados automatizados desta rodada:

| Verificação | Resultado |
|---|---|
| `npm run build` | PASS — Angular produção; 170,47 kB JS/CSS antes de compressão |
| `npm test` | PASS — 14 testes de simulação e integridade dos dados exportados |
| `npm run test:browser` | PASS — 3 cenários no Chrome headless, 22,1 s |
| `python3 tests/validate.py` | PASS — 4 lutadores, SFF/AIR e hash do IKEMEN v1.0.0 |
| Comparação com a origem | 2.686 arquivos nativos comparados: nenhum diferente ou ausente |
| Configuração personalizada | SHA256 da cópia e origem idênticos; nenhum controle nativo escrito |

Os cenários de navegador verificaram menu/seleção/paginação, quatro lutadores em
Single Player, par de adversários original, movimento dos dois jogadores,
carga de Ki, especial causando dano, áudio decodificado, pausa/blur, persistência
de remapeamento e layout sem overflow a 390 px. Após carregar uma partida, todos
os requests foram bloqueados: a luta continuou e não gerou novas requisições.
Nenhum erro JavaScript ou request a serviço externo foi observado no cenário de
combate. Capturas de menu, seleção, combate e menu/opções mobile foram geradas
em `web/test-results/` (artefatos locais ignorados pelo Git) e inspecionadas.

Os testes de simulação cobrem os 16 pares e IA até encerramento de partida.
O teste de browser também confirmou o registro de um toque rápido de especial,
que antes podia ser perdido entre dois frames e foi corrigido com retenção da
borda de keydown até o próximo tick.

**Não houve playtest por uma pessoa**, nem avaliação humana de áudio,
balanceamento, fluidez ou equivalência de combate ao IKEMEN. Não foram executados
os testes gráficos nativos X11 nesta rodada. As limitações da adaptação estão em
[WEB_IMPLEMENTATION.md](WEB_IMPLEMENTATION.md).

Um servidor estático foi iniciado em `http://localhost:4280`, somente loopback,
para disponibilizar a compilação local. A porta 4200 estava ocupada por outro
projeto e não foi alterada. Para iniciar novamente, use `scripts/play-web.sh`.
