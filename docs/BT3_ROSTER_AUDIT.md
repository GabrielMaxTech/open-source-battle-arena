# Auditoria BT3 — Sprint 9

Conferência em 19/10/2026. Escopo: jogo original de 2007, sem mods, Super ou
Sparking! ZERO. Fontes solicitadas: [BT3](https://dragonball.fandom.com/wiki/Dragon_Ball_Z:_Budokai_Tenkaichi_3)
e [série](https://dragonball.fandom.com/wiki/List_of_playable_characters_in_the_Budokai_Tenkaichi_series).
Acesso direto retornou HTTP 402; o índice de busca da primeira página expôs o
inventário. Conferência adicional: [Dragon Ball Encyclopedia](https://dragonballencyclopedia.com/wiki/Budokai_Tenkaichi_3)
e [Wikipedia italiana](https://it.wikipedia.org/wiki/Dragon_Ball_Z:_Budokai_Tenkaichi_3).
Somente nomes e metadados foram transcritos; nenhum asset comercial importado.

## Critério e diferenças

161 opções únicas; fusões acessíveis por mais de uma rota contam uma vez.
Versão identifica a encarnação; forma identifica a opção dentro dessa versão;
`family` e `parent` ligam formas à versão correta, sem implementar transformação.
Goku genérico passa a End; Vegeta genérico passa a End (segunda forma); Piccolo
passa a Early. São associações de catálogo para os protótipos, não reprodução
dos movesets BT3. Formas fixas como Majin Vegeta e Vegeta SSJ4 são versões
independentes; Mecha Freeza, Cyborg Tao e Ultimate Gohan não são transformações
da versão anterior. Great Saiyaman e Great Saiyaman 2 seguem Gohan/Videl.
Perfect Form Cell e Perfect Cell são opções distintas. Kaioken, roupas, danos
e fusões duplicadas por rota não criam slots adicionais.

48 IDs anteriores preservados; 113 entradas acrescentadas. Todo nome genérico
foi explicitado abaixo. Só Goku End base, Vegeta End base, Piccolo Early base e
Freeza Final Form ficam disponíveis; os outros 157 não possuem arquivos de combate.
Não há divergência de cobertura identificada contra as 161 opções de referência.
Retratos são bustos procedurais provisórios, com identidade textual e cor por
família; não representam aprovação artística nem reproduzem retratos do BT3.

## Reconciliação dos 48 slots anteriores

| ID estável | Rótulo anterior | Versão/forma atual |
|---|---|---|
| goku-base | Goku | Goku (End) |
| vegeta-base | Vegeta | Vegeta (End) |
| gohan-base | Gohan | Gohan (Adult) |
| piccolo-base | Piccolo | Piccolo (Early) |
| krillin-base | Krillin | Krillin |
| tien-base | Tien | Tien |
| yamcha-base | Yamcha | Yamcha |
| chiaotzu-base | Chiaotzu | Chiaotzu |
| trunks-base | Trunks | Trunks (Fighting) |
| goten-base | Goten | Goten |
| gotenks-base | Gotenks | Gotenks |
| vegito-base | Vegito | Vegito |
| raditz-base | Raditz | Raditz |
| nappa-base | Nappa | Nappa |
| bardock-base | Bardock | Bardock |
| broly-base | Broly | Broly (Z) |
| frieza-base | Frieza | Frieza (Z) - First Form |
| cell-base | Cell | Cell - First Form |
| majin-buu-base | Majin Buu | Majin Buu |
| super-buu-base | Super Buu | Super Buu |
| kid-buu-base | Kid Buu | Kid Buu |
| dabura-base | Dabura | Dabura |
| android-16-base | Android 16 | Android 16 |
| android-17-base | Android 17 | Android 17 |
| android-18-base | Android 18 | Android 18 |
| android-19-base | Android 19 | Android 19 |
| dr-gero-base | Dr. Gero | Dr. Gero |
| captain-ginyu-base | Captain Ginyu | Captain Ginyu |
| recoome-base | Recoome | Recoome |
| burter-base | Burter | Burter |
| jeice-base | Jeice | Jeice |
| guldo-base | Guldo | Guldo |
| zarbon-base | Zarbon | Zarbon |
| dodoria-base | Dodoria | Dodoria |
| cooler-base | Cooler | Cooler |
| janemba-base | Janemba | Janemba |
| goku-early | Goku Early | Goku (Early) |
| goku-mid | Goku Mid | Goku (Mid) |
| goku-ssj | Goku SSJ | Goku (End) - Super Saiyan |
| goku-ssj2 | Goku SSJ2 | Goku (End) - Super Saiyan 2 |
| goku-ssj3 | Goku SSJ3 | Goku (End) - Super Saiyan 3 |
| vegeta-scouter | Vegeta Scout | Vegeta (Scouter) |
| vegeta-ssj | Vegeta SSJ | Vegeta (End) - Super Saiyan |
| vegeta-ssj2 | Vegeta SSJ2 | Vegeta (End) - Super Saiyan 2 |
| vegeta-majin | Majin Vegeta | Vegeta (Majin) |
| gohan-teen | Teen Gohan | Gohan (Teen) |
| gohan-ultimate | Ult. Gohan | Gohan (Ultimate) |
| trunks-sword | Trunks Sword | Trunks (Sword) |

## Referência e implementação (todas as opções)

Fonte editável de referência: `assets-source/arcade/bt3-reference.json`.
Cada linha abaixo corresponde a uma entrada de `catalog.json`.

| ID implementado | Personagem | Versão | Forma de referência | Disponível |
|---|---|---|---|---|
| goku-base | Goku | End | Base | sim |
| vegeta-base | Vegeta | End | Base | sim |
| gohan-base | Gohan | Adult | Base | não |
| piccolo-base | Piccolo | Early | Base | sim |
| krillin-base | Krillin | Standard | Base | não |
| tien-base | Tien | Standard | Base | não |
| yamcha-base | Yamcha | Standard | Base | não |
| chiaotzu-base | Chiaotzu | Standard | Base | não |
| trunks-base | Trunks | Fighting | Base | não |
| goten-base | Goten | Standard | Base | não |
| gotenks-base | Gotenks | Standard | Base | não |
| vegito-base | Vegito | Standard | Base | não |
| raditz-base | Raditz | Standard | Base | não |
| nappa-base | Nappa | Standard | Base | não |
| bardock-base | Bardock | Standard | Base | não |
| broly-base | Broly | Z | Base | não |
| frieza-base | Frieza | Z | First Form | não |
| cell-base | Cell | Standard | First Form | não |
| majin-buu-base | Majin Buu | Standard | Base | não |
| super-buu-base | Super Buu | Standard | Base | não |
| kid-buu-base | Kid Buu | Standard | Base | não |
| dabura-base | Dabura | Standard | Base | não |
| android-16-base | Android 16 | Standard | Base | não |
| android-17-base | Android 17 | Standard | Base | não |
| android-18-base | Android 18 | Standard | Base | não |
| android-19-base | Android 19 | Standard | Base | não |
| dr-gero-base | Dr. Gero | Standard | Base | não |
| captain-ginyu-base | Captain Ginyu | Standard | Base | não |
| recoome-base | Recoome | Standard | Base | não |
| burter-base | Burter | Standard | Base | não |
| jeice-base | Jeice | Standard | Base | não |
| guldo-base | Guldo | Standard | Base | não |
| zarbon-base | Zarbon | Standard | Base | não |
| dodoria-base | Dodoria | Standard | Base | não |
| cooler-base | Cooler | Standard | Base | não |
| janemba-base | Janemba | Standard | Base | não |
| goku-early | Goku | Early | Base | não |
| goku-mid | Goku | Mid | Base | não |
| goku-ssj | Goku | End | Super Saiyan | não |
| goku-ssj2 | Goku | End | Super Saiyan 2 | não |
| goku-ssj3 | Goku | End | Super Saiyan 3 | não |
| vegeta-scouter | Vegeta | Scouter | Base | não |
| vegeta-ssj | Vegeta | End | Super Saiyan | não |
| vegeta-ssj2 | Vegeta | End | Super Saiyan 2 | não |
| vegeta-majin | Vegeta | Majin | Base | não |
| gohan-teen | Gohan | Teen | Base | não |
| gohan-ultimate | Gohan | Ultimate | Base | não |
| trunks-sword | Trunks | Sword | Base | não |
| goku-mid-super-saiyan | Goku | Mid | Super Saiyan | não |
| goku-gt-base | Goku | GT | Base | não |
| goku-gt-super-saiyan | Goku | GT | Super Saiyan | não |
| goku-gt-super-saiyan-3 | Goku | GT | Super Saiyan 3 | não |
| goku-gt-super-saiyan-4 | Goku | GT | Super Saiyan 4 | não |
| goku-kid-base | Goku | Kid | Base | não |
| goku-kid-great-ape | Goku | Kid | Great Ape | não |
| vegeta-scouter-great-ape | Vegeta | Scouter | Great Ape | não |
| vegeta-early-base | Vegeta | Early | Base | não |
| vegeta-early-super-saiyan | Vegeta | Early | Super Saiyan | não |
| vegeta-early-super-vegeta | Vegeta | Early | Super Vegeta | não |
| vegeta-gt-super-saiyan-4 | Vegeta | GT | Super Saiyan 4 | não |
| gohan-kid-base | Gohan | Kid | Base | não |
| gohan-teen-super-saiyan | Gohan | Teen | Super Saiyan | não |
| gohan-teen-super-saiyan-2 | Gohan | Teen | Super Saiyan 2 | não |
| gohan-adult-super-saiyan | Gohan | Adult | Super Saiyan | não |
| gohan-adult-super-saiyan-2 | Gohan | Adult | Super Saiyan 2 | não |
| gohan-adult-great-saiyaman | Gohan | Adult | Great Saiyaman | não |
| gohan-future-base | Gohan | Future | Base | não |
| gohan-future-super-saiyan | Gohan | Future | Super Saiyan | não |
| trunks-sword-super-saiyan | Trunks | Sword | Super Saiyan | não |
| trunks-fighting-super-saiyan | Trunks | Fighting | Super Saiyan | não |
| trunks-fighting-super-trunks | Trunks | Fighting | Super Trunks | não |
| trunks-kid-base | Trunks | Kid | Base | não |
| trunks-kid-super-saiyan | Trunks | Kid | Super Saiyan | não |
| goten-standard-super-saiyan | Goten | Standard | Super Saiyan | não |
| gotenks-standard-super-saiyan | Gotenks | Standard | Super Saiyan | não |
| gotenks-standard-super-saiyan-3 | Gotenks | Standard | Super Saiyan 3 | não |
| vegito-standard-super-vegito | Vegito | Standard | Super Vegito | não |
| gogeta-z-super-gogeta | Gogeta | Z | Super Gogeta | não |
| gogeta-gt-super-saiyan-4 | Gogeta | GT | Super Saiyan 4 | não |
| piccolo-end-base | Piccolo | End | Base | não |
| master-roshi-standard-base | Master Roshi | Standard | Base | não |
| master-roshi-standard-max-power | Master Roshi | Standard | Max Power | não |
| yajirobe-standard-base | Yajirobe | Standard | Base | não |
| nail-standard-base | Nail | Standard | Base | não |
| supreme-kai-standard-base | Supreme Kai | Standard | Base | não |
| supreme-kai-standard-kibitokai | Supreme Kai | Standard | Kibitokai | não |
| videl-standard-base | Videl | Standard | Base | não |
| videl-standard-great-saiyaman-2 | Videl | Standard | Great Saiyaman 2 | não |
| hercule-standard-base | Hercule | Standard | Base | não |
| uub-gt-base | Uub | GT | Base | não |
| uub-gt-majuub | Uub | GT | Majuub | não |
| pan-gt-base | Pan | GT | Base | não |
| raditz-standard-great-ape | Raditz | Standard | Great Ape | não |
| nappa-standard-great-ape | Nappa | Standard | Great Ape | não |
| saibaman-standard-base | Saibaman | Standard | Base | não |
| zarbon-standard-post-transformation | Zarbon | Standard | Post Transformation | não |
| frieza-z-second-form | Frieza | Z | Second Form | não |
| frieza-z-third-form | Frieza | Z | Third Form | não |
| frieza-z-final-form | Frieza | Z | Final Form | sim |
| frieza-z-full-power | Frieza | Z | Full Power | não |
| frieza-mecha-base | Frieza | Mecha | Base | não |
| appule-standard-base | Appule | Standard | Base | não |
| cui-standard-base | Cui | Standard | Base | não |
| frieza-soldier-standard-base | Frieza Soldier | Standard | Base | não |
| king-cold-standard-base | King Cold | Standard | Base | não |
| king-vegeta-standard-base | King Vegeta | Standard | Base | não |
| king-vegeta-standard-great-ape | King Vegeta | Standard | Great Ape | não |
| cell-standard-second-form | Cell | Standard | Second Form | não |
| cell-standard-perfect-form | Cell | Standard | Perfect Form | não |
| cell-standard-perfect | Cell | Standard | Perfect | não |
| cell-jr-standard-base | Cell Jr | Standard | Base | não |
| majin-buu-pure-evil-base | Majin Buu | Pure Evil | Base | não |
| super-buu-standard-gotenks-absorbed | Super Buu | Standard | Gotenks Absorbed | não |
| super-buu-standard-gohan-absorbed | Super Buu | Standard | Gohan Absorbed | não |
| babidi-standard-base | Babidi | Standard | Base | não |
| spopovich-standard-base | Spopovich | Standard | Base | não |
| bardock-standard-great-ape | Bardock | Standard | Great Ape | não |
| fasha-standard-base | Fasha | Standard | Base | não |
| fasha-standard-great-ape | Fasha | Standard | Great Ape | não |
| garlic-jr-standard-base | Garlic Jr | Standard | Base | não |
| garlic-jr-standard-super-garlic-jr | Garlic Jr | Standard | Super Garlic Jr | não |
| dr-wheelo-standard-base | Dr. Wheelo | Standard | Base | não |
| turles-standard-base | Turles | Standard | Base | não |
| turles-standard-great-ape | Turles | Standard | Great Ape | não |
| slug-standard-base | Slug | Standard | Base | não |
| slug-standard-giant | Slug | Standard | Giant | não |
| salza-standard-base | Salza | Standard | Base | não |
| cooler-standard-final-form | Cooler | Standard | Final Form | não |
| meta-cooler-standard-base | Meta Cooler | Standard | Base | não |
| android-13-standard-base | Android 13 | Standard | Base | não |
| android-13-standard-fusion | Android 13 | Standard | Fusion | não |
| broly-z-super-saiyan | Broly | Z | Super Saiyan | não |
| broly-z-legendary-super-saiyan | Broly | Z | Legendary Super Saiyan | não |
| zangya-standard-base | Zangya | Standard | Base | não |
| bojack-standard-base | Bojack | Standard | Base | não |
| bojack-standard-full-power | Bojack | Standard | Full Power | não |
| janemba-standard-super-janemba | Janemba | Standard | Super Janemba | não |
| pikkon-standard-base | Pikkon | Standard | Base | não |
| tapion-standard-base | Tapion | Standard | Base | não |
| hirudegarn-standard-base | Hirudegarn | Standard | Base | não |
| baby-vegeta-gt-base | Baby Vegeta | GT | Base | não |
| baby-vegeta-gt-super-baby-1 | Baby Vegeta | GT | Super Baby 1 | não |
| baby-vegeta-gt-super-baby-2 | Baby Vegeta | GT | Super Baby 2 | não |
| baby-vegeta-gt-great-ape-baby | Baby Vegeta | GT | Great Ape Baby | não |
| super-17-gt-base | Super 17 | GT | Base | não |
| nuova-shenron-gt-base | Nuova Shenron | GT | Base | não |
| syn-shenron-gt-base | Syn Shenron | GT | Base | não |
| syn-shenron-gt-omega-shenron | Syn Shenron | GT | Omega Shenron | não |
| demon-king-piccolo-standard-base | Demon King Piccolo | Standard | Base | não |
| tambourine-standard-base | Tambourine | Standard | Base | não |
| pilaf-machine-standard-base | Pilaf Machine | Standard | Base | não |
| pilaf-machine-standard-fusion | Pilaf Machine | Standard | Fusion | não |
| devilman-standard-base | Devilman | Standard | Base | não |
| general-blue-standard-base | General Blue | Standard | Base | não |
| general-tao-standard-base | General Tao | Standard | Base | não |
| cyborg-tao-standard-base | Cyborg Tao | Standard | Base | não |
| chi-chi-kid-base | Chi Chi | Kid | Base | não |
| grandpa-gohan-standard-base | Grandpa Gohan | Standard | Base | não |
| nam-standard-base | Nam | Standard | Base | não |
| android-8-standard-base | Android 8 | Standard | Base | não |
| arale-standard-base | Arale | Standard | Base | não |
