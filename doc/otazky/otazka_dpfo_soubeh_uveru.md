# Souběh starých a nových úvěrů na bydlení (§ 15 odst. 4)

[Výkladové otázky](../otazky.md) · Otázka 8 · Částečně vyřešeno · `otazka_dpfo_soubeh_uveru`

Přechodné ustanovení zákona č. 386/2020 Sb. ponechává bytovým potřebám obstaraným před 1. 1. 2021 dosavadní limit 300
000 Kč. Souběh s novým úvěrem výslovně neřeší. Podle metodiky Finanční správy se nejdřív uplatní nové úvěry do 150 000
Kč a součet úroků ze všech úvěrů do 300 000 Kč. Model tento postup přebírá. [Informace Finanční správy](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf),
[čl. IV body 3 a 4](../../sources/esbirka/sb-2020-386/2021-01-01.md)

**Otevřeno.** Jak se společný strop krátí, když domácnost platila úroky jen po část roku? Metodika uvádí jen
celoroční příklady. Dosavadní § 15 odst. 4 krátí „tuto maximální částku“ na dvanáctiny „za každý měsíc placení
úroků“. [Znění k 3. 11. 2020](../../sources/esbirka/sb-1992-586/2020-11-03.md)

- **Čtení A (model):** strop 300 000 Kč se krátí podle počtu měsíců, ve kterých domácnost platila úroky
  z kteréhokoli úvěru. Vstup `urokyDomacnostMesicu` tento počet udává. Bez něj knihovna předpokládá úplný překryv
  obou období, CLI údaj při souběhu po část roku vyžaduje.
- **Čtení B:** krátí se jen limit každého režimu zvlášť a společný strop zůstává 300 000 Kč.
- **Dopad:** jen při souběhu, kdy oba úvěry trvaly kratší dobu než rok. Při šesti společných měsících, úrocích
  75 000 Kč z nového a 150 000 Kč ze starého úvěru dává čtení A odpočet 150 000 Kč a čtení B 225 000 Kč. Navazují-li
  obě období na sebe, vychází 225 000 Kč podle obou čtení (věta `mixed_interest_partial_year`).
