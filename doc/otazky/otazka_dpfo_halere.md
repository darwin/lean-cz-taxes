# Přesnost mezivýsledků před zaokrouhlením základu (§ 16 odst. 2)

[Výkladové otázky](../otazky.md) · Otázka 9 · Částečně vyřešeno · `otazka_dpfo_halere`

> Daň se vypočte ze základu daně sníženého o nezdanitelné části základu daně a o odčitatelné položky od základu
> daně a zaokrouhleného na celá sta Kč dolů

Paušální výdaje ani strop darů nemusí vyjít na celé koruny. [§ 16 odst. 2](../../sources/esbirka/sb-1992-586/2026-08-01.md#-16)
zaokrouhluje až snížený základ na stovky dolů. [§ 146 odst. 3 daňového řádu](../../sources/esbirka/sb-2009-280/2026-01-01.md#-146)
stanoví pro výpočty s ukazateli přesnost na dvě desetinná místa a zakazuje postupné zaokrouhlování.
[Pokyny k přiznání](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2) i
[k příloze č. 2](https://financnisprava.gov.cz/assets/tiskopisy/5405-P2_22.pdf#page=2) zároveň vyžadují
uvádět částky v celých Kč.

**Částečně vyřešeno 21. 12. 2026.** U procentních výdajů podle § 7 a § 9 máme pro roky 2020 až 2026
[doložený postup EPO](#výdaje-procentem-a-dopad-na-pojistné). Podle [rozhodnutí 0011](../rozhodnuti/0011-2026-12-12-korekce-formularu.md) ho reprodukují [korekce `formular.vydaje-7` a `formular.vydaje-9`](../../model/CzFixes/Formulare/Zdp/Dpfo.lean). U
[stropu odpočtu darů](#strop-darů-v-přiznání-za-roky-2025-a-2026) zůstává otevřené, jak převést haléře na celé koruny. Částku zadává poplatník a EPO ji v ověřených
případech převzalo beze změny. Protokol chyb ji porovná se stropem zaokrouhleným na celé koruny.

- **Čtení A (čistý model):** mezivýsledky zůstávají přesné zlomky koruny až do zaokrouhlení sníženého základu na stovky.
- **Čtení B (celé koruny):** každý řádek přiznání se uvede v celých Kč, tedy i výdaje procentem z příjmů a odpočet
  darů.
- **Výchozí výpočet** používá čtení B u procentních výdajů a čtení A u stropu darů. Volbou `"korekce": "zadne"`
  zachováte přesné částky i u výdajů. Samotné chování EPO neurčuje, jaké zaokrouhlení vyžaduje zákon.
- **Dopad:** snížený základ se může lišit o jednu stovku, daň podle § 16 tedy o 15 Kč (v horním pásmu o 23 Kč),
  a to oběma směry. Při mzdě 300 142 Kč a daru 100 000 Kč odečte model 90 042,60 Kč a zdaní 210 000 Kč. V celých
  Kč strop dodrží nejvýše 90 042 Kč, základ pak vyjde 210 100 Kč a daň o 15 Kč vyšší (věta `fractional_gift_cap`).
  Při mzdě 300 097 Kč, živnosti 4 Kč a nájmu 2 Kč dá čistý model základ 300 100 Kč (věta `combined_business_and_rent`).
  Kdyby se oba výdaje zaokrouhlily nahoru, vyšel by základ 300 000 Kč a daň o 15 Kč nižší.
- **Dopad na pojistné OSVČ:** zdravotní i důchodové pojistné se liší nejvýše o 1 Kč. Výjimkou je účast na
  důchodovém pojištění při vedlejší činnosti, o které rozhoduje jediná koruna dílčího základu § 7. Živnost
  s příjmy 293 801 Kč a paušálem 60 % má přesný dílčí základ 117 520,40 Kč, pod rozhodnou částkou 117 521 Kč, a
  pojistné nulové. Při zaokrouhlení výdajů dolů by vyšel základ 117 521 Kč a pojistné 18 877 Kč (věta
  `fractional_base_below_threshold_2026`). S korekcí podle EPO dosáhne živnost této hranice až při příjmech
  293 802 Kč (věta [`secondary_threshold_2026`](../../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean)).

## Strop darů v přiznání za roky 2025 a 2026

[§ 1 odst. 1 zákona č. 128/2022 Sb.](../../sources/esbirka/sb-2022-128/2025-02-11.md#-1) omezuje odpočet na 30 % základu.
Jak převést vypočtený strop na celé koruny, neuvádí
[pokyn GFŘ D-59 k § 15 odst. 1, str. 16](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf#page=16),
ani pokyny k oběma přiznáním. Směr zaokrouhlení stanoví až u sníženého základu daně.

| Přiznání | Strop odpočtu | Zaokrouhlený základ | Pokyny 2025 | Pokyny 2026 |
| --- | --- | --- | --- | --- |
| Plné | ř. 46 do 30 % ř. 42 | ř. 56 | [vzor 33](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_33.pdf#page=2) | [vzor 34](https://financnisprava.gov.cz/assets/tiskopisy/5405-1_34.pdf#page=2) |
| Zjednodušené | ř. 25 do 30 % ř. 24 | ř. 32 | [vzor 10](https://financnisprava.gov.cz/assets/tiskopisy/5405-D-1_10.pdf#page=2) | [vzor 11](https://financnisprava.gov.cz/assets/tiskopisy/5405-D-1_11.pdf#page=2) |

V obou strukturách EPO,
[DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7) a
[DPFZC2](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFZC2), má uplatněný
odpočet (`kc_op15_8`) nula desetinných míst.
[Tiskopis pro rok 2026](https://financnisprava.gov.cz/assets/tiskopisy/5405_30.pdf) je statické PDF. Při základu
300 142 Kč a daru 100 000 Kč činí strop 90 042,60 Kč, model ho odečte přesně a po slevě mu vyjde daň 660 Kč. EPO
převzalo každou částku, kterou poplatník zadal.

| Zadaný odpočet | Zaokrouhlený základ | Daň po slevě | Proti modelu |
| ---: | ---: | ---: | --- |
| 90 043 Kč | 210 000 Kč | 660 Kč | shodně, strop překročen o 40 haléřů |
| 90 042 Kč | 210 100 Kč | 675 Kč | o 15 Kč více, 60 haléřů stropu nevyužito |
| 100 000 Kč | 200 100 Kč | 0 Kč | odpočet nad zákonným stropem |

Stejně počítalo plné přiznání za rok [2025](../../validation/formulare/dpfdp7.json) (ověřeno 9. 12. 2026) a
[2026](../../validation/formulare/dpfdp7-prilohy.json) i [zjednodušené za rok 2026](../../validation/formulare/dpfzc2.json)
(obě ověřena 12. 12. 2026). Přepočet ani kontrola stránky na překročení stropu neupozornily.

**Upozorní na něj až protokol chyb a strop přitom zaokrouhlí matematicky na celé koruny.** Vyšší odpočet označí za
závažnou propustnou chybu 1502, podání nezablokuje. Plné i zjednodušené přiznání za rok 2025 dopadlo 29. 12. 2026
v EPO 52.2.1.13292 stejně, poslední řádek tabulky jsme zkoušeli jen v plném.

| Základ | Přesný strop | Zadaný odpočet | Protokol chyb |
| ---: | ---: | ---: | --- |
| 300 141 Kč | 90 042,30 Kč | 90 043 Kč | chyba 1502, strop uvádí jako 90 042 Kč |
| 300 142 Kč | 90 042,60 Kč | 90 043 Kč | bez chyby |
| 300 142 Kč | 90 042,60 Kč | 90 044 Kč | chyba 1502, strop uvádí jako 90 043 Kč |
| 300 145 Kč | 90 043,50 Kč | 90 044 Kč | bez chyby |

Protokol dokládá, jaký odpočet formulář přijme bez výhrad. Samotnou částku dál určuje poplatník, korekci stropu proto
modul `CzFixes.Formulare` neobsahuje. Pro určení postupu správce daně hledáme jeho výslovný výklad nebo úřední příklad,
ve kterém je známá hodnota daru, strop vychází na haléře a zdroj uvádí maximální odpočet nebo výslednou daň rozlišující
obě čtení.

## Výdaje procentem a dopad na pojistné

- **Výdaje procentem z příjmů ve formuláři** (ověřeno za roky 2020 až 2026). Přílohy č. 1 a č. 2 dopočítávají výdaje
  samy a zapisují je v celých Kč, zaokrouhlené matematicky. Dílčí základ pak vychází v celých Kč. U výdajů procentem
  tedy formulář postupuje podle čtení B. Záznamy běhů za roky [2020](../../validation/formulare/dpfdp5-prilohy.json), [2021 až 2023](../../validation/formulare/dpfdp6-prilohy.json) a [2024 až 2026](../../validation/formulare/dpfdp7-prilohy.json)

  | Příjmy a sazba | Přesné výdaje | Výdaje ve formuláři | Dílčí základ ve formuláři | Dílčí základ v čistém modelu |
  | --- | ---: | ---: | ---: | ---: |
  | živnost 263 799 Kč, 60 % | 158 279,40 Kč | 158 279 Kč | 105 520 Kč | 105 519,60 Kč |
  | nájem 300 005 Kč, 30 % | 90 001,50 Kč | 90 002 Kč | 210 003 Kč | 210 003,50 Kč |
  | živnost 279 339 Kč, 60 % | 167 603,40 Kč | 167 603 Kč | 111 736 Kč | 111 735,60 Kč |
  | živnost 279 338 Kč, 60 % | 167 602,80 Kč | 167 603 Kč | 111 735 Kč | 111 735,20 Kč |
  | nájem 400 005 Kč, 30 % | 120 001,50 Kč | 120 002 Kč | 280 003 Kč | 280 003,50 Kč |

  Základ 111 736 Kč je rozhodnou částkou vedlejší činnosti roku 2025. Přehled ČSSZ z něj podle tabulky níže vyměří
  pojistné 17 948 Kč, kdežto model s přesným základem 111 735,60 Kč účast nezakládá. Při příjmech 293 801 Kč v roce 2026
  dá výchozí režim výdaje 176 281 Kč a základ 117 520 Kč, tedy bez účasti stejně jako čistý model. Při 293 802 Kč už
  vyjde 117 521 Kč a pojistné 18 877 Kč. Čistý základ 117 520,80 Kč účast nezakládá. Při mzdě 600 000 Kč potvrdila
  příloha č. 1 EPO za rok 2026 oba základy. Ověřit ještě zbývá přenos částek do přehledu ČSSZ za tentýž rok.

- Ověření v živém přehledu ČSSZ za rok 2025 (OSVC_2025 v1.04, 9. 12. 2026) ukázalo následující hodnoty. Při přepnutí
  modelu na rok 2025 souhlasí všechny porovnávané řádky. Poslední sloupec zachovává srovnání stejného vstupu s rokem
  2026. Řádky 31 a 32.1 obsahují vyměřovací základ a pojistné. [Záznam vstupů a řádků](../../validation/formulare/cssz-osvc.json), [přehled ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025)

  | Činnost po celý rok | Dílčí základ § 7 | Ř. 31 v roce 2025 | Ř. 32.1 v roce 2025 | Pojistné v modelu 2026 |
  | --- | ---: | ---: | ---: | ---: |
  | Hlavní | 373 953 Kč | 205 675 Kč | 60 058 Kč | 60 058 Kč |
  | Vedlejší | 111 735 Kč | 0 Kč | 0 Kč | 0 Kč |
  | Vedlejší | 111 736 Kč | 61 464 Kč | 17 948 Kč | 0 Kč |
  | Vedlejší | 117 520 Kč | 64 636 Kč | 18 874 Kč | 0 Kč |
  | Vedlejší | 117 521 Kč | 64 637 Kč | 18 875 Kč | 18 877 Kč |

  V roce 2026 vstupuje u vedlejší činnosti do pojistného nejméně 64 644 Kč za celý rok účasti. V roce 2025 činilo
  minimum 61 464 Kč a účast vznikala od 111 736 Kč. Hranici 117 521 Kč pro rok 2026 potvrzuje přímo ČSSZ.
  [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)

## Další ověření

Po zveřejnění [přehledu ČSSZ za rok 2026](../../BACKLOG.md#sledovat) zbývá ověřit pojistné při hlavní činnosti a na obou stranách hranice účasti
při vedlejší činnosti. Kontrolu stropu darů zbývá zopakovat za rok 2026. Přiznání lze podat až od 1. 1. 2027. Do té doby
EPO hlásí kritickou chybu 358 a propustné chyby nevypíše.
