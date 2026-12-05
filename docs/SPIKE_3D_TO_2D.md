# Spike técnico — 3D → sprites 2D

Data: 17/10/2026. Referência: `feat/sprint-7-animation-quality`,
`d7d3236ad6ed1b35a37a89e521babdd36c2684bd`.
Experimento isolado em `spike/3d-to-2d-walk`. Sem merge, novos golpes ou
substituição dos lutadores. O resultado não inicia uma nova Sprint.

## Decisão: D — manter temporariamente os sprites atuais

**O protótipo demonstra melhoria perceptível de consistência e continuidade da
caminhada. Não demonstra ainda que o pipeline produz a arte desejada para
Goku e Vegeta.** A adoção de A como pipeline definitivo continua sem fundamento
suficiente: faltam modelo aprovado, deformação orgânica, roupa/cabelo,
silhuetas de luta e acabamento no tamanho do jogo. A recomendação é D como
decisão de integração atual, preservando a prova de conceito para revisão.
Isso não é aprovação artística dos sprites da Sprint 7 nem rejeição permanente
do 3D. Não iniciar outra investigação como consequência automática deste spike.

Há evidência além da exportação: 32 poses distintas por ação exibidas no motor,
proporções fixas de um esqueleto, apoio calculado em coordenadas do mundo,
comparação real com a Sprint 7 e ausência de regressão de cadência no cenário
medido. O gate que falta é artístico, não a compatibilidade SFF/AIR.

| Alternativa | Avaliação e decisão |
| --- | --- |
| A: adotar 3D → 2D | Viável tecnicamente e promissor para consistência/reuso. O manequim não valida estilização, deformações, cabelo, roupas ou golpes. Não adotar definitivamente com esta evidência. |
| B: investigar rigging 2D | Pode preservar desenhos aprovados e reduzir variação; exige arte em camadas, troca de vistas e poses corretivas. Não foi testado, portanto não afirmar superioridade nem iniciar outro spike. |
| C: animações de artista | É uma rota plausível para silhuetas, exagero e contatos; requer profissional, orçamento e model sheet aprovado. Não houve cotação nem comparação com um ciclo desse artista. Não há base para declarar custo/qualidade vencedores. |
| D: manter temporariamente | Menor risco imediato, sem migração de 124 ações herdadas por personagem. Manter gate artístico aberto e entregar este experimento separado. **Recomendação atual.** |

## Diagnóstico das Sprints 4–7

Fontes: [Sprint 4](PR_SPRINT_4.md), [Sprint 5](SPRINT_5_VISUAL_REVIEW.md),
[Sprint 6](SPRINT_6_VISUAL_REVIEW.md), [Sprint 7](SPRINT_7_VISUAL_REVIEW.md),
[direção artística](SPRINT_7_ART_DIRECTION.md), fontes normalizadas e
capturas em `evidence/sprint7/runtime/`.

| Problema observado | O que um modelo/rig consistente resolve | O que ainda exige artista/animador |
| --- | --- | --- |
| Anatomia, cabelo, roupa e mãos variam entre folhas (S4–7) | Mesma geometria, materiais, câmera e escala em todos os frames | Design correto, model sheet, volumes legíveis, topologia/deformação e identidade de cada lutador |
| Quatro poses pouco distintas e retenções longas (S4–7) | Amostragem temporal contínua; edição de um ciclo e render de breakdowns | Poses, timing, arcos, antecipação, peso e naturalidade; mais frames não corrigem uma animação ruim |
| Piso normalizado não identifica o pé plantado (S5–7) | Controles de pés e sincronização entre passada e velocidade do motor | Heel/toe roll, transferência de peso, contato e interpretação visual; retarget de outra velocidade requer ajuste |
| Vegeta muda rotação do tronco; alternância perto/longe incerta (S7) | Membros persistentes e oclusão derivados da mesma cena | Ângulo de câmera, pose expressiva e silhueta; perfil puro pode esconder o membro distante |
| Franjas, solas inclinadas, contornos e luz (S5–7) | Export consistente de alpha e iluminação | Toon shading/contorno de ~1 px, paleta, limpeza em 96 px e política de iluminação ao espelhar |
| Reuso genérico em ataques, agarrões e recuperação (S5–6) | Reuso do rig, não da coreografia | Animação específica, contatos com adversário, binds, alcance e leitura de cada movimento |
| Hitboxes, câmera/bordas, balanceamento e áudio | O render não resolve esses contratos | Integração e avaliação no motor; nenhuma aprovação de combate inferida desta caminhada |

