# Sprint 11 — Fundação audiovisual

Branch `feat/sprint-11-audiovisual-foundation`, criada sobre
`feat/sprint-10-visual-fixes`. Sem merge ou início de outra Sprint.
IKEMEN GO v1.0.0, quatro lutadores, 161 slots, controles locais e gameplay
preservados. Nenhum arquivo comercial de DBZ/MK importado.

## Entrega técnica

- Carregamento: o elemento `title_info.loading` do screenpack arcade usava
  PixelFlat, escala 1,5, shear 0,25 e offset (1200,680) no espaço 1280×720.
  A captura real reproduziu o texto excedendo a área visível à direita.
  A correção está no motivo ativo `engine/data/arcade/system.def`: fonte
  `f-6x9.def`, alinhamento central, offset (640,660), escala 2, shear zero e
  janela/coordenadas explícitas 1280×720. Preserva `Now loading...` completo.
  O executável, fontes e motivo IKEMEN1 original não foram modificados.
  A fonte antiga usa tamanho 14 e espaçamento 4; a nova usa 5×8 e espaçamento
  horizontal 1, com margem suficiente ao centro. Não se encurtou a string.
- Retratos: importação por ID estável, RGBA 384×384, procedência/hash,
  declaração de ausência de números, derivados RGBA e composição limpa no
  SFF existente. Grade 48×48 e ampliado/VS 96×96, sem sobrepor placeholder.
  Manifest vazio mantém todos os slots e fallback. Teste importa um retrato
  temporário numa cópia do catálogo, verifica o SFF e a variante ampliada.
- Cenário: manifest em camadas, RGBA/PNG32, origem/start/delta, escala local
  320×240, geração determinística de DEF/SFF em staging. Mantém geometria de
  câmera, piso e lutadores; Obsidian Rift permanece ativo e disponível.
- Goku: model sheet e quatro ações piloto, origem/canvas, validações simples
  de borda, alinhamento dos pés e continuidade de altura. Cópia de fontes com
  fallback e reconstrução isolada pelo gerador existente. SFF não editado à
  mão. Os testes comparam AIR/CNS/CMD/SND com os ativos, incluindo timings e
  caixas; reconstrução do SFF repetida com hash idêntico.
- Áudio: inventário dos 16 eventos essenciais e rotas existentes com hashes
  de bancos e amostras, formato, volume, autores e avisos. Carga de Ki, disparo
  e VS sem áudio dedicado são explicitamente lacunas. Importa WAV PCM para
  SND independente, com volume aplicado e mapeamento declarativo de slots.
  Teste de menu (100,0) e combate (0,0) usa as amostras nativas licenciadas,
  valida bytes do banco gerado e mantém o fallback nativo intacto. A ligação
  futura de bancos externos ao Lua/CNS requer revisão explícita; não se
  substituiu nenhum efeito ou adicionou som para preencher essas lacunas.

Contrato completo, exemplos e comandos: [AUDIOVISUAL_IMPORT.md](AUDIOVISUAL_IMPORT.md).

## Assets efetivamente integrados e dependências

A única mudança visual ativa é o texto de carregamento. Menu, retratos,
HUD, sprites dos quatro lutadores, cenário e bancos de som permanecem os
anteriores. O código do menu já aceita retratos externos quando o manifest
for preenchido; nenhuma arte definitiva foi inventada para preencher a falta.

**Pendentes:** quatro retratos aprovados, arena original com camadas e piso,
model sheet/sequências aprovadas de Goku, sons originais/licenciados e revisão
sonora. Staging não equivale a aprovação nem a ativação desses recursos.
A declaração de ausência de numeração não é OCR; a continuidade geométrica
não substitui inspeção humana. Não houve partida jogada por pessoa.

## Verificação e evidências

- `python3 tests/validate.py`: valida os quatro lutadores, formatos,
  alinhamento, estados e hash fixado do motor; saída em
  `evidence/sprint11/validation.txt`.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 49 testes PASS,
  incluindo seis testes novos de importação, catálogo e inventário.
  Resultado em `evidence/sprint11/unit-tests.txt`.
- Captura X11 real antes/depois: `loading-before.png`, `loading-after.png`,
  vídeo final `loading.mp4`. Inspeção da captura confirma a string completa.
  Reprodução: `python3 tests/sprint11_loading.py` (desktop X11).
- Regressão X11: quatro partidas Single Player, áudio habilitado, nomes/IA,
  seleção/VS/resultado, Piccolo/Freeza e HUD; `runtime/result.json` PASS.
  Sete capturas e telemetria em `evidence/sprint11/runtime/`.
- `python3 tests/sprint2_smoke.py --fighters piccolo frieza --ko-finish --output evidence/sprint11/beams`:
  PASS em execução X11, Ki/cap/custo, projéteis, dano, defesa, medidores, reset
  de round e KO por normais. Esse roteiro usa `-nosound`; áudio habilitado
  foi coberto pelas partidas do menu, não por este smoke. A primeira tentativa
  atingiu todos os checks de Ki/defesa, mas não concluiu o KO no limite de
  18 segundos do roteiro. Repetição sem builds concorrentes passou, sem
  alterar teste, gameplay ou motor. Qualidade audível continua pendente.
- Comparação com a base: motor, cenário, SFF do menu e SFF/AIR/CNS/CMD/SND
  dos quatro lutadores preservados byte a byte (`preserved-assets.json`).
- Matriz local de 16 pares e navegação dos 161 slots cobertas nos testes Lua;
  não houve nova sessão Multiplayer com duas pessoas.
- Controles persistentes preservados: SHA256
  `5b0087589c7acafe6ff1ee01da614f2936a9c9cc6ccb50ef5296e262f0d49af2`.
  A alteração preexistente de `engine/save/config.ini` fica fora do commit.

O sandbox não acessa X11; execuções gráficas foram realizadas com autorização
no desktop e configuração descartável. Uma tentativa inicial da regressão
falhou por caminho relativo do trace; corrigido para absoluto e repetido com
PASS. O diagnóstico inicial do carregamento usou coordenadas 320×240 e foi
rejeitado pela inspeção real; a captura final usa o espaço nativo do motivo.
A execução final substitui os resultados de tentativas intermediárias.

Próximo passo: fornecer/aprovar os pacotes artísticos e sonoros no contrato,
importar um lote em staging e fazer revisão humana no motor antes de promover
as fontes. Nenhuma outra Sprint iniciada automaticamente.
