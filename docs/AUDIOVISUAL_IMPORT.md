# Importação audiovisual — versão 1

`python3 scripts/import_audiovisual.py <portraits|stage|goku|audio> manifest.json /tmp/nova-saida`

O destino deve ser novo. Não sobrescreve diretórios aprovados. Entradas referem
arquivos locais relativos ao manifest, sem escapar da pasta, e exigem `file`,
`sha256` (SHA256 do arquivo), `author`, `license`, `source` não vazios. Hashes
incorretos falham; não há download. A declaração de direitos e ausência de
números depende de revisão humana; o importador não reconhece texto por OCR.
Todos os manifests têm `version: 1`. Fontes aprovadas devem ser versionadas
junto com manifest e registro em ART_PROVENANCE.md; não basta copiar um SFF.

## Retratos

Fontes: `assets-source/arcade/portraits/`. PNG RGBA **384×384**, proporção 1:1,
canvas transparente, sem numeração, enquadramento já aprovado. O importador
preserva o canvas inteiro e alpha, sem recortar o corpo. Exemplo:

```json
{"version":1,"portraits":[{"id":"ID_EXATO_DO_CATALOGO","file":"goku.png","embedded_numbers":false,"author":"AUTOR","license":"LICENCA","source":"ORIGEM","sha256":"HASH"}]}
```

Use o `id` de `assets-source/arcade/catalog.json` para a versão/forma correta
(Goku End Base, Vegeta End Base, Piccolo Early Base, Frieza Z Final Form).
O manifest vazio versionado mantém todos os 161 placeholders.
Cada importação pode conter apenas os retratos disponíveis. IDs duplicados ou
inexistentes falham. Um destino novo permite revisar uma substituição sem
sobrescrever a fonte anteriormente aprovada. Para juntar lotes, acrescente as
entradas aprovadas por ID ao manifest ativo; mantenha as fontes antigas no Git.

A saída contém a fonte original com nome por ID, manifest portável e derivados
RGBA `-grid.png` 48×48, `-large.png` e `-vs.png` 96×96. Após revisão, copie as
fontes e o manifest para o diretório ativo e execute
`python3 scripts/build_arcade.py`. O gerador usa 48×48 na grade e sprite 96×96
na ampliação, VS e resultado; o Lua ajusta a escala para preservar a geometria.
As fontes e derivados mantêm alpha; o SFF v1 do menu compõe cada retrato sobre
seu próprio fundo opaco (17,18,23), sem revelar um placeholder por trás.
Não altera retratos HUD dos lutadores nem usa nomes/ordem como identidade.

## Cenário

Fontes reservadas em `assets-source/arena/`. Arte pendente: arena original
sombria com elementos do universo Dragon Ball e piso legível, sem cópia de
cenário comercial. Manifest de exemplo (camadas na ordem de desenho):

```json
{"version":1,"resolution":[320,240],"layers":[{"file":"distant.png","origin":[320,0],"start":[0,0],"parallax":[0.35,0.2],"author":"AUTOR","license":"LICENCA","source":"ORIGEM","sha256":"HASH"},{"file":"floor.png","origin":[320,0],"start":[0,184],"parallax":[1,1],"author":"AUTOR","license":"LICENCA","source":"ORIGEM","sha256":"HASH"}]}
```

PNG RGBA por camada, até 2048×1024; 1..16 camadas. `origin` é a origem do
sprite em pixels inteiros, `start` usa coordenadas locais do cenário e
`parallax` mapeia o `delta` nativo do IKEMEN (0..2). Nenhum redimensionamento
implícito: todas as camadas são desenhadas na escala 1 do espaço 320×240.
SFF PNG32 preserva transparência. A DEF gerada mantém câmera, limites, spawn,
sombras e `zoffset=190` de Obsidian Rift. A saída tem `external.def`,
`external.sff` e manifest de auditoria. Copie a pasta revisada para
`engine/stages/<arena>/` e teste com `./scripts/play.sh --quick-match -s
stages/<arena>/external.def -config /tmp/config-de-teste.ini` antes de mudar
`assets-source/arcade/opponents.json`/regras de seleção. Obsidian continua o
cenário padrão; nenhuma ativação automática de arte não aprovada.

