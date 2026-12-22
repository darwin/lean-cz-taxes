# Fond Škola: výplata Tomášovi v roce 2026

Tomáš má z hrubých 60 000 Kč dostat 51 000 Kč. Fond srazí daň 9 000 Kč.

| Složka | Hrubé | Daň | Čisté | Zbude ve fondu |
| --- | ---: | ---: | ---: | ---: |
| Zisk fondu | 60 000 Kč | 9 000 Kč | 51 000 Kč | 30 000 Kč |
| Majetek vložený Janou | 0 Kč | 0 Kč | 0 Kč | 180 000 Kč |

Zákon o daních z příjmů určuje, že se nejdřív plní ze zisku fondu a až potom z ostatního majetku
(§ 21c odst. 1). Sazba 15 % z plnění ze zisku je v § 36 odst. 2 písm. a). Majetek, který za života
vložila matka, je u Tomáše osvobozený (§ 10 odst. 3 písm. c) bod 3).

## Kdyby tatáž výplata byla 150 000 Kč

Tomáš by dostal 136 500 Kč, tedy o 85 500 Kč víc. Fond by srazil daň 13 500 Kč, o 4 500 Kč víc.

| Složka | Hrubé | Daň | Čisté | Zbude ve fondu |
| --- | ---: | ---: | ---: | ---: |
| Zisk fondu | 90 000 Kč | 13 500 Kč | 76 500 Kč | 0 Kč |
| Majetek vložený Janou | 60 000 Kč | 0 Kč | 60 000 Kč | 120 000 Kč |
| Celkem | 150 000 Kč | 13 500 Kč | 136 500 Kč | 120 000 Kč |

Jde o variantu z 22. 12. 2026, která nahrazuje výplatu 60 000 Kč. Obě částky se nesčítají.

## Předpoklady a příští návštěva

- Zisk 90 000 Kč a vklad 180 000 Kč jsou stavy těsně před výplatou 22. 9. 2026.
- Údaje pocházejí ze sdělení uživatele z 22. 12. 2026, doklady fondu jsme neviděli.
- Ověřit, zda výplata opravdu proběhla, v jaké výši a kolik fond srazil.
- Plán nepočítá daň samotného fondu, jeho letošní hospodaření ani Tomášovy ostatní příjmy.
- Před další výplatou zjistit nový stav zisku. Nový zisk se bude vyplácet před vkladem.

Kontrola a přepočet:

```bash
./berne over plan.md --subjekt tomas --ucel vyplaty --striktni
./berne spocitej plan.md --subjekt tomas --ucel vyplaty --striktni
```

## Zadání výpočtu

```berne
verze 1
rok 2026

osoba tomas "Tomáš"
    rodice: jana
osoba jana "Jana"
    pouzeEvidence = ano
osoba alena "Alena"
    pouzeEvidence = ano

sverenskyFond skola "Fond Škola"
    ceskyFond = ano
    zakladatel = jana
    spravci: alena
    obmysleni: tomas
    ziskKPlneni = 90 000 Kč zdroj "Sdělení uživatele, zisk po zdanění z minulých let"
    majetek.vkladJany:
        vyclenil = jana
        zpusob = zaZivota
        zustatek = 180 000 Kč zdroj "Sdělení uživatele"
        vztah.tomas = pribuzny

varianta "Výplata 60 000 Kč"
    skola.plneni.zari:
        den = 22.9.2026
        prijemce = tomas
        castka = 60 000 Kč zdroj "Sdělení uživatele"

varianta "Výplata 150 000 Kč" z "Výplata 60 000 Kč"
    skola.plneni.zari.castka = 150 000 Kč zdroj "Zvažovaná částka, zadání uživatele z 22. 12. 2026"
```
