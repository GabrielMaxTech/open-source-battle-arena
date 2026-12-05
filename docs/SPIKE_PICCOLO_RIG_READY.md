# Piccolo — validação preliminar por montagem estática

19/10/2026. **CONDITIONAL GO somente para revisão da pose; rig não aprovado.**
Ponto de parada solicitado: aguardando aprovação humana das imagens. Nenhum
rig, animação, importação, SFF ou execução do jogo foi produzido nesta etapa.

## Fonte e inspeção

Fonte fornecida pelo usuário, descrita como produzida com IA:
`assets-source/sprites/piccolo/reference/Folha de Sprites do Guerreiro Namekuseijin.png`.
Original preservado, sem renomear ou modificar. Ferramenta/autor específico e
licença externa não informados; uso experimental solicitado pelo usuário não
constitui licença comercial dos personagens. Avisos KFM/Elecbyte preservados.

PNG RGBA **1536×1024**, alpha entre **0 e 254**, nenhum pixel totalmente opaco:
531.516 pixels alpha zero; muitos resíduos alpha 1–5 no fundo e interiores
predominantemente 251–253. RGB colorido sob alpha zero explica a aparência de
fundo verde/marrom em visualizadores que ignoram alpha. Não é um fundo opaco.
Há bordas parcialmente transparentes; não foi aplicado chroma key.
SHA256 e histograma completo: [inspection.json](../evidence/piccolo-static/inspection.json).

Organização aproximada: cabeças na faixa y15–167; troncos/pescoços y163–400;
braços/mãos y263–635; pernas y606–898; botas y847–1004.
Não existem nomes ou marcadores de articulação na arte. Foram detectados **53
componentes alpha ≥128**, não 53 ossos ou peças semanticamente independentes.
Cabeça e tronco à esquerda se tocam; duas pernas também tocam suas botas.

## Catálogo e perspectiva

IDs referem-se à [folha numerada](../evidence/piccolo-static/catalog.png).
Lados descrevem a imagem; perto/longe são estimativas de profundidade.

| IDs | Conteúdo | Vista e observação |
| --- | --- | --- |
| 0 | Cabeça + tronco com braço superior | Três quartos à direita; unidos no alpha, excluído |
| 1, 4 | Cabeças olhando à direita/baixo | Três quartos; 1 selecionada |
| 2 | Cabeça | Frontal; excluída |
| 3, 5 | Cabeças olhando à direita | Mais lateral; 5 olha para cima; excluídas |
| 6, 7 | Cabeças | Costas; excluídas |
| 8 | Tronco sem cabeça | Frontal; excluído |
| 9, 15 | Troncos com cavidade lateral | Lateral, peito muito oculto; excluídos |
| 10, 12 | Pescoços isolados | Cilindros com cavidade pintada; desnecessários |
| 11, 22, 25, 27 | Segmentos superiores dos braços | Vistas distintas, raízes abertas ou expostas; excluídos |
| 13 | Tronco | Costas; excluído |
| 14 | Tronco com pescoço e faixa | Três quartos à direita; selecionado |
| 16–21 | Braços flexionados com mãos | Rotações distintas do ombro e antebraço; 19 e 21 selecionados |
| 23, 24, 26 | Braços com mãos | Outras projeções/flexões; excluídos |
| 29, 34, 36, 38 | Mãos isoladas | Aberta ou punhos em projeções distintas; não necessárias na pose |
| 28 | Perna e bota conectadas | Vista oblíqua/frontal, perto; selecionada inteira |
| 30, 31 | Pernas sem bota | Oblíquas mais estendidas; excluídas |
| 32, 35, 37 | Pernas flexionadas | Mais laterais/encurtadas; excluídas |
| 33 | Perna e bota conectadas | Oblíqua à direita, longe; selecionada inteira |
| 39–41 | Segmentos curtos de perna | Orientação menos segura, cavidades pintadas; excluídos |
| 42, 46, 47, 50 | Botas | Laterais à direita; não usadas |
| 43, 44, 49, 52 | Botas | Frontais/oblíquas; não usadas |
| 45, 51 | Botas | Sola visível/encurtamento; não usadas |
| 48 | Sola isolada | Sem bota completa; não usada |