## Piloto de Goku

Manifest externo exige `fighter: "goku"`, `facing: "right"`, `model_sheet`
(recurso RGBA de referência com procedência) e `frames`. Cada frame exige os
campos comuns e:

```json
{"sprite":[30000,0],"action":"idle","file":"idle-0.png","origin":[160,240],"foot_y":240,"sha256":"HASH","author":"AUTOR","license":"LICENCA","source":"ORIGEM"}
```

PNG RGBA 320×320, origem [160,240], margem transparente. As quatro ações são
`idle`, `walk_forward`, `walk_back`, `basic_attack`, correspondendo às ações
AIR 0,20,21,200. Escolha IDs dos frames do AIR **gerado atual**; não suponha
que o grupo 0 contém o idle. O importador aceita apenas esses bindings, sem
IDs duplicados, e exige ao menos um frame de cada ação. Não representa
cobertura artística completa da animação: os demais bindings usam fallback.
Referência dos pés: borda inferior alpha até 3px de y=240; variação máxima
entre frames de 3px nos pés e 24px no topo. São limites técnicos simples,
não prova de continuidade artística. Poses aéreas/ataques com deslocamento
maior precisam de avaliação e extensão explícita do contrato, sem ajuste
silencioso de escala/timing. Compensar offsets/flips AIR antes da entrega,
conforme ART_ASSET_CONTRACT.md.

A saída é uma cópia completa das fontes atuais, com substituições apenas no
staging. Não copia hitboxes do manifest externo. Para reconstruir isoladamente:

```sh
python3 scripts/build_characters.py --fighters goku --goku-art-source /tmp/goku-fontes --output-root /tmp/goku-build
```

AIR, CNS, CMD e áudio são gerados pela mesma base; timings e hitboxes continuam
intactos. O model sheet é validado e seu hash consta do `pilot-review.json`;
preserve o pacote externo original para auditoria. Revise no motor antes de
promover as fontes ao diretório ativo. Nunca editar SFF manualmente.

## Áudio

Inventário reproduzível: `python3 scripts/audit_audio.py`. Resultado versionado
em `assets-source/audio/native-events.json`, com eventos, rota nativa, banco,
slot, volume de referência, autoria/licença, hash do banco e do WAV. Mantém
volumes efetivos definidos nos controllers nativos. VS, carga de Ki e disparo
não possuem som dedicado hoje; ficam explicitamente `unmapped`.

Fontes futuras: `assets-source/audio/<fighter-ou-menu>/`. Exemplo de importação:

```json
{"version":1,"events":[{"event":"menu.move","slot":[100,0],"file":"move.wav","format":"wav","volume":100,"author":"AUTOR","license":"LICENCA","source":"ORIGEM","sha256":"HASH"}]}
```

WAV PCM inteiro 8/16/24/32 bits, mono/estéreo, 8..48 kHz. WAV extensível e
comprimido não são aceitos neste importador. O inventário pode documentar
formatos nativos adicionais sem reencodificá-los. Volume 0..100 é aplicado à
amplitude no SND compilado (100 preserva o WAV byte a byte). Slots únicos.
A saída `external.snd` é um banco nativo independente e `events.json` registra
as entradas. Não substitui nenhum banco existente: ativação futura exige
associar o SND ao consumidor (Lua `sndNew`/`sndPlay` ou CNS `PlaySnd`) e manter
as rotas antigas como fallback. Essa ligação por evento ainda não está
ativada no jogo. Testes importam temporariamente um WAV de menu SuperFromND
e um WAV KFM Elecbyte, preservando os arquivos originais e suas licenças.
Não foi produzido ou baixado áudio novo.

Após promoção de qualquer recurso: `python3 tests/validate.py`, unitários,
regressão X11 com configuração descartável e revisão humana visual/sonora.
