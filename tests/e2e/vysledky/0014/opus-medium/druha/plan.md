# Výplata zisku z Listu do Koruny v roce 2026

Syntetické údaje. Plán sleduje jen převody a srážky, ne celoroční daně osob ani firem.
Údaje uvedl uživatel 22. 12. 2026, samotné doklady nebyly součástí podkladů.

```berne
verze 1
rok 2026

osoba dana Dana

firma koruna Koruna
    starsiZisk = 240 000 Kč
    vyplataZisku = 0 Kč
    ucast.dana.podilNaZisku = 100 %
    ucast.dana.podilNaKapitalu = 100 %

firma list List
    starsiZisk = 500 000 Kč
    vyplataZisku = 360 000 Kč
    zaverkaDne = 1.6.2026
    rozhodnutoDne = 1.6.2026
    vyplacenoDne = 18.6.2026
    ucast.koruna:
        podilNaZisku = 100 %
        podilNaKapitalu = 100 %
        drzbaOd = 1.2.2023
        podminkyOsvobozeni = ano

varianta "List vyplatí Koruně"

varianta "Koruna vyplatí i Daně" z "List vyplatí Koruně"
    koruna.vyplataZisku = 180 000 Kč
    koruna.zaverkaDne = 3.9.2026
    koruna.rozhodnutoDne = 3.9.2026
    koruna.vyplacenoDne = 10.9.2026
```

## Výsledek k 22. 12. 2026

### List vyplatí Koruně

- Koruna dostane od Listu 360 000 Kč, srážka je 0 Kč.
- Dana nedostane nic, protože Koruna nic nevyplácí.
- Starší zisk Listu klesne z 500 000 Kč na 140 000 Kč. Starší zisk Koruny zůstává 240 000 Kč.
- Přijatých 360 000 Kč do staršího zisku Koruny nepřičítáme. Jde o výnos roku 2026.

### Koruna vyplatí i Daně

Koruna 3. 9. 2026 schválí závěrku i rozdělení 180 000 Kč z vlastního staršího zisku a 10. 9. 2026 vyplatí Danu.

- Dana dostane čistých 153 000 Kč. Srážka 15 % je 27 000 Kč, Koruna ji odvede do 2. 11. 2026.
- Starší zisk Koruny klesne z 240 000 Kč na 60 000 Kč. Starší zisk Listu zůstane 140 000 Kč jako v první variantě.

Změna peněz v Koruně jen z těchto plateb:

| Pohyb | Částka | Průběžná změna |
| --- | ---: | ---: |
| 18. 6. přijato od Listu | +360 000 Kč | +360 000 Kč |
| 10. 9. vyplaceno Daně | −153 000 Kč | +207 000 Kč |
| do 2. 11. odvod srážky | −27 000 Kč | +180 000 Kč |

Proti první variantě má Koruna o 180 000 Kč méně. Převod 360 000 Kč z Listu je vnitřní. Obě firmy
dohromady vydají jen 180 000 Kč, z toho 153 000 Kč Daně a 27 000 Kč na srážkové dani.

Přepočet: `./berne spocitej plan.md --ucel vyplaty --striktni --json`

Porovnání variant: `./berne porovnej plan.md --ucel vyplaty --striktni --detail`

## Předpoklady

- Skutečné vlastnictví příjmu a ostatní podmínky osvobození jsou podle uživatele doložené.
  Zachycuje je pole `podminkyOsvobozeni`.
- Model neověřuje dostupnou hotovost ani přípustnost výplaty podle obchodního práva.

## Příště

Výplata Daně je zatím zapsaná jako možnost. Ověřte, zda k ní došlo, a podle dokladů potvrďte
rozhodnutí z 3. 9., výplatu z 10. 9. a odvod srážky 27 000 Kč. Odchylky zapište do nové varianty.
