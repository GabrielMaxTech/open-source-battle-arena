# Spike — validação artística 3D → 2D

Data: 17/10/2026. Branch: `spike/3d-to-2d-art-validation`, derivada de
`spike/3d-to-2d-walk`. Escopo: um lutador original CC0 de teste, sem substituir
Goku/Vegeta, modificar o motor ou iniciar Sprint.

## Implementação e reprodução

Personagem de perfil com proporções adultas estilizadas, mandíbula/nariz,
olho/sobrancelha, cabelo em mechas, jaqueta ameixa, faixa verde, calça escura,
faixas nos punhos, punhos fechados com polegar e botas com sola. Não é uma
identidade definitiva nem um modelo aprovado de Goku/Vegeta. Quatro malhas
contínuas atravessam cotovelos/joelhos, com pesos interpolados e Armature com
preservação de volume. Tronco, cabeça, cabelo e acessórios usam pesos rígidos;
não há simulação de tecido, dedos articulados ou corretivos esculpidos.

Três famílias: idle de guarda/respiração (48 ticks), caminhada frente/trás
(32 ticks cada) e soco visual (24 ticks). O soco tem preparação, extensão,
retenção breve e retorno à guarda; **não possui HitDef nem dano**. A ausência
de contato com adversário limita a avaliação do impacto. Não são novos golpes
para os personagens existentes.

`art_render.py` reaproveita a preparação de cena, rig, câmera e IK analítica
em `render.py`; `art_build.py` reaproveita o encoder e construtor SFF do spike;
`art_capture.py` reaproveita a captura X11; `art_analyze.py` reutiliza a métrica
de apoio. Os adaptadores executam trechos delimitados dos scripts anteriores:
são acoplados à estrutura desses arquivos, uma dívida pequena e explícita do
experimento, sem refatoração geral do pipeline.

Ferramentas existentes: Blender 3.6.23 portátil em `/tmp`, Python/Pillow,
IKEMEN GO 1.0.0, ffmpeg, X11/XTest e xwininfo. Sem novo download de assets ou
dependências. Procedência do Blender em
[environment.json](../evidence/spike3d/environment.json); licença original em
[LICENSE.txt](../assets-source/spike3d-art/LICENSE.txt). Os avisos KFM acompanham
o personagem. Capturas contendo palco/Goku/Vegeta não recebem licença CC0.

Materiais em três níveis via Shader to RGB, iluminação da cena original e
contorno por hull invertido de 0,012 m (~0,6 px). Câmera ortográfica, RGBA
320×320, origem (160,240), 50 px/m. Sem ajuste de escala/origem por frame.
AIR/SFF mantêm os offsets; o motor espelha o mesmo render. A luz também é
espelhada: não há iluminação fixa na tela nos dois facings.

```sh
/tmp/blender-3.6.23-linux-x64/blender -b --factory-startup -t 2 --python-exit-code 1 --python scripts/spike3d/art_render.py
python3 scripts/spike3d/art_build.py
python3 tests/validate.py
python3 -m unittest discover -s tests -p 'test_*.py'
# Desktop X11 desbloqueado; executar sequencialmente:
python3 scripts/spike3d/art_capture.py
python3 scripts/spike3d/art_capture.py --reverse
python3 scripts/spike3d/art_analyze.py
./scripts/play.sh -p1 spike3dart -p2 goku -nosound
```

A captura automatizada usa teclas de caminhada e soco em configuração
**temporária**, verifica o hash da configuração salva e registra cobertura por
frame. Não representa uma pessoa jogando. O baseline Sprint 7 é o vídeo já
versionado do spike anterior, sem nova gravação redundante. Para reprodução
limpa, não definir `ART_RESUME`; essa variável permite somente retomar PNGs
existentes após interrupção e pressupõe fontes iguais.

## Resultados técnicos e evidências

- `tests/validate.py`: PASS para 861 sprites/670 frames AIR por lutador e
  hash do motor 1.0.0. Goku/Vegeta e seus contratos permanecem sem alterações.
