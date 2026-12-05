# Dragon Ball × Mortal Kombat Arcade — protótipo

Jogo de luta local executável no Ubuntu, usando **IKEMEN GO v1.0.0**.
Estado consolidado, resultados e decisões: [estado do projeto](docs/PROJECT_STATE.md).
Para demonstrar com áudio e dois jogadores: [roteiro e checklist humano](docs/DEMO_CHECKLIST.md).
Goku possui uma primeira sequência orgânica gerada para idle, caminhada, soco,
Kamehameha e dano. Vegeta e as demais ações de Goku mantêm arte provisória.
O combate deriva do Kung Fu Man (Elecbyte). A Sprint 2 acrescenta Ki independente, Kamehameha e Galick Gun, com arte
original provisória e um primeiro ajuste arcade. Aceite humano pendente.

## Executar

```bash
cd /home/manomax/Documents/code/personal/games/DBZ-MK
./scripts/play.sh
```

O menu arcade abre por padrão: **Single Player**, **Multiplayer Local**,
**Options** e **Exit**. Selecione com direções e Z/Enter (P1), F/Shift direito (P2).
Na seleção, A/S e R/T trocam páginas; bloqueados mostram “Em breve”.
Catálogo BT3: **161 opções em 14 páginas**, com **Goku, Vegeta, Piccolo e Freeza
(forma final)** jogáveis; outras 157 opções bloqueadas. Multiplayer aceita todos
os 16 pares, incluindo espelhos. Single Player: Goku ↔ Vegeta e Piccolo ↔ Freeza IA.
Para a luta direta de desenvolvimento: `./scripts/play.sh --quick-match`.
Regras, catálogo e limites: [Sprint 9](docs/SPRINT_9_ROSTER_EXPANSION.md) e
[auditoria BT3](docs/BT3_ROSTER_AUDIT.md).
Não é preciso instalar Go, Blender ou Python packages para jogar.
Requer Linux x86_64, glibc 2.35+, desktop gráfico e OpenGL; bibliotecas de mídia
acompanham o pacote. Áudio usa o dispositivo configurado no sistema.
Se áudio impedir inicialização, teste `./scripts/play.sh -nosound`.

| Ação | P1 | P2 |
|---|---|---|
| Mover, pular, agachar | Setas | J/L, I, K |
| Soco fraco / forte | A / S | R / T |
| Chute fraco / forte | Z / X | F / G |
| Defesa | Segurar direção contrária ao adversário | Igual |
| Carregar Ki (segurar os dois chutes) | Z + X | F + G |
| Especial individual (virado para a direita) | ↓, ↘, → + S | K, K+L, L+T |
| Start | Enter | Shift direito |

Há hitboxes, dano, hitstun, ataques em pé/agachado/no ar, defesa,
barras de vida, cronômetro, rounds e vitória/derrota fornecidos pelo motor e KFM.
Ki começa em 0, vai até 3.000 e reseta a cada round; cada projétil custa 1.000.
Piccolo usa Makankosappo e Freeza usa Death Beam; sprites geométricos originais
e provisórios. Os quatro especiais usam o mesmo comando e custam 1.000 Ki.
A barra fina colorida abaixo da vida indica Ki; a barra power herdada continua
sendo exclusiva do KFM. Inverta as direções quando estiver virado à esquerda.
A arte continua provisória; revisão humana de contatos, proporções e
transições ainda está pendente. Defesa usa direção para trás.

## Desenvolvimento

```bash
python3 scripts/prepare_character_art.py goku
python3 scripts/build_characters.py
python3 scripts/build_arcade.py
python3 tests/validate.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
# Todos os pares de seleção e IA; requer X11 e injeta teclas:
python3 tests/sprint8_graphics.py --roster-expansion
# Piccolo/Freeza, Ki e especiais em ambos os lados; requer X11:
python3 tests/sprint2_smoke.py --fighters piccolo frieza --output evidence/sprint9/beams
# Goku nos dois lados; requer X11 e injeta teclas:
python3 tests/sprint4_smoke.py
# Teste dos especiais, requer X11 e injeta teclas:
python3 tests/sprint2_smoke.py
# Requer desktop X11 desbloqueado; envia teclas à janela Ikemen:
python3 tests/keyboard_smoke.py
```

Veja [arquitetura](docs/ARCHITECTURE.md), [controles](docs/CONTROLS.md),
[testes](docs/TESTING.md), [assets/licenças](docs/ASSETS.md) e [roadmap](docs/ROADMAP.md).

## Local de instalação

O projeto foi criado neste workspace autorizado, em vez de `~/Projetos/DBZ-MK`.
A pasta é portátil: mova-a e execute `scripts/play.sh`; o script resolve caminhos
relativos. Nenhuma dependência global foi instalada.

Sprint 4: [contrato gráfico](assets-source/sprites/README.md),
[proveniência e prompts](docs/ART_PROVENANCE.md). SFF v2 PNG32 preserva RGBA;
caixas AIR são independentes da silhueta. Sem aceite artístico final ou merge automático.