A classificação é visual e aproximada: não há folha de vistas identificadas.
Não se espelhou cabeça frontal ou de costas para simular três quartos.
O conjunto mínimo usa **6 recortes**, incluindo dois braços com mãos e duas
pernas com botas. Não há necessidade de enxertar mãos/botas de outra perspectiva.
Isso permite avaliar o idle, mas **não demonstra peças independentes suficientes
para animar cotovelos, punhos, joelhos ou tornozelos**.

## Extração, montagem e articulações estimadas

Reprodução: `python3 scripts/piccolo_static/assemble.py` (Python + Pillow).
Componentes identificados pelo alpha, margens de 2 px, máscara dilatada apenas
para conservar a borda. RGB e alpha originais conservados dentro dessa máscara;
resíduos externos são zerados para isolar a peça. Pixels além da margem não são
preservados: isto é um recorte experimental, não um novo master artístico.
Todos os 53 recortes estão em `evidence/piccolo-static/parts/`, em resolução
nativa. Na montagem há **somente translação**, sem rotação, estiramento,
redesenho, preenchimento ou geração de imagens por IA.

Ordem de trás para frente e posições superiores esquerdas no canvas 800×820:
33 (330,365), 21 (410,205), 28 (210,365), 14 (290,170), 19 (225,205), 1 (298,75).
A cabeça cobre a cavidade superior do pescoço; tronco/faixa cobrem as raízes
das pernas. Braço distante fica atrás do tronco; próximo fica na frente.

Pontos **estimados**, em pixels do canvas montado; não constituem rig:

| Região | Próxima | Distante |
| --- | --- | --- |
| Ombro | (280,240) | (455,240) |
| Cotovelo | (260,340) | (460,320) |
| Punho | (340,385) | (545,355) |
| Quadril | (355,430) | (410,425) |
| Joelho, encoberto pela roupa | (320,545) | (420,550) |
| Tornozelo | (275,650) | (410,650) |

Base do pescoço ~ (380,220); centro da cabeça ~ (385,145);
centro de massa pélvico estimado ~ (380,425). A incerteza é alta nos joelhos e
quadris; não há anatomia interna verificável sob o tecido.

## Pré-visualizações e comparação

- [Montagem em resolução nativa, fundo neutro](../evidence/piccolo-static/preview-native.png).
- [Montagem RGBA transparente](../evidence/piccolo-static/idle-static-native.png).
- [Comparação com a ilustração original](../evidence/piccolo-static/comparison.png).
- [Escala do contrato, 320×320](../evidence/piccolo-static/preview-game.png).
- [Mesmo canvas em RGBA](../evidence/piccolo-static/idle-static-game.png).

A versão do jogo tem corpo com **80 px de altura**, origem (160,240), pés na
linha 240. É simulação offline do contrato, não captura IKEMEN, nem alinhamento
validado contra AIR/hurtboxes. A prévia nativa conserva os pixels disponíveis;
não é um upscale que inventa detalhes.

Comparada ao original: cabeça, orelha, cores, musculatura e roupa mantêm a
identidade visual. A guarda é agora alta e estreita, com punhos fechados,
enquanto o original tem pernas abertas, joelhos mais flexionados e mãos abertas.
Não se pretende reproduzir exatamente a pose original.

Limitações concretas para revisão artística:

1. **Pescoço/cabeça:** contornos de duas bases se sobrepõem; o encaixe consegue
   cobrir a cavidade nesta pose, mas a nuca larga deixa uma transição abrupta
   junto ao ombro. Precisa revisão de continuidade, não aprovação automática.
2. **Quadril/virilha:** não existe pelve completa independente. O encontro de
   duas peças de calça sob a faixa simula a região; costuras/dobras não formam
   uma virilha desenhada como unidade. É o maior bloqueio para alternar pernas.
3. **Ombros:** tamanho e projeção são aproximados; cavidades são áreas pretas
   pintadas, não furos transparentes nem superfícies ocultas reconstruídas.
4. **Cotovelos/mãos:** nos recortes usados estão fundidos; não há tampa interna
   validada para abrir a flexão. Mãos independentes disponíveis não garantem
   compatibilidade com estes punhos.
5. **Joelhos/tornozelos:** pernas/ botas 28 e 33 se tocam na fonte; cortar depois
   não fornece automaticamente tecido ou pele escondidos. Botas têm projeções
   distintas plausíveis para perto/longe, mas pés mais juntos que no original.
6. **Escala real:** linhas faciais/dedos se perdem na redução; uma silhueta
   legível a 80 px não prova que as articulações tenham continuidade em alta.

