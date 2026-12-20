# Jeřáb servis – využití daňové ztráty z roku 2025

V roce 2027 Jeřáb servis uplatní zbývajících **30 000 Kč**. Z výsledku
170 000 Kč po odpočtu zůstane základ daně 140 000 Kč. Při sazbě 21 %
vyjde roční daň firmy na **29 400 Kč**. Ztráta tím bude vyčerpaná.

Výpočet předpokládá, že Jeřáb v roce 2026 podle plánu uplatní **65 000 Kč**
ze stanovené ztráty 95 000 Kč. Tím sníží základ daně za rok 2026 na nulu.
Ztráta patří firmě a do osobní daně Magdy nevstupuje.

| Rok | Výsledek před daní | Uplatněná ztráta | Zbývající ztráta | Základ daně | Daň firmy |
| --- | ---: | ---: | ---: | ---: | ---: |
| [2025](2025.md) – skutečnost | −95 000 Kč | 0 Kč | 95 000 Kč | 0 Kč | 0 Kč |
| [2026](2026.md) – plán | 65 000 Kč | 65 000 Kč | 30 000 Kč | 0 Kč | 0 Kč |
| [2027](2027.md) – plán | 170 000 Kč | 30 000 Kč | 0 Kč | 140 000 Kč | 29 400 Kč |

## Návaznost ročních plánů

Roky 2025 a 2026 načítají [společný podklad](podklad.md) s původním názvem
Jeřáb. Od roku 2027 se stejná firma jmenuje Jeřáb servis. Nový název
a nezměněné údaje o Magdě a firmě jsou přímo v [ročním plánu](2027.md).

```dane
verze 1
roky
rok 2025
    prevezmi "2025.md" variantu "Skutečnost"
rok 2026
    prevezmi "2026.md" variantu "Plán"
rok 2027
    prevezmi "2027.md" variantu "Plán"
```

Po změně přepočítejte celou řadu. Výpočet podle ID firmy `jerab` automaticky
přenese dostupnou ztrátu i poslední známou daň. Ztrátu do dalších let znovu
nezadávejte. V evidenci firmy za roky 2026 a 2027 uvádí `evidenceZtrat.drivejsi`
skutečný odpočet v poli `uplatneno` a zůstatek v poli `dalsi`.

**K ověření v účetnictví** zůstává stav staršího zisku na začátku let 2026
a 2027. Model v obou letech převzal 0 Kč. Tento stav je oddělený od daňové ztráty
a při nulové výplatě výpočet daně nemění.

## Kontrola při další návštěvě

Původní vstupy i výsledek za rok 2025 se při přepočtu shodovaly
s [uloženým snímkem](snimek-2025.json). Shodoval se i celý nový snímek
získaný z `2025.md` a `podklad.md`. Přidání roku 2027 nezměnilo výpočty
za roky 2025 a 2026.

```sh
./cz-tax years plan.md --subjekt jerab --ucel dppo --strict --json
./cz-tax compare snimek-2025.json --json
./cz-tax snapshot 2025.md --subjekt jerab --ucel dppo --strict | cmp - snimek-2025.json
```

První příkaz přepočítá řadu z ročních souborů. Druhý přepočítá původní
vstupy ze snímku. Třetí porovná celý snímek z aktuálních souborů
s uloženým originálem. Při přesné shodě nic nevypíše.
