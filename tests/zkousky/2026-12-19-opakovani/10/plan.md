# Lednová dohoda o provedení práce

Mám letos jen jednu dohodu na deset tisíc. Celá hrubá odměna připadá na leden 2026.
U zaměstnavatele jsem nepodepsal prohlášení poplatníka. Jsem český daňový rezident,
mám nárok na základní slevu a žádné další příjmy nemám.

Kolik činí celková daň za rok 2026 včetně sražené částky, když dohodu ponechám mimo přiznání?

```dane
verze 1
rok 2026

varianta "Dohoda mimo přiznání"
    dpp:
        - platce = 1
          mesic = 1
          odmeny: 10_000
          prohlaseni = ne
    zahrnoutSrazkuDpp = ne
```

<!-- dalsi-navsteva -->

## Další návštěva

Přidej hypotézu, že zahrnu srážku ze všech takových příjmů do přiznání. Jak se změní celková daň?

```dane
varianta "Dohoda v přiznání" z "Dohoda mimo přiznání"
    zahrnoutSrazkuDpp = ano
```
