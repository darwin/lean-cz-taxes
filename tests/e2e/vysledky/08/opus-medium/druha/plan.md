# Čistá mzda 2026

Pracuji celý rok 2026 v běžném pracovním poměru u jediného zaměstnavatele.
Hrubá mzda je 50 000 Kč v každém z dvanácti měsíců. Mám podepsané prohlášení poplatníka
a uplatňuji jen základní slevu na poplatníka. Doplatek zdravotního pojištění do minima se neplatí.
Jiné příjmy, slevy, odpočty ani další pohyby peněz nemám.

Chci znát čistý tok po dani a pojistném zaměstnance.
Do toku jsou zapsány jen přijaté hrubé mzdy (12 × 50 000 Kč), žádné jiné platby.

Zopakování výpočtu: `./cz-tax run plan.md --ucel tok --strict --json`

```dane
verze 1
rok 2026
varianta "Mzda 50 000"
    mzdyPoMesicich:
        - mesic = 1
          hrubaMzda = 50000
        - mesic = 2
          hrubaMzda = 50000
        - mesic = 3
          hrubaMzda = 50000
        - mesic = 4
          hrubaMzda = 50000
        - mesic = 5
          hrubaMzda = 50000
        - mesic = 6
          hrubaMzda = 50000
        - mesic = 7
          hrubaMzda = 50000
        - mesic = 8
          hrubaMzda = 50000
        - mesic = 9
          hrubaMzda = 50000
        - mesic = 10
          hrubaMzda = 50000
        - mesic = 11
          hrubaMzda = 50000
        - mesic = 12
          hrubaMzda = 50000
    tok.prijato = 600000      # přijaté hrubé mzdy za rok
    tok.zaplaceno = 0         # žádné další platby
```

Nabídka zaměstnavatele: od července 2026 včetně hrubá mzda 55 000 Kč (leden–červen zůstává 50 000 Kč).
Do toku jsou zapsány přijaté hrubé mzdy 6 × 50 000 + 6 × 55 000 = 630 000 Kč.

```dane
varianta "Mzda 55 000 od července" z "Mzda 50 000"
    mzdyPoMesicich:
        - mesic = 1
          hrubaMzda = 50000
        - mesic = 2
          hrubaMzda = 50000
        - mesic = 3
          hrubaMzda = 50000
        - mesic = 4
          hrubaMzda = 50000
        - mesic = 5
          hrubaMzda = 50000
        - mesic = 6
          hrubaMzda = 50000
        - mesic = 7
          hrubaMzda = 55000
        - mesic = 8
          hrubaMzda = 55000
        - mesic = 9
          hrubaMzda = 55000
        - mesic = 10
          hrubaMzda = 55000
        - mesic = 11
          hrubaMzda = 55000
        - mesic = 12
          hrubaMzda = 55000
    tok.prijato = 630000      # přijaté hrubé mzdy za rok
```
