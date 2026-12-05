# Spike — Piccolo 2D skeletal animation

19/10/2026. **NO-GO para o conjunto idle + caminhada com a imagem disponível e
as restrições deste spike. Encerrado na etapa 1.** A inspeção permite considerar
respiração pequena, mas não sustenta uma caminhada com alternância anatômica,
braços coordenados e apoio dos pés sem reconstruir partes ocultas. Esta é uma
avaliação visual de viabilidade, não uma reprovação medida de um rig executado.

## Base e escopo

Branch `spike/piccolo-2d-rig-animation`, criada da fundação audiovisual Sprint 11
`43b3ad1`. Referência artística: commit `6bf522e` da branch
`spike/piccolo-art-integration`, cuja base é Sprint 10 `44a570d`.
O commit artístico inteiro não foi aplicado: assim, a fundação Sprint 11 fica
preservada e o idle externo não é ativado por este estudo.

Lidos: `AGENTS.md`, `ARCHITECTURE.md`, `ART_ASSET_CONTRACT.md`, `TESTING.md`,
`SPIKE_3D_TO_2D_ART_VALIDATION.md` e, na referência artística,
`SPIKE_PICCOLO_ART_INTEGRATION.md`, a seção de procedência e o importador.

O [PNG original](../assets-source/sprites/piccolo/reference/idle-external-original.png)
foi recuperado do objeto Git `6bf522e`, sem alteração de bytes. RGBA 1170×1344;
SHA256 `9483238fded0e2ab7bc78ec1ba6ed8df428e40e450dec746de14645f25cedae9`.
Medições em [source-audit.json](../evidence/piccolo-2d-rig/source-audit.json).
Autor, ferramenta e licença externa não informados na referência. O arquivo
foi fornecido pelo usuário para experimentação; isso não concede licença oficial
ou comercial de Dragon Ball. Avisos KFM/Elecbyte não comerciais preservados.
Nenhuma imagem gerada por IA, download de modelo ou reconstrução de arte.

## Inspeção anatômica

Coordenadas aproximadas em pixels do original, origem no canto superior esquerdo.
“Esquerda/direita” abaixo designam lados da imagem, evitando inferir lateralidade
anatômica a partir da perspectiva. Centros articulares são inferências visuais,
não landmarks medidos de um esqueleto real.

| Parte | Região/pivô aproximado | Separação e limitação |
| --- | --- | --- |
| Cabeça | x560–850, y95–330; base ~655,310 | Silhueta externa clara, orelha e antenas delicadas. Rotação revela junção inferior e lateral do pescoço sem cobertura independente. |
| Pescoço | x530–710, y240–350 | Fundido visualmente com peito e gola; faltam superfícies sob a cabeça e roupa. |
| Tronco | x370–790, y230–570 | Parte do peito/roupa está atrás da mão e antebraço à esquerda da imagem. Retirar esse braço deixa desenho incompleto. |
| Braço à esquerda | ombro ~395,300 → cotovelo ~290,450 | Ombro bem visível, mas roupa sobreposta e braço flexionado exigem sobreposição interna nas rotações. |
| Antebraço à esquerda | cotovelo ~290,450 → punho ~470,460 | Faixas e contorno seguem a flexão atual. Extensão altera a concavidade do cotovelo; recorte rígido tende a abrir costura. |
| Mão à esquerda | x480–635, y335–480 | Dedos diante do tronco: podem mover como bloco, mas a superfície atrás deles não existe como camada. |
| Braço à direita | ombro ~785,380 → cotovelo ~840,560 | Raiz parcialmente oculta pela roupa; encurtamento em perspectiva não pode ser desfeito por rotação plana. |
| Antebraço à direita | cotovelo ~840,560 → punho ~980,520 | Boa silhueta externa; flexão exige preservar volume e esconder a junção. |
| Mão à direita | x985–1155, y385–565 | Contorno acessível, dedos em profundidade; apenas movimento rígido pequeno é plausível sem novos desenhos. |
| Quadril | faixa x410–660, y540–610; centro ~555,640 | Faixa pode ser bloco; virilha e raízes das coxas formam uma peça única, sem margem oculta para cruzamento. |
| Coxa à esquerda | quadril ~490,675 → joelho ~265,895 | Tecido largo e dobras de guarda; localização do joelho é ambígua. Corte transversal cria borda sem desenho interno. |
| Perna à esquerda | joelho ~265,895 → tornozelo ~165,1100 | Calça contínua. Esticar para a fase de apoio alonga as dobras e o contorno. |
| Pé à esquerda | x35–225, y1070–1295 | Bota completa em projeção oblíqua, sola inclinada. Não há vista de passagem, calcanhar levantado ou sola oculta. |
| Coxa à direita | quadril ~640,700 → joelho ~890,900 | Outra projeção e outro conjunto de dobras; espelhar a coxa oposta não recupera sua anatomia. |
| Perna à direita | joelho ~890,900 → tornozelo ~955,1100 | Mesma ausência de separação e de superfície de sobreposição no joelho. |
| Pé à direita | x885–1150, y1070–1255 | Bota lateral mais longa, base cerca de 40 px acima da outra no desenho: perspectiva já embutida. |

