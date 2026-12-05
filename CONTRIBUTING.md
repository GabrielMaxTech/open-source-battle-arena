# Contribuindo com Open Source Battle Arena

A arena está aberta a ideias de personagens, golpes, cenários e melhorias no
código. **A decisão final de incluir qualquer contribuição é de GabrielMaxTech.**
Um pull request aberto, um teste aprovado ou uma revisão automatizada não
representam aprovação para integrar ou publicar um personagem.

## Antes de criar um personagem

Abra uma issue descrevendo o conceito, a proposta de gameplay, os golpes, a
origem dos recursos e as licenças. Alinhe o escopo com o mantenedor antes de
investir na produção completa. Não há limite conceitual ao tipo de personagem,
mas a inclusão depende de qualidade, compatibilidade, direitos de uso e revisão.

Envie arte/áudio de autoria própria ou recursos cuja licença permita a
contribuição e distribuição propostas. Registre autor, fonte, licença e mudanças
em `docs/ART_PROVENANCE.md` e/ou manifest do recurso. Não importe sprites ou sons
de jogos comerciais. Não declare autorização sobre marcas ou personagens de
terceiros sem documentação. A existência de exemplos no protótipo não concede
permissão sobre outras obras.

## Fluxo de trabalho

1. Discuta a proposta em uma issue e crie uma branch no seu fork.
2. Faça mudanças pequenas e descreva o comportamento esperado.
3. Preserve as fontes editáveis e o pipeline: sprites nativos são gerados por
   `scripts/build_characters.py`; não edite os SFF manualmente.
4. Atualize os exports web com `python3 scripts/export_web_assets.py` quando os
   assets de origem mudarem. O exportador preserva origens, AIR e avisos.
5. Execute `npm test`, `npm run build` e `python3 tests/validate.py`.
6. Para alterações de interface/inputs, execute `npm run test:browser` com Chrome
   instalado. Testes gráficos da versão nativa exigem desktop X11.
7. Abra um pull request com resumo, origem/licenças dos assets, testes realizados,
   capturas pertinentes e limitações conhecidas. Diferencie automação de playtest humano.
8. Aguarde a revisão e aprovação final do mantenedor. Não faça merge automático.

`CODEOWNERS` identifica o responsável pela revisão; a exigência técnica de
aprovação no GitHub depende das regras de proteção configuradas pelo mantenedor.

## Limites atuais

O runtime web é experimental e não interpreta todos os estados CNS/Lua do
IKEMEN. Um personagem novo pode exigir suporte no runtime, além da arte.
Leia [WEB_IMPLEMENTATION.md](docs/WEB_IMPLEMENTATION.md) antes de propor novos
sistemas. Não há editor, upload de personagem, autenticação, ranking ou online
nesta versão; contribuição acontece pelo GitHub.

## Licenças

O código original mantém a licença do projeto. Assets, dados e código derivados
de terceiros preservam seus próprios avisos. O pacote atual inclui recursos
KFM/Elecbyte não comerciais: **não trate o conjunto como integralmente MIT**.
Consulte [LICENSE](LICENSE), [ASSETS.md](docs/ASSETS.md) e
[ART_PROVENANCE.md](docs/ART_PROVENANCE.md).