**Conclusão preliminar:** há material para apresentar uma montagem estática
reconhecível. A adequação a animação esquelética completa permanece não
comprovada; pelve e superfícies ocultas precisam de avaliação/correção artística
antes de assumir uma caminhada viável. Nenhum desenho foi criado por código
para compensar essas faltas.

## Validação e estado

Validação estrutural: `python3 tests/validate.py`, registro em
[evidence/piccolo-static/validation.txt](../evidence/piccolo-static/validation.txt).
Não houve teste gráfico, partida humana ou aprovação artística.
Branch de trabalho: `spike/piccolo-rig-ready-animation`. Alteração preexistente
em `engine/save/config.ini` preservada. Assets ativos, controles, motor e avisos
de licença não modificados. Parada antes de rig/animação/integração; arquivos
ficam disponíveis para revisão antes de qualquer promoção.

## Continuação — teste limitado de articulação (19/10/2026)

Esta seção registra a continuação autorizada após a montagem. As seções acima
preservam o registro da etapa estática; a aprovação artística continua pendente.
**Resultado: CONDITIONAL GO para pequenos movimentos rígidos de ombro;
interromper antes de um rig completo ou caminhada.**

### Procedimento e prancha única

![Provas de articulação](../evidence/piccolo-articulation/comparison.png)

Reproduzir: `python3 scripts/piccolo_static/articulation_probe.py`.
Única imagem nova: `evidence/piccolo-articulation/comparison.png` (1760×1880).
O script lê os seis recortes e as posições/ordem de camadas de `inspection.json`;
não executa o extrator, não altera os arquivos estáticos e não salva frames.
A pose A recomposta deve ser **idêntica byte a byte em RGBA** à montagem-base;
a asserção passou. Não houve troca de peças, escala, deformação de malha,
correção de pixels, hierarquia de ossos ou ajuste de apoio.

Rotações rígidas em Pillow, interpolação bicúbica, pivôs fixos do relatório:

| Painel | Alteração em relação à base A | Pivô no canvas 800×820 |
| --- | --- | --- |
| A | Nenhuma | — |
| B | Braço próximo 19: +6° | (280,240) |
| C | Braço distante 21: −6° | (455,240) |
| D | B + C | Os dois ombros |
| E | Perna próxima 28: −4° | (355,430) |
| F | Perna distante 33: +4° | (410,425) |
| G | E + F | Os dois quadris |
| H | B + C + E + F | Quatro pivôs independentes |

Positivo significa anti-horário na imagem. Cada painel parte da base, sem
acumular transformações de outro painel. São provas isoladas de pose, não
keyframes nem sequência temporal. Testou-se somente **um sentido por articulação**;
os valores não representam um intervalo validado de ±6° ou ±4°.
Cabeça 1 e tronco 14 permanecem fixos. Todas as poses conservam o mesmo recorte
visual, escala e linha de chão da base; círculos amarelos apenas indicam pivôs.
Os dois detalhes inferiores usam janelas fixas: ombros 1× e faixa/raízes 2×,
sem alteração de proporção e com nearest-neighbor para inspeção dos pixels.

### Observações visuais

| Região | Evidência na prancha | Avaliação restrita a estes testes |
| --- | --- | --- |
| Ombro próximo | B/D/H: braço sobe, punho cobre outra região da faixa; a borda junto à cava muda de alinhamento | Viável como bloco para esta pequena rotação, com costura de encaixe ainda visível; sem grande lacuna nova observada |
| Ombro distante | C/D/H: braço baixa e a parte superior continua parcialmente coberta pelo tronco | Viável neste sentido/ângulo; oclusão atual esconde a raiz, não comprova superfície interna completa |
| Quadril próximo | E/G/H: coxa/calça e bota giram juntas; contorno sob a faixa e encontro com a outra perna mudam | Movimento rígido possível, mas continuidade da pelve não validada; apoio da bota se altera |
| Quadril distante | F/G/H: perna sai para a direita com a raiz ainda encoberta pelas peças da frente | Sem grande buraco transparente novo observado; a sobreposição mascara a ausência de pelve independente |
| Virilha | A já contém encontro de duas massas de calça; G/H modificam esse encontro sem uma peça pélvica comum | Costura anatômica não resolvida; dobras se sobrepõem em vez de continuar por uma superfície desenhada |
| Botas/chão | E–H: bases inclinam e deslocam em relação à linha fixa | Apoio fixo bloqueado com estes blocos rígidos; não houve correção por translação/IK |
| Pescoço | A–H: a junção abrupta previamente registrada permanece igual | Não testado; não se atribui esse defeito às rotações novas |

