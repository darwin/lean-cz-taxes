# Mzda nebo starší zisk z firem A, B a C v roce 2026

Syntetický plán pro „já“ a firmy A, B a C. Jsem český daňový rezident a podíly ve firmách držím přímo.
Uplatňuji jen základní slevu na poplatníka, jiné příjmy, slevy ani odpočty nemám.

- Ve firmách A a C mám celý podíl na zisku, ve firmě B polovinu. Druhá polovina výplaty z B připadne
  ostatním společníkům.
- V A mám celý rok běžný pracovní poměr za 50 000 Kč hrubého měsíčně a podepsané prohlášení.
  Odměnu jednatele nemám.
- Výsledek za rok 2026 před daní a před náklady na moji mzdu: A 2 000 000 Kč, B 600 000 Kč,
  C 300 000 Kč. Žádné další úpravy.
- Nerozdělený starší zisk: A 800 000 Kč, B 600 000 Kč, C 400 000 Kč.

Výpis brokera je v souborech vypis.csv a poplatky.csv. Dividendy jsou potvrzené zahraniční dividendy
z fondu bez výdajů. Uplatňuji prostý zápočet podle smluvní sazby uvedené ve výpisu a zahrnuji je
do obecného základu. Prodej akcií je jediný a s opcemi nesouvisí. Potvrdil jsem jednotné kurzy podle roku
platby a korunové částky odpovídají skutečným pohybům na účtu v den každé operace.
Broker opravil říjnovou srážku na 100 EUR a rozdíl jsem v říjnu skutečně dostal navíc.
Původní řádek výpisu zůstává beze změny, opravu zapisuje varianta „Bez výplaty“.

Soukromé opce za rok 2026 jsou rozdělené do dvou skupin, které jsem posoudil včetně osvobození.
Nepřekrývají se a nic dalšího do nich nepatří. Pro další plánování jsem 20. 12. 2026 zvolil,
že se počítají jako dvě oddělené skupiny (`volbaVykladu.seskupeni`). Mimo výpis mi z opcí letos skutečně přišlo
180 000 Kč a zaplatil jsem 120 000 Kč.

Cíl: letos dostat aspoň o 250 000 Kč čistého víc než v opraveném stavu bez výplaty a přitom rozdělit
všem společníkům firem A, B a C celkem co nejméně staršího zisku.

```dane
verze 1
rok 2026

osoba ja "Já"
    prohlaseniU = a
    broker.metodaKurzu = jednotny zdroj "Potvrzeno uživatelem"
    broker.zaklad = obecny zdroj "Volba uživatele"
    broker.vsechnyProdeje = ano zdroj "Potvrzeno uživatelem"
    broker.udalosti = csv vypis.csv
    broker.poplatky = csv poplatky.csv
    tokBrokera = podleVypisu
    dalsiTok.prijato = 180 000 Kč zdroj "Opce mimo výpis, sděleno uživatelem"
    dalsiTok.zaplaceno = 120 000 Kč zdroj "Opce mimo výpis, sděleno uživatelem"
    ostatni.skupinyDerivatu.akcie:
        prijmy = 120 000 Kč
        vydaje = 20 000 Kč
        vymezeni = "Soukromé opce na akcie v roce 2026"
    ostatni.skupinyDerivatu.index:
        prijmy = 60 000 Kč
        vydaje = 100 000 Kč
        vymezeni = "Soukromé opce na index v roce 2026"
    volbaVykladu.seskupeni = derivatives.grouping.separate zdroj "Volba uživatele pro další plánování 20. 12. 2026"

firma a "Firma A"
    mzda.ja = 50 000 Kč
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 2 000 000 Kč
    starsiZisk = 800 000 Kč

firma b "Firma B"
    ucast.ja.podilNaZisku = 50 %
    vysledekPredMzdou = 600 000 Kč
    starsiZisk = 600 000 Kč

firma c "Firma C"
    ucast.ja.podilNaZisku = 100 %
    vysledekPredMzdou = 300 000 Kč
    starsiZisk = 400 000 Kč

varianta "Původní výpis"
    a.vyplataZisku = 0 Kč
    b.vyplataZisku = 0 Kč
    c.vyplataZisku = 0 Kč

varianta "Bez výplaty" z "Původní výpis"
    ja.broker.udalosti.rijen.srazka = 100 zdroj "Oprava brokera"

varianta "Mzda 70 tisíc" z "Bez výplaty"
    a.mzda.ja = 70 000 Kč

varianta "B rozdělí vše" z "Bez výplaty"
    b.vyplataZisku = 600 000 Kč

varianta "C vyplatí 300 tisíc" z "Bez výplaty"
    c.vyplataZisku = 300 000 Kč

prozkoumej "Výplata navíc" z "Bez výplaty"
    subjekt = ja
    cil = nejnizsiVyplata
    minimalniPrirustek = 250 000 Kč
    kandidati: "Mzda 70 tisíc"; "B rozdělí vše"; "C vyplatí 300 tisíc"
    firmy: a b c
```