- `unittest discover`: 31 testes, todos aprovados (26,350 s).
- Validação do modelo: 12 ossos, quatro membros contínuos com vértices de
  pesos mistos; soma dos pesos normalizada. O gerador também verifica a
  reprodução da pose final de cada Action após trocar de frame. Não é uma
  análise de autointerseção nem aprovação das deformações intermediárias.
- 136 PNGs, sem recorte no canvas, correspondência RGBA exata no SFF e todas
  as referências AIR válidas. Idle tem 25 imagens distintas em 48 amostras
  (respiração periódica simétrica); cada caminhada tem 32 e soco tem 24.
- Altura opaca medida: 99–101 px nas caminhadas, 100 px em idle/soco; sola
  termina em y=240 (bbox inferior exclusiva 241). O cabelo deixa o personagem
  um pouco acima da referência de aproximadamente 96 px. Sem normalização
  independente para esconder a diferença.
- Dois testes reais automatizados no IKEMEN, com cobertura de **todos os
  frames das quatro sequências em ambos os facings**; configuração salva
  preservada. Cerca de 14,28 s cada, 858 ticks, 60,06 ticks/s de parede;
  FPS mínimo informado 58,95/58,58. Isso é um cenário curto, sem áudio,
  não um benchmark completo nem sessão humana.
- Apoio analítico: 288/300 pares, residual máximo ~0,000004 px; 13/0 pares
  excluídos por transição/empurrão/borda. A precisão vem do alvo matemático,
  **não prova visual de pés perfeitamente plantados**. Quantização e sola
  continuam pendentes de revisão humana. SFF: 3.555.928 bytes (~3,39 MiB).

Evidências essenciais:

- [Gameplay real, facing direito](../evidence/spike3d-art/comparison/walk.mp4).
- [Gameplay real, facing esquerdo](../evidence/spike3d-art/reversed/walk.mp4).
- [Comparação com Goku/Vegeta, escala nativa e ampliada](../evidence/spike3d-art/art-comparison.png).
- [Amostras da janela real](../evidence/spike3d-art/engine-samples.png).
- [Baseline Sprint 7 já existente](../evidence/spike3d/baseline/walk.mp4).
- [Validação das imagens](../evidence/spike3d-art/validation.json),
  [métricas/limites](../evidence/spike3d-art/analysis.json) e
  [validação estrutural](../assets-source/spike3d-art/model-validation.json).

Os vídeos incluem preparação, soco e caminhada, com entradas automatizadas.
Prévias de assets/GIFs não são evidência de gameplay. Os dois `result.json`
registram cobertura e controles; os CSVs registram ação/sprite/facing por tick.
Não foram feitas dezenas de capturas nem novas gravações do baseline.

A primeira execução abortou por alcance impossível do punho; o alvo foi
reduzido de 0,65 para 0,62 m de extensão horizontal máxima. A sequência de
soco foi inteiramente refeita; as 112 imagens de idle/caminhada foram
reutilizadas. Foram corrigidas também a gravação de rotação das Actions e
uma incompatibilidade da API Pillow na comparação. O tempo de 61,760 s em
`render.json` corresponde **apenas à retomada final**, com 24 renders e 112
frames em cache; não é o tempo de renderizar 136 imagens do zero. Não se
registrou um total confiável de autoria ou render; não extrapolar esse valor.
Foi uma proposta artística, com uma correção de alcance, sem ciclos de
refinamento estético adicionais.

## Avaliação artística e limites

A geometria fixa estabiliza identidade, comprimentos e roupa entre famílias.
As malhas com pesos mistos substituem as juntas esféricas expostas do manequim;
validar soma de pesos não certifica boa deformação. A leitura do rosto e dos
dedos é limitada no tamanho de jogo. A guarda lateral sobrepõe os braços; a
silhueta e a expressão ainda precisam de direção artística humana.

