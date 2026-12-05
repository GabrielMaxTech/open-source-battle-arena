# Contrato de assets — Sprint 10

Combate: canvas normalizado RGBA 320×320, origem dos pés (160,240),
lutador voltado à direita. A referência de altura é a caixa AIR da pose
(atualmente cerca de 80 pixels em pé); não preencher o canvas com o corpo.
Offsets e flips AIR devem ser compensados conforme `prepare_character_art.py`.
O motor, as caixas, tempos e IDs de animação continuam autoridades do combate.

Fontes em `assets-source/sprites/<fighter>/`, PNG RGBA com alpha reto,
fundo alpha zero e margem transparente. Não pintar fundo preto/magenta como
substituto de transparência. Manter alpha parcial das bordas; não acumular
outras poses no mesmo PNG. Nomes recomendados `<grupo>-<indice>.png`.
`manifest.json` versão 1, `facing: right`, `frames` com `sprite: [grupo,indice]`,
`file`, `origin`, `scale` opcional e `sha256`. As fontes normalizadas usam
origem [160,240]. `normalized_bounds` e `organic` exigem limites consistentes.

Para trocar arte sem mudar estados: guardar a fonte e sua procedência,
substituir o PNG do binding existente, atualizar hash/limites no manifest e
executar `python3 scripts/build_characters.py --fighters <fighter>`.
Para Piccolo/Freeza, alterar `generator` do manifest para o produtor artístico
registrado impede que a fonte procedural seja recriada por cima da importação.
Goku/Vegeta já consomem manifests persistentes. Folhas podem ser preparadas
com `production.json` e `prepare_character_art.py`; não editar SFF à mão.

Retratos de interface: 48×48, arte sem números; slot é texto da interface.
Hoje `build_arcade.py` gera e compõe o fundo opaco individualmente, sem importar
PNGs externos. Para futura importação, reservar `assets-source/arcade/portraits/`
e mapear cada arquivo pelo `id` estável do catálogo, incluindo versão/forma;
registrar hashes/procedência em manifest antes de adicionar um importador.
Esse importador ainda não existe. Não usar número da página como identidade.
Retratos de combate 9000,0 (25×25 HUD) e 9000,1 (48×48) são derivados de
suas fontes RGBA, com origem (0,0); não reutilizar canvas/origem de combate.

Cenários: `assets-source/arena/` para futuras fontes com manifest explícito
(camadas, parallax, origem e resolução), preservando o gerador atual.
Áudio futuro: `assets-source/audio/<fighter>/`, nomes por evento e manifest
com arquivo, autor, licença e hash; somente importar após decisão de integração.
Não há novo importador de cenários/áudio nesta Sprint.

Registrar autor, ferramenta, origem, licença e autorização por recurso em
`docs/ART_PROVENANCE.md`. Não importar sprites/sons comerciais DBZ/MK.
KFM/Elecbyte permanece não comercial; preservar readme e avisos.
O MIT do código não concede direitos dos personagens. Sem novos sprites
artísticos definitivos, transformação ou experimentos Blender nesta Sprint.

Após qualquer troca: `python3 tests/validate.py`, testes automatizados e
inspeção X11 com configuração temporária. Aprovação estética exige pessoa.

## Extensão Sprint 11

Importadores, formatos e promoção estão em [AUDIOVISUAL_IMPORT.md](AUDIOVISUAL_IMPORT.md).
Retrato externo canônico: PNG RGBA 384×384; derivados 48×48 e 96×96.
O importador de retratos/cenário/áudio e o piloto isolado de Goku agora existem;
as indicações anteriores de importador futuro descrevem a situação da Sprint 10.
Não há arte externa nova aprovada ou ativada. Hitboxes e timings mantidos.
