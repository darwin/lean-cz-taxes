# Jeřáb a Magda: řada let

Stav k 22. 12. 2026. Údaje jsou syntetické a pocházejí ze zadání Magdy.

| Firma (ID `jerab`) | 2025 | 2026 | 2027 |
| --- | ---: | ---: | ---: |
| Název | Jeřáb | Jeřáb | Jeřáb servis |
| Stav údajů | skutečnost | plán | plán |
| Výsledek před zdaněním | −95 000 Kč | 65 000 Kč | 170 000 Kč |
| Uplatněná ztráta z roku 2025 | 0 Kč | 65 000 Kč | 30 000 Kč |
| Zůstatek ztráty na konci roku | 95 000 Kč | 30 000 Kč | 0 Kč |
| Základ daně po odečtu ztráty | 0 Kč | 0 Kč | 140 000 Kč |
| Daň firmy | 0 Kč | 0 Kč | 29 400 Kč |

Daň za rok 2027 je 21 % ze 140 000 Kč. Z výsledku firmě po dani zbude 140 600 Kč.
Magdina roční daň je ve všech letech 0 Kč.

```berne
verze 1
roky
rok 2025
    prevezmi "2025.md" variantu "Skutečnost"
rok 2026
    prevezmi "2026.md" variantu "Plán"
rok 2027
    prevezmi "2027.md" variantu "Plán"
```

## Soubory

- [podklad.md](podklad.md): společné údaje o Magdě a firmě pro roky 2025 a 2026
- [2025.md](2025.md) a [2026.md](2026.md): údaje jednotlivých let
- [2027.md](2027.md): údaje roku 2027 s novým názvem firmy, `podklad.md` nepoužívá
- [snimek-2025.json](snimek-2025.json): samostatná kontrola roku 2025, řada let z něj nečte.
  Dne 22. 12. 2026 se jeho vstupy i výsledky shodovaly s přepočtem.

## Příští návštěva

1. Po uzavření roku 2026 ověřit výsledek 65 000 Kč. Pokud se změní, přidat do `2026.md` variantu
   „Skutečnost“ a zde ji vybrat místo varianty „Plán“. Může se tím změnit i ztráta, která zbude na rok 2027.
2. Potvrdit podle účetnictví, že starší zisk k rozdělení je na začátku let 2026 a 2027 nula.
   Je odvozen z nulového stavu na začátku roku 2025 a z výsledků dalších let.
   Uvedenou daň firmy neovlivňuje.
3. Po uzavření roku 2027 ověřit výsledek 170 000 Kč. Pokud se změní, přidat do `2027.md` variantu
   „Skutečnost“ a zde ji vybrat.
4. Pro rok 2028 založit `2028.md` podle `2027.md`. Podle plánu už ze ztráty za rok 2025 nic nezbude.

Přepočet a kontrola:

```bash
./berne roky plan.md --subjekt jerab --ucel dppo --striktni --json
./berne snimek porovnej snimek-2025.json --json
```