Não faltam membros inteiros: o problema é a ausência de **superfícies ocultas e
folga nas articulações**, necessárias quando os membros deixam a pose original.
Máscaras sozinhas não recuperam peito atrás da mão, raízes de membros ou tecido
atrás de joelhos. Preencher com cores vizinhas reconstruiria arte e perderia
contornos/sombreamento; fica fora da restrição de não criar assets para contornar
o bloqueio. São vários locais independentes, não uma correção localizada.

A guarda é larga, baixa e em três quartos. Uma caminhada requer aproximar e
alternar pernas, passar um pé pelo outro, mudar oclusão e manter apoio enquanto
o personagem se desloca. Rotação 2D preserva o encurtamento pintado e não fornece
uma vista lateral nova. Malha contínua conserva a conexão entre pixels, mas
arrasta a região da virilha e estica dobras quando as pernas convergem. Isso é
uma previsão geométrica da inspeção, não resultado de renderização experimental.

## Ferramentas e abordagem principal considerada

Comparação documental em 19/10/2026; ferramentas alternativas não foram instaladas
nem prototipadas. Todas as opções abaixo têm implementação aberta e execução em
Linux. A disponibilidade Ubuntu de uma versão específica não foi testada.

| Opção | Adequação ao PNG e reprodução | Custo/limite neste caso |
| --- | --- | --- |
| Blender Grease Pencil + armature | Armature deforma traços e pesos de Grease Pencil; o PNG não vira desenho articulado por receber ossos. | Vetorizar/redesenhar roupa, anatomia e linhas internas aumenta trabalho e altera a fonte. Descartado para este PNG. |
| Blender: malhas planas texturizadas + armature | Candidato principal: recortes RGBA, UV fixa, ossos e pesos locais, câmera ortográfica, script Python e render em lote. Continua sendo rig 2D, sem modelagem volumétrica. | Boa reutilização de hierarquia e exportação; máscaras, pivôs e pesos são específicos da pose. Não recupera áreas ocultas. Gate de separação reprovado antes da construção. |
| Synfig: cutout + Skeleton Deformation | Ossos e deformação raster em área subdividida; pode manter PNG e projeto nativo reproduzível. | Menor necessidade de preparar cena, mas continua exigindo máscaras, sobreposições e superfícies completas. Não resolve o bloqueio artístico. Não implementado. |