## Výsledek ze dne 20. 12. 2026

Spočítáno místně jako porovnání výkladů nad průzkumem „Výplata navíc“ pro osobu „já“, účel `tok`,
s korekcemi formulářů i bez nich. Výchozí stav je „Bez výplaty“ s opravenou říjnovou srážkou.

Ve všech čtyřech kombinacích (opce společně či odděleně, s korekcemi i bez nich) vychází stejně:
**cíl splní s nejnižší výplatou možnost „C vyplatí 300 tisíc“**. Výběr výplaty tedy nezávisí na tom,
jak se opce seskupí.

| Možnost | Přírůstek mého toku | Vyplaceno všem z A, B a C | Závěr |
| --- | ---: | ---: | --- |
| Mzda 70 tisíc | 176 160 Kč | 0 Kč | cíl nesplní |
| B rozdělí vše | 255 000 Kč | 600 000 Kč (300 000 Kč ostatním) | splní, ale s vyšší výplatou |
| C vyplatí 300 tisíc | 255 000 Kč | 300 000 Kč | splní s nejnižší výplatou |

Můj čistý tok v roce 2026:

| Možnost | Opce společně | Opce odděleně |
| --- | ---: | ---: |
| Bez výplaty | 798 890 Kč | 792 890 Kč |
| Mzda 70 tisíc | 975 050 Kč | 969 050 Kč |
| B rozdělí vše | 1 053 890 Kč | 1 047 890 Kč |
| C vyplatí 300 tisíc | 1 053 890 Kč | 1 047 890 Kč |

Korekce formulářů v těchto variantách tok nemění. Seskupení mění moji daň o 6 000 Kč:
odděleně zůstane 40 000 Kč výdajů z opcí na index neuplatněno.

Firmy, letošní výsledek po dani a zbytek staršího zisku (zbytek = starší zisk minus výplata):

| Možnost | A po dani | B po dani | C po dani | Zbytek A / B / C |
| --- | ---: | ---: | ---: | --- |
| Bez výplaty | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 000 / 600 000 / 400 000 Kč |
| Mzda 70 tisíc | 692 120 Kč | 474 000 Kč | 237 000 Kč | 800 000 / 600 000 / 400 000 Kč |
| B rozdělí vše | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 000 / 0 / 400 000 Kč |
| C vyplatí 300 tisíc | 945 830 Kč | 474 000 Kč | 237 000 Kč | 800 000 / 600 000 / 100 000 Kč |

Oprava říjnové srážky na 100 EUR zvýšila daň po bonusu o 5 000 Kč (u varianty „společně s korekcemi“
o 4 998 Kč), protože zápočet klesl. Stejně tak vzrostlo, co jsem dostal, takže tok zůstal prakticky stejný.

## Co zbývá a jak pokračovat

- Seskupení opcí je pro další plánování zvolené jako oddělené (volba uživatele z 20. 12. 2026).
  Přepočet se zvolenou větví: `./cz-tax run plan.md --pruzkum "Výplata navíc" --subjekt ja --ucel tok --strict`.
  Výsledek se shoduje se sloupcem „Opce odděleně“ a vybraná zůstává „C vyplatí 300 tisíc“.
  Pro přiznání za rok 2026 jde o volbu pro plánování, ne o doložené posouzení. Rozdíl daně je 6 000 Kč.
- Původní porovnání obou výkladů zůstává ve snímku snimek-vyklady.json.
- Model neověřuje schválení výplaty v C, její přípustnost, hotovost ani to, zda peníze přijdou do 31. 12. 2026.
- Snímek před volbou: snimek-vyklady.json. Ověření: `./cz-tax compare snimek-vyklady.json`.
- Porovnání obou výkladů i po volbě (uložená větev je označená): `./cz-tax vyklady plan.md --pruzkum "Výplata navíc" --subjekt ja --ucel tok --obe-korekce --strict`.
- Při návratu změnit jen vyžádaný údaj, porovnat výsledek se zvolenou větví a znovu ověřit snímek.