Na Sprint 7 há quatro desenhos por personagem, repetidos em quatro elementos
de 3 ticks: 12 ticks por pose, 48 ticks por ciclo. A ação traseira inverte a
ordem. Este spike usa 32 frames de 1 tick, ciclo de 32 ticks. A cadência mudou;
a comparação não isola somente o método de criação da arte. Também não compara
com uma caminhada 2D profissional com o mesmo número de breakdowns.

## Prova de conceito e licença

Blender não estava instalado e `bpy` estava ausente. Foi possível baixar o
Blender **3.6.23 portátil oficial** para `/tmp`, sem instalar pacotes no sistema.
O teste em background passou; Eevee usou fallback EGL sem janela. A execução
de render funcionou no sandbox. Download e captura X11 precisaram de execução
autorizada fora dele. Versão, URL, SHA256 do arquivo baixado e impedimentos
iniciais estão em [environment.json](../evidence/spike3d/environment.json).
O SHA registrado identifica o download; não é alegação de verificação por
assinatura independente do fornecedor.

Foi criado um **manequim humanoide original**, articulado, sem referências
DBZ/MK e sem modelos, texturas ou mocap externos. Meshes têm grupos de vértices
e modificador Armature, com hierarquia de ossos. As peças são rígidas:
**não é uma demonstração de skinning orgânico**. As duas Actions, avanço e
recuo, ficam salvas em `assets-source/spike3d/mannequin.blend`; o gerador e
os PNGs também ficam versionáveis. A dedicação CC0 dos assets originais está
em [LICENSE.txt](../assets-source/spike3d/LICENSE.txt). Constantes KFM e estados
comuns continuam sujeitos às licenças existentes; o aviso KFM acompanha o
personagem de teste. CC0 não é atribuído a Goku/Vegeta nem às capturas do jogo.

- Câmera ortográfica lateral, personagem voltado para a direita na fonte.
- Canvas RGBA 320×320, origem (160,240), 50 px/m, altura opaca de 93–96 px.
- Luz principal superior esquerda e preenchimento, fundo transparente.
- Ciclos de 32 ticks; avanço 2,8 e recuo −2,5 unidades/tick, como o jogo.
- Trajetória de apoio linear compensando a velocidade; fase aérea elevada;
  IK analítica de dois segmentos para os joelhos e balanço de braços.
- Sem normalização vertical independente por frame, alongamento para caixas
  ou offsets globais para esconder apoio. Alpha opaco termina em y=239 ou 240:
  existe variação raster de **1 px**, mesmo com alvo geométrico no piso.

O render dos 64 PNGs levou **109,8 s** nesta máquina, incluindo criação da
cena e salvamento, com dois threads. Esse tempo não inclui criação/revisão
humana da animação e não estima o custo de arte final.

## Integração e evidência

`scripts/spike3d/build.py` chama o encoder **existente** `sff_rgba.write_sff`.
O SFF PNG32 contém 64 imagens, com origem preservada; o decoder verifica o
SHA256 dos pixels RGBA de cada frame. AIR 20/21 usa todos os frames, sem flips
internos ou offsets. O motor espelha o personagem conforme facing.

O personagem `engine/chars/spike3d` contém apenas comandos direcionais;
constantes KFM e estados comuns do motor fornecem a locomoção. Não tem novos
golpes, seleção permanente ou substituição de Goku/Vegeta. Idle é uma pose
estática de contato, sem transição de parada; caixas são provisórias, sem
validação de combate. Retrato ausente é intencional neste teste isolado.

Gravações reais da janela, sem áudio e com entradas automatizadas:

