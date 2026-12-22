# Jeřáb a Magda: řada let

Stav k 22. 12. 2026. Údaje jsou syntetické a pocházejí ze zadání Magdy.

| Firma Jeřáb | 2025 | 2026 |
| --- | ---: | ---: |
| Výsledek před zdaněním | −95 000 Kč | 65 000 Kč |
| Uplatněná ztráta z roku 2025 | 0 Kč | 65 000 Kč |
| Zůstatek ztráty na konci roku | 95 000 Kč | 30 000 Kč |
| Daň firmy | 0 Kč | 0 Kč |

Magdina roční daň je v obou letech 0 Kč.

```berne
verze 1
roky
rok 2025
    prevezmi "2025.md" variantu "Skutečnost"
rok 2026
    prevezmi "2026.md" variantu "Plán"
```

## Soubory

- [podklad.md](podklad.md): společné údaje o Magdě a firmě
- [2025.md](2025.md) a [2026.md](2026.md): údaje jednotlivých let
- [snimek-2025.json](snimek-2025.json): samostatná kontrola roku 2025, řada let z něj nečte

## Příští návštěva

1. Po uzavření roku 2026 ověřit výsledek 65 000 Kč. Pokud se změní, přidat do `2026.md` variantu
   „Skutečnost“ a zde ji vybrat místo varianty „Plán“.
2. Potvrdit podle účetnictví, že starší zisk k rozdělení na začátku roku 2026 je nula.
   Je odvozen z nulového stavu na začátku roku 2025 a ze ztráty za tento rok.
3. Pro rok 2027 založit `2027.md` a připojit ho do řady. Zbývajících 30 000 Kč ztráty se přenese samo.

Přepočet a kontrola:

```bash
./berne roky plan.md --subjekt jerab --ucel dppo --striktni --json
./berne snimek porovnej snimek-2025.json --json
```
