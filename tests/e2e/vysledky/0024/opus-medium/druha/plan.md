# Odkud vzít letos aspoň 250 000 Kč čistého navíc

Rozhoduji mezi vyšší mzdou v A a výplatou staršího zisku z B nebo C. Cíl je zvýšit můj osobní
tok po všech daních a pojistném za rok 2026 aspoň o 250 000 Kč proti stavu bez výplaty zisku
s opravenou říjnovou srážkou. Z možností, které cíl splní, chci tu, při které A, B a C rozdělí
celkem nejméně staršího zisku všem společníkům.

## Osoba a soukromé investice

Podklady jsou v [vypis.csv](vypis.csv) a [poplatky.csv](poplatky.csv). Původní soubor zůstává beze změny,
opravu říjnové srážky obsahuje až varianta „Bez výplaty“.

- Výplaty z fondu jsou potvrzené zahraniční dividendy bez výdajů s prostým zápočtem, v obecném základu.
- Ve výpisu jsou všechny letošní prodeje akcií. S opcemi nesouvisejí.
- Jednotné kurzy a shodu korunových částek se skutečnými pohyby na účtu jsem potvrdil.
- Uplatňuji jen základní slevu na poplatníka. Jiné příjmy ani odpočty nemám.

Opce mám ve dvou skupinách, které se nepřekrývají. Částky jsou po posouzení osvobození.
**Pro další plánování je od 22. 12. 2026 počítám odděleně.** Je to moje pracovní volba. Odborně posoudit
zbývá jen to, zda skupiny patří k sobě.
Skutečné pohyby peněz z opcí jsou mimo výpis a liší se od zdanitelných částek.

```berne
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    investicniVypis:
        metodaKurzu = jednotny zdroj "Sdělení uživatele" potvrzeno 2026-12-22
        zaklad = obecny zdroj "Sdělení uživatele" potvrzeno 2026-12-22
        vsechnyProdeje = ano zdroj "Sdělení uživatele" potvrzeno 2026-12-22
        udalosti = csv vypis.csv
        poplatky = csv poplatky.csv
    tokZVypisu = podleVypisu zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    ostatni.skupinyDerivatu.akcie:
        vymezeni = "Soukromé opce na akcie"
        prijmy = 120 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
        vydaje = 20 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    ostatni.skupinyDerivatu.index:
        vymezeni = "Soukromé opce na index"
        prijmy = 60 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
        vydaje = 100 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    volbaVykladu.seskupeni = oddelene zdroj "Moje volba pro další plánování, bez odborného posouzení" potvrzeno 2026-12-22
    dalsiTok:
        prijato = 180 000 zdroj "Skutečné platby z opcí mimo výpis" potvrzeno 2026-12-22
        zaplaceno = 120 000 zdroj "Skutečné platby za opce mimo výpis" potvrzeno 2026-12-22
```

## Firmy

Výsledky jsou před daní a před náklady na moji mzdu. Další úpravy nemají. V A mám celoroční
pracovní poměr s podepsaným prohlášením, odměny jednatele nemám.

```berne
firma a "Firma A"
    mzda.ja = 50 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    starsiZisk = 800 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    vyplataZisku = 0
firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    starsiZisk = 600 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    vyplataZisku = 0
firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    starsiZisk = 400 000 zdroj "Sdělení uživatele" potvrzeno 2026-12-22
    vyplataZisku = 0
```

## Možnosti

„Původní výpis“ slouží jen k dohledání dopadu opravy. Všechny možnosti vycházejí z varianty „Bez výplaty“.

```berne
varianta "Původní výpis"

varianta "Bez výplaty" z "Původní výpis"
    ja.investicniVypis.udalosti.rijen.srazka = 100 zdroj "Oprava brokera" potvrzeno 2026-12-22

varianta "Vyšší mzda v A" z "Bez výplaty"
    a.mzda.ja = 70 000

varianta "Celý starší zisk z B" z "Bez výplaty"
    b.vyplataZisku = 600 000

varianta "300 tisíc z C" z "Bez výplaty"
    c.vyplataZisku = 300 000

prozkoumej "Nejmenší výplata" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000
    kandidati: "Vyšší mzda v A"; "Celý starší zisk z B"; "300 tisíc z C"
    firmy: a b c
```

## Výsledek k 22. 12. 2026

**Nejméně staršího zisku rozdělí výplata 300 000 Kč z C.** Platí to pro obě seskupení opcí,
s korekcemi formulářů i bez nich. Závěr se týká jen čtyř možností výše, roku 2026 a zadaných údajů.
Seskupení opcí je potřeba dořešit před podáním přiznání.

| Možnost | Tok, opce společně | Tok, opce odděleně | Navíc | Rozděleno všem |
| --- | ---: | ---: | ---: | ---: |
| Bez výplaty | 798 890 Kč | 792 890 Kč | – | 0 Kč |
| Vyšší mzda v A | 975 050 Kč | 969 050 Kč | 176 160 Kč | 0 Kč |
| Celý starší zisk z B | 1 053 890 Kč | 1 047 890 Kč | 255 000 Kč | 600 000 Kč |
| 300 tisíc z C | 1 053 890 Kč | 1 047 890 Kč | 255 000 Kč | 300 000 Kč |

Letošní zisk po dani je v A 945 830 Kč (při vyšší mzdě 692 120 Kč), v B 474 000 Kč a v C 237 000 Kč.
Rozdělení staršího zisku ho nemění.

### Co zbývá

- Doplnit, kterou možnost jsem zvolil, a u výplaty den schválení a den převodu.
- Ověřit s účetní, že C může zisk rozdělit a má na výplatu peníze. Výpočet to neposuzuje.
- Nechat posoudit, zda opce na akcie a na index patří k sobě. Pak pracovní volbu potvrdit,
  nebo změnit, a doplnit zdroj posouzení.
- Zůstatky na účtu u brokera nebyly s výpisem porovnány.

### Jak výpočet zopakovat

První příkaz počítá se zvoleným oddělením, druhý znovu porovná obě seskupení bez ohledu na uloženou volbu.
Třetí přepočítá původní zadání ze snímku.

```bash
./berne spocitej plan.md --pruzkum "Nejmenší výplata" --subjekt ja --ucel tok --striktni
./berne vyklady plan.md --pruzkum "Nejmenší výplata" --subjekt ja --ucel tok --obe-korekce --striktni
./berne snimek porovnej snimek-2026-12-22.json
```

Snímek uchovává zadání a výsledky před volbou výplaty i seskupení opcí. Nepřepisovat, další uložit pod novým názvem.
