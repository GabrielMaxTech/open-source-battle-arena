# Demonstração Goku × Vegeta

Usar Linux x86_64 com desktop X11 desbloqueado, OpenGL e saída de áudio ativa.
Na raiz do repositório:

```bash
./scripts/play.sh --quick-match -rounds 2 -time 99
```

Inicia Goku × Vegeta, dois humanos, áudio habilitado e primeira dupla de
entradas; duas vitórias encerram a partida. Esc sai. Não requer Blender,
reconstrução de sprites ou instalação de Go. Para configurar controles,
usar `./scripts/play.sh` → Options. O novo fluxo arcade abre por padrão,
com seleção e VS; veja [Sprint 8](SPRINT_8_ARCADE_INTERFACE.md). O launcher não regrava controles personalizados.
Os padrões abaixo só se aplicam se o jogador não os personalizou.

| Ação | P1 Goku | P2 Vegeta |
| --- | --- | --- |
| Mover / pular / agachar | Setas | J/L / I / K |
| Socos fraco / forte | A / S | R / T |
| Chutes fraco / forte | Z / X | F / G |
| Carga de Ki | Segurar Z+X | Segurar F+G |
| Especial na posição inicial | ↓, ↓+→, →+S | K, K+J, J+T |
| Defesa | Trás; baixo+trás para baixa | Igual, relativo ao adversário |

Ki inicia em zero, máximo 3.000; especial custa 1.000, exige chão e ausência de
projétil próprio. Inverta direções após trocar de lado. Power KFM é separado.
Demais golpes e cancelamentos: [COMMANDS.md](COMMANDS.md).

## Avaliação por pessoas — pendente

Reservar 15–20 minutos com duas pessoas. Marcar cada item como aprovado,
reprovado ou não avaliado; anotar sintomas e evidência. Testes automatizados
não preenchem este checklist.

- [ ] Inicialização direta, personagens/cenário corretos, áudio audível sem cortes;
  volumes confortáveis, sem travamento durante a partida.
- [ ] Ambos movem, pulam, agacham, viram e defendem alto/baixo nos dois lados.
- [ ] Socos/chutes em pé, agachados e aéreos respondem; testar teclas simultâneas
  e ghosting. Registrar comandos perdidos e sensação de atraso.
- [ ] Carga é interrompida por golpe; aura desaparece; especial sem Ki não sai;
  custo, limite, dano, guarda e medidores são compreensíveis para ambos.
- [ ] Disparos em ambos os sentidos, bloqueio e disparos simultâneos têm resposta
  visual coerente; contato/alcance e recuperação parecem justos.
- [ ] Ritmo permite aproximar, atacar, defender e punir; registrar loops dominantes
  e pausas excessivas, sem tentar rebalancear durante esta avaliação.
- [ ] Idle, caminhada, golpes, dano e quedas são legíveis; registrar deslizamento,
  saltos de pose, inversões, sobreposições e falhas de contato. Arte provisória aceita?
- [ ] HUD, Ki versus power, efeitos, cenário e mensagens de vitória são legíveis.
- [ ] Concluir partidas 2–0 e 2–1 por KO; conferir vida, Ki zero, posição e tempo
  no novo round, placar e encerramento após duas vitórias.
- [ ] Conferir timeout com vidas diferentes e empate com vidas iguais; registrar
  resultado/round adicional e saída com Esc. Reabrir e repetir uma partida com áudio.

Registro: data ___; avaliadores ___; commit (`git rev-parse HEAD`) ___;
SO/GPU/teclado/áudio ___; controles personalizados ___; placares ___;
itens reprovados ___; evidências ___; bloqueia demonstração? ___;
decisão humana (aprovar / aprovar com ressalvas / reprovar) ___ .

Se áudio impedir inicialização, comparar uma execução com `-nosound` e registrar
ambos os resultados. A execução silenciosa não aprova a demonstração com áudio.
Problemas reproduzíveis que impeçam iniciar, controlar ou terminar a luta são
bloqueantes; polimento artístico continua como pendência separada.
