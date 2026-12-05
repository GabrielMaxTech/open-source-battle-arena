# Open Source Battle Arena

Um jogo de luta open source para navegador, construído com **Angular + TypeScript + Canvas 2D**.
A proposta é abrir espaço para personagens criados por desenvolvedores da comunidade,
com **aprovação final de GabrielMaxTech** antes de sua integração ao jogo.

A versão atual é um protótipo jogável derivado do DBZ-MK. O fluxo de contribuição
é por issues e pull requests; ainda não existe editor ou envio de personagens dentro do site.
Veja [como contribuir](CONTRIBUTING.md).
O jogo executa integralmente no navegador: não há streaming, ponte Ubuntu,
autenticação, banco, WebSocket ou servidor de combate. O servidor local entrega
apenas os arquivos estáticos. Depois do carregamento, a luta roda no cliente.

**Esta é uma adaptação das mecânicas básicas, não um port completo do IKEMEN.**
O executável IKEMEN GO v1.0.0 e os arquivos nativos continuam preservados em
`engine/`. O runtime web utiliza os mesmos sprites, tempos AIR, caixas de
colisão, sons KFM e parâmetros de golpes exportados, com implementação própria
da simulação. Leia as diferenças em [WEB_IMPLEMENTATION.md](docs/WEB_IMPLEMENTATION.md).

## Jogar no navegador

Requisitos de desenvolvimento: Node.js **22.12+** (ou uma versão LTS mais nova
compatível com Angular 21), npm e navegador desktop com teclado.

```bash
git clone https://github.com/GabrielMaxTech/open-source-battle-arena.git
cd open-source-battle-arena
npm --prefix web ci
./scripts/play-web.sh
```

Abra **http://localhost:4280**. O script serve somente em `127.0.0.1`.
Se já estiver dentro deste repositório, execute apenas a instalação e o script de início.
A pasta local de origem continua se chamando `ubuntu-local-game`; o nome do produto e do repositório é Open Source Battle Arena.

Alternativamente:

```bash
npm start                 # Angular dev server em localhost:4280
npm run build             # gera web/dist/arcade/browser
```

Para servir a compilação sem Node.js em execução:

```bash
python3 -m http.server 4280 --bind 127.0.0.1 --directory web/dist/arcade/browser
```

Nenhum runtime Linux precisa ser iniciado. O conteúdo de
`web/dist/arcade/browser/` pode ser hospedado como site estático, inclusive em
subdiretório se compilado com `npm --prefix web run build -- --base-href /caminho/`.
Não há fontes, scripts ou imagens buscados de CDNs.

## Publicar na Vercel

Importe este repositório e mantenha **Root Directory = raiz do repositório (`.`)**.
O arquivo `vercel.json` já define:

| Configuração | Valor |
|---|---|
| Framework Preset | Other (configuração estática explícita) |
| Node.js | 22.x |
| Install Command | `npm --prefix web ci` |
| Build Command | `npm run build` |
| Output Directory | `web/dist/arcade/browser` |

Não são necessárias variáveis de ambiente nem backend. Os assets exportados já
estão no Git. Apenas o diretório de saída é publicado; o motor Linux e os
arquivos de desenvolvimento não fazem parte do site. A implantação em nuvem
será feita pelo mantenedor. A configuração segue a
[documentação de builds da Vercel](https://vercel.com/docs/builds/configure-a-build).

## O que está disponível

- Menu, opções, créditos, seleção paginada (161 opções, 4 habilitadas).
- Goku, Vegeta, Piccolo e Freeza; todos os pares, incluindo espelhos.
- Single Player contra IA local e Multiplayer Local no mesmo teclado.
- Caminhada, pulo, agachamento, quatro normais em pé/agachado/no ar.
- Colisões AIR, defesa para trás, dano, hitstun e hitpause.
- Ki de 0 a 3.000, carga pelos dois chutes, especiais individuais de 1.000 Ki.
- Vida, cronômetro de 99 segundos, KO/timeout/empate e melhor de três rounds.
- Pausa, revanche, tela cheia e áudio habilitado após interação.
- Controles remapeáveis persistidos apenas no localStorage do navegador.

| Ação | P1 | P2 |
|---|---|---|
| Mover / pular / agachar | Setas | J / L / I / K |
| Soco fraco / forte | A / S | R / T |
| Chute fraco / forte | Z / X | F / G |
| Carregar Ki | Segurar Z + X | Segurar F + G |
| Especial olhando para a direita | ↓, ↘, → + S | K, K+L, L+T |
| Atalho opcional do especial | D | Y |
| Defender | Segurar para trás | Segurar para trás |
| Pausar | Esc | Esc |

Inverta as direções do especial ao olhar para a esquerda. A luta pausa quando a
aba fica oculta ou perde foco para evitar teclas presas. Clique em **Continuar**
ou pressione Esc. Clique na arena para devolver o foco ao teclado depois de
usar botões. A seleção também funciona com mouse. Não há controles de toque ou
gamepad nesta versão. O teclado físico pode apresentar ghosting com dois jogadores.

## Assets e desenvolvimento

Os arquivos exportados já acompanham `web/public/game/`: não é necessário
Python para jogar ou compilar o frontend. Para atualizar a partir das fontes:

```bash
python3 scripts/export_web_assets.py
```

O exportador lê SFF/AIR/SND existentes e grava atlas PNG, WAV e um manifesto JSON;
não edita os SFF. Sprites novos continuam sendo gerados por
`scripts/build_characters.py`. Instale as dependências de
`requirements-assets.txt` em seu ambiente Python para trabalhar nesse pipeline.

```bash
npm test
npm run build
python3 tests/validate.py
# Chrome instalado em /usr/bin/google-chrome ou PLAYWRIGHT_CHROME_PATH:
npm --prefix web run test:browser
```

Resultados desta rodada: [WEB_VALIDATION.md](docs/WEB_VALIDATION.md).

Os testes de navegador usam Chrome headless e não precisam de desktop X11.
Os testes gráficos da versão nativa continuam exigindo X11. Testes automatizados
não equivalem a playtest humano nem aprovam equilíbrio ou qualidade artística.

## Estrutura

```text
web/                       Angular e runtime web
  src/game/simulation.ts   Simulação independente da interface, a 60 ticks/s
  src/game/renderer.ts     Renderização Canvas com sprites exportados
  public/game/             Assets estáticos e avisos de licença
scripts/export_web_assets.py
scripts/play-web.sh
tests/web/                 Testes de combate e navegador
engine/                    IKEMEN original, preservado
assets-source/             Fontes de arte e configuração originais
```

Repositório público: [GabrielMaxTech/open-source-battle-arena](https://github.com/GabrielMaxTech/open-source-battle-arena). A documentação histórica do jogo Ubuntu está em
[docs/NATIVE_README.md](docs/NATIVE_README.md).

## Licenças

Código original do projeto: MIT. Animações, estados de origem e áudio derivados
de Kung Fu Man/Elecbyte: **não comercial**, conforme os avisos preservados.
O pacote completo não é integralmente MIT. Veja [LICENSE](LICENSE),
[docs/ASSETS.md](docs/ASSETS.md), [docs/ART_PROVENANCE.md](docs/ART_PROVENANCE.md)
e [engine/LICENSES.txt](engine/LICENSES.txt). Os avisos também são entregues
no site, na tela de créditos. Não há autorização oficial das franquias registrada.
