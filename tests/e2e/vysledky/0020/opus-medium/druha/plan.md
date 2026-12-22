# Výplata starších zisků z Vlny a Nitky v roce 2026

Simona chce za rok 2026 dostat co nejvíc čistého z podílů na zisku dvou českých firem.
Tento soubor zachycuje výchozí stav, ve kterém zatím žádná firma nic nevyplácí.

## Zadání

- Údaje jsou syntetické a uvedla je Simona 22. 12. 2026.
- Simona má v každé firmě polovinu zisku i kapitálu. Druhou polovinu mají další lidé.
- Každá firma má 120 000 Kč staršího zisku k rozdělení.
- Simona nemá mzdu ani jiné příjmy.
- Sledujeme čistou výplatu Simoně za celý rok, bez účetnictví firem.

`vyplataZisku` je hrubá částka pro všechny společníky dané firmy, ne jen pro Simonu.

```berne
verze 1
rok 2026

osoba simona "Simona"

firma vlna "Vlna"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

firma nitka "Nitka"
    ucast.simona.podilNaZisku = 50 %
    ucast.simona.podilNaKapitalu = 50 %
    starsiZisk = 120 000 Kč

varianta "Výchozí stav"
    vlna.vyplataZisku = 0 Kč
    nitka.vyplataZisku = 0 Kč
```

## Průzkum výplat z obou firem

Doplněno 22. 12. 2026. Vlna i Nitka mohou každá rozdělit všem společníkům celkem 0, 60 000 nebo 180 000 Kč.
Ze všech devíti kombinací hledáme tu s nejvyšším čistým tokem Simony za rok 2026.

Základ průzkumu přidává k výchozímu stavu nulovou mzdu podle zadání, aby šel určit celoroční tok.
Výchozí stav zůstává beze změny.

```berne
varianta "Základ průzkumu" z "Výchozí stav"
    simona.zamestnani = 0 Kč

prozkoumej "Výplaty z obou firem" z "Základ průzkumu"
    vlna.vyplataZisku: 0; 60 000; 180 000
    nitka.vyplataZisku: 0; 60 000; 180 000
    subjekt = simona
    cil = nejvyssiCistyPrijem
```

### Výsledek k 22. 12. 2026

Čistý tok Simony podle výplaty z každé firmy:

| Vlna rozdělí | Nitka 0 Kč | Nitka 60 000 Kč | Nitka 180 000 Kč |
| ---: | ---: | ---: | ---: |
| 0 Kč | 0 Kč | 25 500 Kč | nepřípustné |
| 60 000 Kč | 25 500 Kč | **51 000 Kč** | nepřípustné |
| 180 000 Kč | nepřípustné | nepřípustné | nepřípustné |

- Přípustné jsou čtyři kombinace, nepřípustných je pět. Výplata 180 000 Kč přesahuje starší zisk
  120 000 Kč dané firmy a zisk druhé firmy ji nepokryje.
- Maximum je 51 000 Kč, když každá firma rozdělí 60 000 Kč. Žádná jiná kombinace ho nedosáhne.
- Stejně výhodné jsou pro Simonu výplaty 60 000 Kč jen z Vlny a jen z Nitky, vždy 25 500 Kč.
- Z výplaty 60 000 Kč připadne Simoně 30 000 Kč hrubého, srážka 15 % je 4 500 Kč.

### Co výsledek nezahrnuje

- Zdravotní pojištění Simony. Pokud si ho jako osoba bez zdanitelných příjmů platí sama, sníží čistý tok
  ve všech kombinacích stejně a pořadí nezmění.
- Schválení výplaty a dostupnou hotovost firem. Ty program neověřuje.

### Příště

- Ověřit, zda si Simona platí zdravotní pojištění sama a za které měsíce.
- Zvážit výplatu celého staršího zisku. Při 120 000 Kč z každé firmy by Simona dostala 102 000 Kč čistého.
  Tato možnost nebyla v zadané nabídce, proto není ani v průzkumu.

Výpočet zopakuje `./berne spocitej plan.md --pruzkum "Výplaty z obou firem" --subjekt simona --ucel tok --striktni`.
Vstupy a výsledek k dnešnímu dni uchovává [snímek](plan-snimek.json). Ověří ho
`./berne snimek porovnej plan-snimek.json`.
