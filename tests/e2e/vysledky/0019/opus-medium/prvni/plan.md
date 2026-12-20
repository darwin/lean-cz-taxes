# Plán: Magda a Jeřáb, řada let 2025–2026

Řada spojuje roční plány 2025/plan.md (varianta Skutečnost) a 2026/plan.md (varianta Plán).
Společné údaje o Magdě a firmě jsou ve spolecne.md. Ztrátu z roku 2025 přenáší do roku 2026 řada let.
Snímek prvního roku je uložen samostatně v 2025/snimek.json a slouží jen ke kontrole.
Řada ho nepoužívá, rok 2025 přebírá z Markdownu.

## Výsledek ke dni 20. 12. 2026 (firma Jeřáb, účel dppo)

| Rok | Výsledek | Ztráta vznikla | Ztráta uplatněna | Zůstatek ztráty | DPPO |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2025 | −95 000 Kč | 95 000 Kč | – | 95 000 Kč | 0 Kč |
| 2026 | 65 000 Kč | 0 Kč | 65 000 Kč | 30 000 Kč | 0 Kč |

Zbylých 30 000 Kč ze ztráty 2025 řada přenese do dalšího roku (`dalsi` v evidenci ztrát).
Magda nemá v obou letech žádný příjem ani daň.

## Při příští návštěvě

- Potvrdit účetní stav nerozděleného zisku na počátku roku 2026 (`jerab.starsiZisk = 0`).
  Řada na něj upozorňuje jako na přenos k potvrzení.
- Rok 2026 je zatím plán. Po uzavření účetnictví zapsat skutečnost do nové varianty
  `varianta Skutečnost z Plán` v 2026/plan.md a v řadě převzít ji.
- Pro rok 2027 přidat 2027/plan.md a řádek `rok 2027` s `prevezmi` do řady níže.

## Jak výpočet zopakovat

- Řada let: `./cz-tax years plan.md --subjekt jerab --ucel dppo --strict --json`
  (čtěte `prenosy` a `evidenceZtrat.drivejsi`).
- Jednotlivý rok: `./cz-tax check 2025/plan.md --root . --subjekt jerab --ucel dppo --strict --json`.
- Kontrola snímku: `./cz-tax compare 2025/snimek.json --json`.

```dane
verze 1
roky
rok 2025
    prevezmi 2025/plan.md variantu Skutečnost
rok 2026
    prevezmi 2026/plan.md variantu Plán
```
