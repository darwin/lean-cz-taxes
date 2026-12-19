# Tři dividendy ze dvou států

Český rezident dostal při mzdě 600 000 Kč tři zahraniční dividendy. Soukromý výpis i kurzy a smlouvy jsou
smyšlené. U všech výplat předpokládáme potvrzený prostý zápočet a žádné související výdaje.
Porovnáme obě možnosti zdanění v Česku. Podívejte se také na [zápis přes CSV](broker-csv.md).

```dane
verze 1
rok 2026

varianta Obecný
    zamestnani = 600 000 Kč
    broker.metodaKurzu = jednotny
    broker.zaklad = obecny
    broker.udalosti.duben:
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
    broker.udalosti.rijen:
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
    broker.udalosti.kveten:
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
    broker.zaklad = samostatny
```

Stát A má hrubý příjem 100 000 Kč a srážku 15 000 Kč, stát B má 40 000 Kč a 4 000 Kč.
Bez korekcí vychází česká roční daň 61 160 Kč v obou případech. S korekcemi formuláře vychází
v obecném základu 61 164 Kč a v samostatném 61 160 Kč.
