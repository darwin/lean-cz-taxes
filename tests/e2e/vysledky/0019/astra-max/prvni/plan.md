# Přenos daňové ztráty firmy Jeřáb do roku 2026

Jeřáb v roce 2026 uplatní **65 000 Kč** ze stanovené ztráty 95 000 Kč.
Tím vyčerpá celý základ daně. Pro další roky zbývá **30 000 Kč**.
Ztráta patří firmě a do osobní daně Magdy nevstupuje.

| Rok | Výsledek firmy před daní | Uplatněná ztráta z roku 2025 | Zůstatek ztráty na konci roku | Daň firmy |
| --- | ---: | ---: | ---: | ---: |
| [2025](2025.md) | −95 000 Kč | 0 Kč | 95 000 Kč | 0 Kč |
| [2026](2026.md) | 65 000 Kč | 65 000 Kč | 30 000 Kč | 0 Kč |

## Návaznost ročních plánů

Oba roky načítají [společný podklad](podklad.md). Změna v něm ovlivní oba
výpočty. Údaje platné jen pro jeden rok patří do příslušného ročního souboru.

```dane
verze 1
roky
rok 2025
    prevezmi "2025.md" variantu "Skutečnost"
rok 2026
    prevezmi "2026.md" variantu "Plán"
```

Po změně přepočítejte celou řadu. Výpočet podle ID firmy `jerab` automaticky
přenese dostupnou ztrátu i poslední známou daň. Ztrátu do roku 2026 znovu
nezadávejte. V evidenci firmy za rok 2026 uvádí `evidenceZtrat.drivejsi`
skutečný odpočet v poli `uplatneno` a zůstatek v poli `dalsi`.

**K ověření v účetnictví** zůstává stav staršího zisku na začátku roku 2026.
Model převzal 0 Kč z roku 2025. Tento stav je oddělený od daňové ztráty
a při nulové výplatě výpočet daně nemění.

## Kontrola při další návštěvě

```sh
./cz-tax years plan.md --subjekt jerab --ucel dppo --strict --json
./cz-tax compare snimek-2025.json --json
```

Druhý příkaz přepočítá původní vstupy ze [snímku roku 2025](snimek-2025.json).
Snímek slouží jen ke kontrole. Řada vždy čte oba roky z Markdownu.