- [Manequim × Goku](../evidence/spike3d/comparison/walk.mp4).
- [Goku × manequim, facing oposto](../evidence/spike3d/reversed/walk.mp4).
- [Baseline Goku × Vegeta da Sprint 7](../evidence/spike3d/baseline/walk.mp4).
- [Amostras do motor](../evidence/spike3d/engine-samples.png) e
  [comparação das fontes](../evidence/spike3d/comparison.png).

Os PNGs/GIFs `asset-*` e `comparison.png` são prévias de assets; somente os
vídeos e amostras `engine-*`/subdiretórios runtime são evidência do motor.
O harness usa configuração temporária e verifica hash dos controles originais.
Cada `result.json` registra cobertura, memória, cadência e configuração.
CSV por tick registra posição, facing, ação e sprite; não houve sessão humana.

Uma tentativa longa no facing oposto expôs um defeito do personagem de teste:
a ação de giro 5 estava indefinida e impedia a volta à caminhada após cruzar
o adversário. Foi corrigida para 3 ticks no gerador; a tentativa rejeitada fica
em `failed-turn-capture/`, **não é evidência aprovada**. Outra tentativa de
regravação leu telemetria anterior; o harness agora limpa o arquivo antes de
iniciar. Resultados válidos exigem cobertura nova e completa.

## Comparação e limites da medição

| Critério | Sprint 7 | Spike 3D → 2D |
| --- | --- | --- |
| Consistência anatômica | Poses reconhecíveis, mas troca dos membros e rotação/volumes ainda questionáveis | Comprimentos, volumes e materiais fixos; membros perto/longe persistem. Melhoria visível, com anatomia muito simplificada |
| Continuidade temporal | Saltos entre quatro desenhos, 12 ticks de retenção | 32 poses por ciclo, 1 tick por imagem, passagem e flexão progressivas; marcha ainda mecânica, sem heel roll e com mudanças abruptas da velocidade horizontal do pé nas fases |
| Deslizamento | Na pose retida, todos os pontos da imagem acompanham a translação; cerca de 30,8 px entre primeiro/último tick de uma retenção de avanço | Alvo de apoio compensa a velocidade; medição combina trajetória do rig e posição real do motor. Quantização, entrada/saída, empurrões e leitura da sola continuam limitantes |
| Trabalho manual | Três iterações de geração por lutador na S7, extração, âncoras e revisão; limpeza continua pendente | Modelagem, rig e animação iniciais custosos; frames intermediários e revisão de escala/luz repetíveis. Não dispensa animador ou retoque |
| Reprodução | PNGs/build determinísticos; geração artística não reproduzível por seed | Cena, gerador, Actions, parâmetros e PNGs preservados. Cenas podem ser rerenderizadas; GPUs/versões podem alterar pixels, não prometer hashes idênticos entre máquinas |
| Nova animação | Novos desenhos/folhas e continuidade entre famílias precisam de revisão | Reusa modelo/rig/luz; cada nova coreografia exige autoria, contatos e revisão. Caminhada não prova custo de agarrões ou especiais |
| Compatibilidade | SFF/AIR existentes | Mesmo encoder PNG32, mesmo motor, escala/origem e velocidades; nenhuma necessidade de runtime 3D |

Os valores exatos estão em [analysis.json](../evidence/spike3d/analysis.json).
O residual de apoio usa **alvos analíticos do rig + posição/facing registrados
no IKEMEN**, apenas em pares consecutivos de apoio e velocidade nominal.
Não é rastreamento independente do mesmo pé nos pixels nem avaliação humana.
Pares com empurrão, borda, entrada ou mudança de direção são excluídos e
contados. A medição das poses retidas da Sprint 7 mede translação dos pontos
da imagem, sem identificar qual pé estaria em apoio. Não equiparar os dois
métodos a um teste biomecânico controlado.

O teste de desempenho mede ticks por segundo de parede, FPS informado pelo
motor e pico de RSS do processo; vídeo a 60 fps por si só não prova cadência.
É um cenário curto, com um manequim de 64 imagens contra Goku, comparado com
dois lutadores de 861 sprites cada. Memória menor não prova vantagem intrínseca
do 3D; em runtime todos são sprites. Não houve benchmark de dois lutadores 3D
com cobertura completa, efeitos, áudio ou sessão longa.