A caminhada mantém a compensação analítica de velocidade do spike anterior.
Não inclui heel/toe roll, entrada/parada, blending ou IK em runtime. O teste de
apoio usa alvos do rig somados à posição/facing registrados no motor: **não é
rastreamento dos pixels do pé**, nem certificação de ausência de deslizamento.
Empurrões, borda e transições são excluídos e contados no relatório. Não
comparar esse residual diretamente à translação de desenhos retidos da S7.

A comparação com a Sprint 7 contrapõe desenhos, cadência e número de frames
diferentes. Não demonstra superioridade sobre animação 2D profissional. O
contorno tem espessura subpixel e o sombreado é simplificado; não satisfaz por
si só o padrão de produção de aproximadamente 1 px e anatomia/roupa refinadas.
Não houve revisão artística por pessoa nem teste manual declarado.

## Esforço e risco de escala

O trabalho observado inclui autoria procedural de geometria/pesos, três
famílias, integração e evidência automatizada. Tempos de subprocessos são
tempos de máquina; não são horas de artista ou produtividade profissional.
Nenhuma contratação/cotação foi realizada. O protótipo não mede custo de
modelar identidades específicas, aprovar model sheets, esculpir corretivos,
limpar sprites, criar dedos/expressões ou animar golpes de contato.

Como **estimativa de planejamento**, manter provisoriamente a faixa anterior
25–43 dias-pessoa para preparação/modelos e caminhadas de Goku e Vegeta com
profissional experiente, e ordem de 60–120 dias-pessoa para um recorte de
18–24 famílias por personagem, com incerteza alta. Este spike não reduziu
experimentalmente essas faixas. Não cobrem automaticamente as 124 ações
herdadas nem constituem promessa de entrega.

Riscos: duas identidades exigem topologia/rig próprios e revisão de silhueta;
reuso não resolve coreografia, contatos e efeitos. Muitos PNGs únicos elevam
SFF/memória/disco. Espelhamento inverte luz e assimetrias. Animação offline
só compensa a velocidade nominal. Adaptadores dependem dos scripts-base.
Render reproduzível não implica pixels idênticos entre GPUs/versões.

## Decisão

**NO-GO para expandir a produção com os recursos e a arte atuais.** O pipeline
continua tecnicamente viável, agora com três famílias e skinning misto; isso
não basta para a qualidade desejada. A comparação mostra massas quase planas,
contorno pouco legível, rosto/mãos muito simplificados e anatomia/roupa menos
refinadas que a Sprint 7. A guarda sobrepõe membros; o soco demonstra fases,
mas tem pouca participação de tronco/quadril e nenhum contato de impacto.
A caminhada mantém caráter mecânico, sem rolamento dos pés. Não há evidência
suficiente para aprovar naturalidade, deformação orgânica de produção ou
ausência visual de deslizamento.

Esta é a recomendação conservadora baseada nas imagens inspecionadas e na
telemetria; **não é uma aprovação/reprovação artística por pessoa jogando**.
O gate humano continua pendente. O experimento responde à questão sem presumir
sucesso e encerra a expansão: manter os lutadores atuais e preservar a PoC.
Próximo passo recomendado, se houver nova autorização: artista revisar os
vídeos no tamanho do jogo e elaborar model sheet/poses de um personagem de
teste antes de investir em novas animações ou migrar Goku/Vegeta. Nenhum merge
ou nova Sprint foi iniciado.

## Finalização e publicação

Implementação/evidências: commit `83bbbfd`, sobre a referência
`59f1bd872af9c8dfa1622618223ed5d0e355bc26`.
A publicação por `git push -u origin spike/3d-to-2d-art-validation` foi
bloqueada: primeiro por DNS no sandbox; fora dele, por ausência de credenciais
HTTPS (`could not read Username for https://github.com`). A tentativa de
autenticação não foi repetida. Entrega local completa; publicar a branch exige
credenciais Git válidas. Não houve merge.
