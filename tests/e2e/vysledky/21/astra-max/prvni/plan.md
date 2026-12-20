# Výplata staršího zisku v roce 2026

Cílem je dostat na osobní účet přibližně 300 000 Kč čistého navíc oproti stavu bez
rozdělení zisku. Příjemce je český daňový rezident a drží podíly přímo ve třech
českých s.r.o. Porovnáváme vždy výplatu z jedné firmy. Mzdy z A a B se nemění
a do tohoto srovnání nevstupují.

## Závěr pro tři navržené výplaty

**A i B přinesou na účet 306 000 Kč**, tedy o 6 000 Kč víc než orientační cíl.
Z C přijde 255 000 Kč a k cíli chybí 45 000 Kč. Bez výplaty je příjem z těchto
podílů 0 Kč. Všechny částky v tabulce jsou v Kč.

| Varianta | Všem hrubého | Můj hrubý podíl | Moje srážka 15 % | Mně čistého | Ostatním hrubého | Zbude ze staršího zisku vyplácející firmy |
|---|---:|---:|---:|---:|---:|---:|
| Jen A | 1 200 000 | 360 000 | 54 000 | **306 000** | 840 000 | 200 000 |
| Jen B | 720 000 | 360 000 | 54 000 | **306 000** | 360 000 | 80 000 |
| Jen C | 300 000 | 300 000 | 45 000 | **255 000** | 0 | 10 000 |

Pokud má při stejném osobním příjmu firma rozdělit co nejméně, vychází lépe B.
Díky vyššímu podílu na zisku stačí rozdělit celkem o 480 000 Kč méně než u A.
Celý rozdíl připadá na hrubé podíly ostatních. Moje daň je u A i B stejná.
Pokud má v B zůstat celých 800 000 Kč staršího zisku, stejný příjem zajistí A.

Návrhy se vejdou do staršího zisku podle účetní. Jeho zůstatek sám o sobě
neříká, kolik hotovosti má firma na účtu. Před převodem ověřit přípustnost
a schválení rozdělení, dostupné peníze a termín připsání do konce roku 2026.

## Podklady a návrhy

Procenta určují můj podíl na rozdělovaném zisku. Údaj o podílu na kapitálu nemáme.
Účetní uvedla dostupný starší zisk. Každý návrh uvádí hrubou částku pro všechny
společníky dané firmy. Zatím žádná firma zisk nerozděluje.

```dane
verze 1
rok 2026

osoba ja "Já"

firma a "Firma A"
    ucast.ja.podilNaZisku = 30 % zdroj "Společník"
    starsiZisk = 1 400 000 Kč zdroj "Účetní podle sdělení společníka"

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 % zdroj "Společník"
    starsiZisk = 800 000 Kč zdroj "Účetní podle sdělení společníka"

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 % zdroj "Společník"
    starsiZisk = 310 000 Kč zdroj "Účetní podle sdělení společníka"

varianta "Bez výplaty"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Jen A" z "Bez výplaty"
    a.vyplataZisku = 1 200 000 Kč zdroj "Návrh společníka"

varianta "Jen B" z "Bez výplaty"
    b.vyplataZisku = 720 000 Kč zdroj "Návrh společníka"

varianta "Jen C" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč zdroj "Návrh společníka"
```

## Na příště – přijatá platba ze zahraničního fondu

V roce 2026 mi na účet přišla platba ze zahraničního fondu. K platbě zatím chybí
podklady o jejím druhu a částce. Zůstává otevřená a do srovnání českých podílů
nevstupuje. Plán nevyčísluje celoroční osobní příjem, daň z příjmů ani doplatek.

- Od správce nebo brokera získat anonymizovaný detail platby. Ověřit typ fondu,
  příjemce, důvod platby (např. rozdělení výnosu, odkup podílů nebo vrácení kapitálu),
  stát zdroje, datum, měnu, hrubou částku, zahraniční srážku a čistou platbu.
- Pro přepočet doložit metodu, kurz a jeho jednotky. U odkupu doplnit údaje o nabytí,
  pořizovací ceně a poplatcích k odkoupeným podílům.
- Před zahrnutím do ročního výpočtu ověřit daňové zařazení a případně smluvní režim,
  nárok na zápočet a jeho limit. Zatím není doloženo, že jde o podíl na zisku.

## Opakování výpočtu českých výplat

```sh
./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict
```