O custo em disco merece atenção: o SFF de apenas duas caminhadas tem cerca
de **1,95 MiB**, contra aproximadamente 1,3 MiB de Goku e 1,1 MiB de Vegeta
atuais, que reutilizam muito mais imagens por links. Mais frames únicos e
antialias elevam o volume; não extrapolar este custo linearmente sem testar
recorte de canvas e amostragem menor. Essas otimizações não foram implementadas.

## Esforço para Goku e Vegeta

Estimativa de planejamento, **não cotação**, em dias-pessoa de profissional
experiente. Supõe model sheets aprovados, duas identidades originais do projeto,
um rig reutilizável com ajustes de proporção, materiais simples estilizados,
sprites de ~96 px e duas rodadas de revisão. Incerteza alta: a PoC não mediu
o trabalho de cabelo, tecido, mãos, musculatura e contorno desses personagens.

| Entrega, se A fosse autorizada no futuro | Dias-pessoa |
| --- | ---: |
| Direção/model sheets, câmera, shader e contrato de export compartilhados | 4–7 |
| Modelo/roupa/cabelo/mãos + rig/corretivos de Goku | 8–14 |
| Modelo/rig adaptado e identidade própria de Vegeta | 7–12 |
| Caminhadas frente/trás dos dois, integração, limpeza e revisão | 6–10 |
| **Ambos somente até caminhar com qualidade de produção candidata** | **25–43** |

Depois da preparação, reservar aproximadamente **1–3 dias-pessoa por ação
simples**, **3–7 para ação complexa/interação**, mais revisão no motor; render
é normalmente parcela pequena. Reuso de rig reduz preparação, não cria golpes.
Para um recorte de 18–24 famílias essenciais por lutador, estimar uma ordem
de grandeza de **60–120 dias-pessoa no total**, incluindo preparação, com forte
dependência da qualidade e do reuso aprovado. Essa faixa não promete reconstruir
as **124 ações AIR/637 bindings** herdadas de cada lutador; cobertura integral
exige inventário e orçamento próprios. Não transformar o reuso genérico de uma
pose em aprovação de agarrões, dano, queda ou especiais.

## Limitações que impedem promover A agora

1. Boneco segmentado e perfil puro não testam deformação orgânica, cabelo,
   roupa, rosto ou a estética anime/contorno de 1 px pedida na Sprint 7.
2. Passada rápida de ~0,53 s, braços e peso mecânicos; sola plana e trajetória
   aérea simples. Mudança de estado/ciclo não tem blending; idle é estático.
3. O espelhamento também inverte a luz. Uma direção artística com luz fixa na
   tela exigiria renders de ambos os lados ou aceitação explícita desse efeito.
4. Entrada, parada, mudança de velocidade e push/bordas quebram o contrato de
   pé plantado; IK offline não acompanha dinamicamente o motor.
5. Sem revisão humana final, sem golpes, sem colisões/contatos de combate e
   sem custo real medido de duas identidades complexas.

O spike termina aqui: capacidade e ganho de consistência demonstrados,
adoção definitiva não aprovada, lutadores atuais preservados.

## Reprodução

Na raiz do repositório, com Pillow e Blender 3.6.23 disponíveis:

```sh
/tmp/blender-3.6.23-linux-x64/blender -b --factory-startup -t 2 --python scripts/spike3d/render.py
python3 scripts/spike3d/build.py
python3 tests/validate.py
./scripts/play.sh -p1 spike3d -p2 goku -nosound
```

O `.blend` e os PNGs/SFF/AIR entregues permitem abrir o teste sem baixar Blender.
Para refazer evidência, fechar a execução interativa primeiro e executar
**sequencialmente** em desktop X11 desbloqueado; os comandos focam a janela e
injetam teclas de caminhada, sem regravar controles:

```sh
python3 scripts/spike3d/capture.py
python3 scripts/spike3d/capture.py --reverse
python3 scripts/spike3d/capture.py --baseline
python3 scripts/spike3d/analyze.py
```

Ver [evidence/spike3d/README.md](../evidence/spike3d/README.md) para resultados
finais e classificação das evidências. Nada foi mesclado automaticamente.
