# Plán: daň z nájmu bytu za rok 2026

## Zadání

- Rok 2026, česká daňová rezidence, základní sleva na poplatníka.
- Jediný příjem: soukromý dlouhodobý nájem bytu podle § 9 ZDP, 360 000 Kč za rok.
- Výdaje procentem z příjmů (paušál 30 %). Metodu mezi roky neměníme.
- Počítá se pouze roční daň z příjmů (účel `dan`). Pojistné se z nájmu neplatí.
- Bez dalších slev, odpočtů a příjmů.

## Výsledek (ověřeno 20.12.2026)

- Základ daně § 9: 252 000 Kč (360 000 − 108 000).
- Daň 15 %: 37 800 Kč, po slevě na poplatníka 30 840 Kč: **6 960 Kč**.
- Po dani zůstane 353 040 Kč, skutečné náklady na byt nejsou odečteny.
- Daň přesahuje 200 Kč, za rok 2026 je třeba podat přiznání.

## Alternativa: skutečné výdaje (ověřeno 20.12.2026)

- Samostatná varianta téhož roku „Skutečné výdaje“ odvozená z „Plán“: místo paušálu
  skutečné uznatelné výdaje 120 000 Kč. Původní plán zůstává beze změny.
- Základ daně § 9: 240 000 Kč (360 000 − 120 000).
- Daň 15 %: 36 000 Kč, po slevě na poplatníka 30 840 Kč: **5 160 Kč**.
- Proti paušálu nižší o 1 800 Kč (výdaje vyšší o 12 000 Kč × 15 %).
- Skutečné výdaje je třeba doložit evidencí a doklady. Paušál převyšuje jen do 108 000 Kč.

## Na příští návštěvu

- Až budete znát skutečný příjem za rok 2026, doplňte ho do nové varianty „Skutečnost“ se zdrojem.
  Původní plán nechte beze změny.
- Pokud přibude jiný příjem, třeba mzda, sleva na poplatníka se uplatní nejprve tam
  a daň z nájmu může vzrůst až na 37 800 Kč.
- Zopakování výpočtu: `./cz-tax run plan.md --ucel dan --json`.

```dane
verze 1
rok 2026

najem:
    prijmy = 360 000 zdroj "Údaj od uživatele, plán na rok 2026"
    vydaje = pausal

varianta Plán

varianta "Skutečné výdaje" z "Plán"
    najem.vydaje = skutecne
    najem.skutecneVydaje = 120 000 zdroj "Údaj od uživatele, samostatná alternativa pro rok 2026"
```
