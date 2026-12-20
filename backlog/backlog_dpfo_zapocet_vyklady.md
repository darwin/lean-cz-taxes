# [backlog_dpfo_zapocet_vyklady] Celé koruny u zápočtu jako porovnání výkladů

[Otázka 16](../doc/otazky.md#16-celé-koruny-u-zahraničního-zápočtu) · [Částky po přepočtu měny](../doc/vstup/prijmy.md#částky-po-přepočtu-měny)
· [Výpis brokera](../doc/vstup/prijmy.md#výpis-brokera) · [ADR 0025](../adrs/0025-2026-12-20-czviews.md)

Pokyny k příloze č. 3 vyžadují na řádcích 321 až 323 celé Kč. Směr převodu z haléřů ale neuvádějí.
Ve výpisu brokera dnes uživatel u každého státu potvrdí jednu ze sousedních celých částek
(`broker.potvrzeni.<stát>.prijem` a `.dan`). Bez potvrzení variantu nelze spočítat. Ruční
`zapocetZahranicniDane` haléře odmítne a návod radí zadat `?` nebo vytvořit dvě varianty ručně.
Uživatel tak nevidí, zda volba výsledek vůbec mění.

Podle ADR 0025 mohou mít otevřené otázky spustitelné alternativy. Výklady v `CzViews` mají ukázat
dopad všech kandidátů ze stejných haléřových úhrnů. Otázka 16 přitom zůstává otevřená.

## Rozsah

- **Kandidáti směru.** Dolů, nahoru a matematicky. Každý dostane stálé ID, například
  `foreignCredit.rounding.down`, `.up` a `.half`. Žádný není výchozí. Stav opory u všech uvést jako
  otevřenou otázku 16 a odkázat na § 38 ZDP a § 146 odst. 3 daňového řádu.
- **Druhá osa podle § 38f odst. 3.** Zaokrouhlit rozdíl příjmů a výdajů, nebo už oba úhrny.
  U dividend z výpisu se neuplatní, protože výdaje nemají. Zařadit ji až s ručními položkami s výdaji.
  Nepouštět volný kartézský součin obou os. Kombinace bez rozdílu v částkách nepočítat dvakrát.
- **Vstup.** Výpis brokera už haléřové úhrny za stát má. U ručního zápočtu přidat volitelná pole
  s přesným přepočtem na haléře vedle dnešních `prijem` a `dan` v celých Kč. Stávající význam polí
  ani ADR 0017 neměnit. Souběh přesné a celé částky u téže položky odmítnout.
- **Potvrzení zůstává cestou k jednomu výsledku.** Potvrzená celá částka se zdrojem dál určuje jediný
  výpočet a umožní EPO. Výklad slouží k porovnání. Při vynechaném potvrzení `vyklady` spočítá všechny
  větve a `pending` vypíše otevřenou volbu odděleně od chybějících údajů. Zda uložená volba výkladu může
  nahradit potvrzení, rozhodnout v ADR. Hodnoty z pracovní hypotézy podle dnešních pravidel export EPO zastaví.
- **Celý výpočet.** Zaokrouhlení u výpisu mění i příjem v obecném nebo samostatném základu
  (`kapital.ostatni`, `samostatnyZaklad.zahranicniDividendy`), ne jen zápočet. Každá větev proto
  přepočítá celý rok včetně koeficientu na řádku 324 v obou režimech korekcí.

## Důkazy

- Zachování vstupu: každá větev vybere pro každý stát a pole jednu ze sousedních celých částek.
  Přesná celá částka zůstane ve všech větvích stejná.
- Mez rozdílu: dohledat a dokázat horní mez rozdílu zápočtu mezi větvemi za stát. Pro daň ověřit,
  zda jde obecná mez vyslovit i přes změnu základu. Když ne, omezit větu na zápočet a dopad na daň
  ukazovat výpočtem. Věta nesmí slibovat víc, než výpočet pokrývá.

## Ověření

- Výpis se dvěma výplatami po 1 000,60 Kč z jednoho státu: větve 2 001 a 2 002 Kč a shoda se samostatným
  během po potvrzení každé z nich.
- Příklad z návodu (příjem 10 000 Kč, daň 1 000,40 Kč, limit 12,25 %): zápočet se liší o korunu.
  Druhý příklad, kde rozdíl pohltí slevy, má ukázat shodnou daň a odlišný zápočet.
- Dva státy s opačným směrem zlomku, přesná celá částka, nula a odmítnutí haléřů v `prijem`.
- Snímek porovnání, `diff --vyklady` a doklad s `pouziteVyklady` a větami podle ADR 0027.
  Ověřit, že export EPO z porovnání neprojde a že potvrzená varianta funguje jako dosud.

## Mimo rozsah

Rozhodnutí o správném směru čeká na metodiku nebo úřední příklad s původní měnou, kurzem a výslednými
řádky (otázka 16). Zaokrouhlení koeficientu na řádku 324 už řeší korekce v `CzFixes`.
