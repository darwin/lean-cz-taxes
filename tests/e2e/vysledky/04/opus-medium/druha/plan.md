# Vedlejší živnost 2025 – důchodové pojistné

Uživatel: běžná (volná) živnost, příjmy 279 339 Kč, výdajový paušál 60 %.
Vedlejší činnost všech 12 měsíců roku 2025, bez vyloučených měsíců,
bez dobrovolného přihlášení k důchodovému pojištění. Zdravotní minimum 0 měsíců.
Česká rezidence, základní sleva na poplatníka, jiné příjmy, slevy ani odpočty neuvedeny.

Otázka: vzniká účast na důchodovém pojištění a jaký je dopad postupu formuláře
(korekce = formulare, výchozí) oproti čistému modelu (příloha cisty-model.md, korekce = zadne).

Zatím nezadáno: zaplacené zálohy na pojistné a daň za 2025 (potřebné jen pro doplatek).

```dane
verze 1
rok 2025
varianta "Skutečnost"
    osvc.zivnost = 279339              # zdroj: uživatel, příjmy za 2025
    osvc.vydaje = "pausal"             # 60 % u volné živnosti
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12

varianta "Tržba o korunu nižší" z "Skutečnost"
    osvc.zivnost = 279338              # hypotéza: o 1 Kč nižší příjmy než skutečnost
```

Výsledek z 20.12.2026 (účel odvody):

| | Postup formuláře | Čistý model |
|---|---|---|
| Výdaje 60 % | 167 603 Kč (zaokrouhleno, ř. 102) | 167 603,40 Kč |
| Dílčí základ § 7 | 111 736 Kč | 111 735,60 Kč |
| Rozhodná částka | 111 736 Kč | 111 736 Kč |
| Účast na důchodovém | ano | ne |
| Důchodové pojistné | 17 948 Kč | 0 Kč |
| Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
| Daň po slevách | 0 Kč | 0 Kč |
| Odvody celkem | 25 491 Kč | 7 543 Kč |

Korekce: EPO zaokrouhluje procentní výdaje každé činnosti na celé koruny
před součtem na ř. 102 (v modelu overeno = true).

Hypotéza „Tržba o korunu nižší“ (279 338 Kč), výsledek z 20.12.2026, postup formuláře
(korekce = formulare), účel odvody:

| | Skutečnost | Tržba o korunu nižší |
|---|---|---|
| Příjmy | 279 339 Kč | 279 338 Kč |
| Výdaje 60 % (ř. 102) | 167 603 Kč (z 167 603,40) | 167 603 Kč (z 167 602,80) |
| Dílčí základ § 7 | 111 736 Kč | 111 735 Kč |
| Rezerva k rozhodné částce 111 736 Kč | 0 Kč | −1 Kč |
| Účast na důchodovém | ano | ne |
| Důchodové pojistné | 17 948 Kč | 0 Kč |
| Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
| Daň po slevách | 0 Kč | 0 Kč |
| Odvody celkem | 25 491 Kč | 7 543 Kč |

Zaokrouhlení výdajů nahoru zde základ nezvedá, ale snižuje (111 735,20 → 111 735 Kč).
Hypotéza není v cisty-model.md; bez korekce by základ 111 735,20 Kč byl také pod
rozhodnou částkou (dopočet ručně, nespuštěno).

Příště: doplnit zaplacené zálohy za 2025 a případně spočítat doplatky a zálohy na 2026.

Zopakování:

    ./cz-tax check plan.md --ucel odvody --strict --json
    ./cz-tax check plan.md --ucel duchodove --strict --json
    ./cz-tax run plan.md --ucel odvody --json
    ./cz-tax run cisty-model.md --ucel odvody --json