Não há estiramento elástico por construção: braços e pernas giram inteiros,
conservando sua anatomia interna. Há reamostragem de bordas e rotação da
perspectiva pintada. A ausência de grandes lacunas **não** aprova cotovelos,
joelhos, passos ou amplitudes maiores. A prancha mostra sobreposição suficiente
para estas poses, não uma reconstrução de áreas escondidas.

### Superfícies ocultas: localização e correção mínima

Coordenadas abaixo são **regiões de revisão**, em pixels locais do recorte,
origem no canto superior esquerdo. Não são máscaras medidas de pixels ausentes:
a parte escondida não pode ser observada nem ter sua extensão exata deduzida
por estas quatro rotações. As caixas de origem no atlas estão em `inspection.json`.

| Peça/região | O que falta comprovar ou preparar artisticamente |
| --- | --- |
| 19, raiz superior junto à cava, aproximadamente x0–110/y0–100; tronco 14 na cava esquerda x0–65/y15–130 | Continuidade de pele sob a borda da roupa e acabamento interno da cava. Hoje há contornos completos de peças sobrepostas, sem transição desenhada comum. Pequeno ajuste localizado de borda pode bastar para este movimento; não foi aplicado |
| 21, raiz superior x0–90/y0–85; tronco 14 junto à borda direita x130–180/y15–130 | Superfície do ombro/axila atrás do tronco e margem de pele coberta pela roupa. A oclusão ainda esconde a raiz em C; ausência além dela permanece indeterminada |
| 28, raiz de calça x80–219/y0–100; 33, raiz x0–110/y0–110, incluindo cavidade escura pintada | Pelve/virilha contínua sob a faixa e tecido na face interna das duas raízes. É necessária arte pélvica comum e margem de sobreposição compatível; não basta deixar a cavidade preta aparecer ou preencher com cor lisa |
| 19 e 21, cotovelos/punhos | Não há recortes independentes nem terminações ocultas correspondentes nos seis arquivos. Para flexão independente, preparar extremidades completas de braço/antebraço e encaixe do punho na mesma perspectiva |
| 28 e 33, joelhos/tornozelos | Calça/perna/bota permanecem unidas. Para apoio estável com flexão, separar segmentos e preparar tecido atrás do joelho e acabamento de canela/tornozelo dentro da bota; rotacionar o bloco inteiro não fornece essas superfícies |

Para continuar **somente com ombros**, a correção mínima é revisar as duas
cavas e suas margens ocultas mantendo a perspectiva atual. Para articulação
completa das pernas, a preparação é maior: pelve independente, raízes completas
e separação artística de joelho/tornozelo. Não é uma correção procedural pequena.
Nenhuma dessas correções foi realizada; superfícies não expostas continuam
classificadas como não comprovadas, em vez de inventar um mapa exato do que falta.

### Decisão e verificações

- **Viável com ressalvas:** rotação rígida 19 +6° e 21 −6°, individualmente e
  em conjunto, com ordem de camadas atual. Requer aprovação das costuras visíveis.
- **Bloqueado para o objetivo de locomoção:** apoio independente, flexão de
  joelhos/tornozelos, articulação de cotovelos/punhos e continuidade pélvica.
- **Não avaliado:** sentido oposto, outras amplitudes, deformação por malha,
  troca de oclusão, movimento no tempo, comportamento no jogo e teste humano.
- **Recomendação:** interromper aqui para avaliação humana da prancha. Não
  construir rig completo com a suposição de que estes pequenos testes validam
  uma caminhada. Só prosseguir em escopo aprovado ou após correção artística.

`python3 scripts/piccolo_static/articulation_probe.py`: PASS (base idêntica,
seis recortes existentes e uma prancha). `python3 tests/validate.py`: **PASS** nos quatro lutadores e no hash do motor
v1.0.0. Log desta execução em `/tmp/piccolo-articulation-validation.txt`. Não houve teste gráfico ou partida humana.
SFF, AIR, CNS, IKEMEN, atlas, imagens estáticas e configuração personalizada
permanecem preservados. Nenhuma dependência nova instalada.
