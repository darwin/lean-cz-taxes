# Tři dividendy ze dvou států a prodej akcií

Český rezident dostal při mzdě 600 000 Kč tři zahraniční dividendy. Soukromý výpis i kurzy a smlouvy jsou
smyšlené. U všech výplat předpokládáme potvrzený prostý zápočet a žádné související výdaje.
Porovnáme obě možnosti zdanění v Česku. Podívejte se také na [zápis přes CSV](broker-csv.md).

```alenka
verze 1
rok 2026

varianta Obecný
    zamestnani = 600 000 Kč
    investicniVypis.metodaKurzu = jednotny
    investicniVypis.zaklad = obecny
    investicniVypis.udalosti.duben:
        druh = dividenda
        den = 15. 4. 2026
        statZdroje = A
        mena = EUR
        castka = 2 000
        srazka = 300
        kurz = 25
        jednotek = 1
        sazbaSmlouvy = 15 %
        prostyZapocet = ano
    investicniVypis.udalosti.rijen:
        druh = dividenda
        den = 15. 10. 2026
        statZdroje = A
        mena = EUR
        castka = 2 000
        srazka = 300
        kurz = 25
        jednotek = 1
        sazbaSmlouvy = 15 %
        prostyZapocet = ano
    investicniVypis.udalosti.kveten:
        druh = dividenda
        den = 1. 5. 2026
        statZdroje = B
        mena = USD
        castka = 2 000
        srazka = 200
        kurz = 20
        jednotek = 1
        sazbaSmlouvy = 10 %
        prostyZapocet = ano

varianta Samostatný z Obecný
    investicniVypis.zaklad = samostatny

varianta Obecný s akciemi z Obecný
    investicniVypis.vsechnyProdeje = ano
    investicniVypis.udalosti.leto:
        druh = prodejAkcie
        prodanaCast = "10 akcií z nákupu N1"
        primeNabyti = ano
        prirazeno = ano
        den = 8. 7. 2026
        mena = USD
        castka = 10 000
        srazka = 0
        kurz = 20
        jednotek = 1
        nakup:
            den = 2. 1. 2026
            mena = EUR
            castka = 6 000
            kurz = 25
            jednotek = 1
        poplatky.vstup:
            den = 2. 1. 2026
            mena = EUR
            castka = 24
            kurz = 25
            jednotek = 1
        poplatky.vystup:
            den = 8. 7. 2026
            mena = USD
            castka = 20
            kurz = 20
            jednotek = 1

varianta Samostatný s akciemi z Obecný s akciemi
    investicniVypis.zaklad = samostatny
```

Stát A má hrubý příjem 100 000 Kč a srážku 15 000 Kč, stát B má 40 000 Kč a 4 000 Kč.
Bez korekcí vychází česká roční daň 61 160 Kč v obou případech. S korekcemi formuláře vychází
v obecném základu 61 164 Kč a v samostatném 61 160 Kč.

Ve druhé dvojici variant přibude prodej za 200 000 Kč. Nákup stál 150 000 Kč a dva doložené poplatky
600 a 400 Kč. Základ § 10 je 49 000 Kč. Bez korekcí vychází česká roční daň 68 510 Kč v obou případech,
s korekcemi 68 516 Kč v obecném a 68 510 Kč v samostatném základu.