Fontes primárias: [Armature do Grease Pencil](https://docs.blender.org/manual/en/4.1/grease_pencil/modifiers/deform/armature.html),
[arquitetura de traços/modificadores](https://developer.blender.org/docs/release_notes/2.80/grease_pencil/),
[PNG como plano com alpha](https://docs.blender.org/manual/en/4.2/modeling/meshes/import_images_as_planes.html),
[Synfig Skeleton Deformation](https://wiki.synfig.org/Skeleton_Deformation_Layer) e
[cutout](https://wiki.synfig.org/Doc%3ACut-out_Animation).
As páginas do manual Blender foram verificadas pelos resultados indexados;
a leitura integral retornou erro no serviço de navegação. Não se presume que
scripts de versões recentes funcionem sem adaptação no Blender 3.6.

`blender` não está no PATH. Existe o portátil 3.6.23 de experimentos anteriores
em `/tmp/blender-3.6.23-linux-x64/blender`; sua procedência já está registrada em
`evidence/spike3d/environment.json`. Pillow 9.0.1 disponível. Nenhuma dependência
pesada foi instalada ou executada: a inspeção já identificou o bloqueio anterior
à ferramenta. Não foi iniciada segunda arquitetura.

## Estrutura do rig e gate

**Estrutura apenas planejada, nenhum rig construído:** raiz no chão → quadril →
tronco → pescoço/cabeça; tronco → braço → antebraço → mão em cada lado;
quadril → coxa → perna → pé em cada lado. Alvos de pés no chão e controle
independente de pelve seriam necessários; ordem de camadas explícita para membros
próximos/distantes. Cabeça/mãos/pés teriam pesos rígidos, com mistura local nos
cotovelos e joelhos e sobreposição nas raízes.

Respiração exigiria deslocamento muito pequeno do tronco/cabeça com pelve e pés
estáveis. Isso isoladamente parece viável, mas não valida o objetivo conjunto.
Adiar o problema para a caminhada produziria um rig de baixa reutilização.
As áreas ocultas bloqueiam a separação com qualidade aceitável; aplicada a regra
de interrupção. Zero tentativas de animação, zero correções localizadas.

## Exportação e integração

Etapas 2 e 3 não executadas após o gate negativo. Não há novos frames 320×320,
SFF, personagem duplicado ou alterações nos bindings AIR. O contrato continua
RGBA 320×320, origem (160,240), compensação de offsets/flips, tempos e estados
existentes. Nenhum ataque, salto ou especial implementado.

O Piccolo procedural da Sprint 11 permanece como fallback ativo, sem qualquer
alteração. O idle externo da referência tinha 11 bindings de uma mesma imagem,
sem respiração; importá-lo aqui não seria um protótipo de animação esquelética.

## Capturas reais e comparação com o idle anterior

As três imagens abaixo são **capturas históricas reais do IKEMEN**, recuperadas
sem alteração de `6bf522e`, `evidence/piccolo-art/`. Não são capturas de rig,
nem foram produzidas nesta branch. O vídeo de alternância e a telemetria ficam
na branch de referência em `evidence/piccolo-art/idle-walk.mp4` e `sprites.csv`.

![Baseline: idle externo parado, sem respiração](../evidence/piccolo-2d-rig/baseline/idle-scale.png)

![Baseline: caminhada procedural](../evidence/piccolo-2d-rig/baseline/walk.png)

![Baseline: retorno ao idle externo](../evidence/piccolo-2d-rig/baseline/returned-idle.png)

Comparação: o idle externo preserva a anatomia da ilustração porque repete a
mesma pose. A caminhada anterior usa a família procedural; há ruptura forte de
silhueta, estilo e largura na transição. Um rig precisaria preservar essa
anatomia em movimento e reduzir a ruptura; isso não foi demonstrado. A referência
também relata bota elevada pela perspectiva e silhueta maior que as hurtboxes.
Redução para ~98 px de altura não corrige áreas ausentes, contato ou perspectiva.

## Validação e limites da conclusão

Não foi executado o jogo nesta etapa: não existe animação nova para capturar.
Parado, frente, recuo, alternância, articulações em movimento, contato dinâmico,
escala em runtime e regressão de combate de um rig estão **não avaliados**.
As capturas históricas servem exclusivamente como baseline visual. Nenhum
playtest humano ou aprovação estética é alegado. Não se substituiu o gate visual
por testes automatizados.

`python3 tests/validate.py`: resultado registrado em
[validation.txt](../evidence/piccolo-2d-rig/validation.txt). A validação cobre os
assets ativos existentes, não a viabilidade artística. Motor, gameplay, fontes
de sprites existentes e configuração personalizada não foram alterados.

## Esforço e recomendação

Esforço observado: uma sessão curta de inspeção de repositório/imagem, consulta
documental, medições e relatório. Não houve cronômetro integral; não se apresenta
tempo exato ou estimativa de produção como medição. Tempo de criação, ajuste,
render e manutenção de rig: não medido, pois não houve construção. Complexidade
identificada: alta na preparação de superfícies e oclusões, baixa na exportação
já estabelecida pelo projeto. O maior custo seria arte corretiva, não ossos.

**NO-GO no escopo atual.** Não é uma conclusão contra rigging 2D em geral.
Uma fonte preparada em camadas com margens nas articulações e perspectiva
compatível seria pré-condição para reavaliar, em outro trabalho autorizado.
Isso não foi produzido nem solicitado como continuação deste spike. Preservar
o fallback, não iniciar produção e não promover/mesclar esta branch.
