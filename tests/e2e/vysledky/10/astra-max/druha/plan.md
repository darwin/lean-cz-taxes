# Daň z lednové DPP za rok 2026

Počítám celkovou daň z příjmů včetně srážkové daně mimo přiznání.
Podle zadání je jediným příjmem za rok 2026 hrubá odměna 10 000 Kč
za leden u jednoho zaměstnavatele. Prohlášení poplatníka nebylo podepsáno.
Počítám s českou daňovou rezidencí a pouze se základní slevou na poplatníka.

```dane
verze 1
rok 2026
varianta "DPP mimo přiznání"
    dpp:
        - platce = 1
          mesic = 1
          odmeny = [10000] zdroj "Zadání uživatele"
          prohlaseni = ne
    priznani.soubezniPlatci = ne
    priznani.prohlaseniUVsech = ne
    zahrnoutSrazkuDpp = ne

varianta "DPP v přiznání" z "DPP mimo přiznání"
    zahrnoutSrazkuDpp = ano zdroj "Hypotéza uživatele pro všechny takové příjmy"
```

## Výsledek při ponechání DPP mimo přiznání

**Celková daň z příjmů za rok 2026 je 1 500 Kč.** Lednová odměna je
pod měsíční hranicí 12 000 Kč. Bez podepsaného prohlášení z ní
zaměstnavatel srazí 15 %, tedy 1 500 Kč. Daň v přiznání vychází na 0 Kč.
Základní sleva na poplatníka srážku ponechanou mimo přiznání nesníží.
Kvůli této jediné DPP není povinné podávat přiznání.

Výpočet lze zopakovat příkazem `./cz-tax run plan.md --ucel dan-celkem --strict`.

## Hypotéza pro rok 2026 – DPP v přiznání

Do dobrovolného přiznání zahrnu všechny takto zdaněné příjmy a započtu
sraženou daň. V tomto plánu jde jen o lednovou DPP za 10 000 Kč.

| Varianta | Daň v přiznání po slevě | Daň mimo přiznání | Celková daň |
|---|---:|---:|---:|
| DPP mimo přiznání | 0 Kč | 1 500 Kč | 1 500 Kč |
| DPP v přiznání | 0 Kč | 0 Kč | 0 Kč |

**Celková daň klesne o 1 500 Kč.** Základní sleva na poplatníka pokryje
celou daň 1 500 Kč vypočtenou z odměny. Lednová srážka zůstává stejná,
ale po zahrnutí do přiznání už se nepočítá jako samostatná konečná daň.

Rozdíl lze ověřit příkazem `./cz-tax diff plan.md --ucel dan-celkem --strict`.
