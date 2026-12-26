# Proč to účetní vyšlo jinak

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Účetní poslala přiznání s daní 44 256 Kč. Podle mého scénáře má být 21 936 Kč. Kdo z nás má pravdu a na co se mám
zeptat? Stejně tápe zaměstnanec nad ročním zúčtováním nebo podnikatel, kterému kalkulačka na webu ukázala jinou částku.

Když mám přiznání v XML, najde [kontrola EPO](../epo.md#kontrola-xml) řádky, které se liší. Proč se liší, musím zjistit
sám. Z výplatní pásky, e-mailu nebo kalkulačky často znám jen výsledek a pár mezisoučtů.

**Cílem je z rozdílu částek dojít k jedné konkrétní otázce.** Například „Uplatnila jste obě děti?“ místo
„Nějak mi to nesedí“. Pomůže to, když odpověď na ni rozdíl skutečně vysvětlí.

## Návrh

Uživatel by ke svému scénáři zadal cizí výsledek a řádky, které zná. Nástroj by scénář postupně měnil
a hledal úpravy, po kterých vyjdou přesně stejné částky. Zkoušel by tři druhy příčin.

1. **Jiný údaj.** Chybějící dítě, zapomenuté úroky, mzda za jedenáct měsíců, prodej bez pořizovací ceny.
   Přepočet variant už umí [citlivost](../nastroje.md#citlivost-varianty), chybí seznam obvyklých omylů.
2. **Jiný výklad nebo zaokrouhlení.** Nemusí jít o chybu. Rozdíl mohou způsobit [otevřené otázky](../otazky.md)
   i [korekce podle formulářů](../hranice-modelu.md#korekce-podle-formulářů).
3. **Jinak použité pravidlo.** Obrácené porovnání, vynechaný strop nebo hodnota z minulého roku. Pokažená pravidla i
   [částky](../overeni.md#které-částky-případy-hlídají) už vyrábějí [zkoušky modelu](../overeni.md#které-chyby-odmítnou-věty), jen je neporovnávají s cizím výsledkem.

Výstupem by byla všechna nalezená vysvětlení od nejjednoduššího. Když jich zbude víc, nástroj řekne,
který další řádek by mezi nimi rozhodl. Když žádné nenajde, přizná to.

## Co jsme vyzkoušeli

Vzali jsme [zaměstnance s dvěma dětmi, úroky z hypotéky a prodejem cenných papírů](../../examples/scenare/domacnost.md) ve variantě „O korunu víc“.
Připravili jsme dvanáct chyb v zadání, čtyři u dětí, po třech u úroků a prodeje a dvě u mzdy. Zkusili jsme je po jedné a
po dvou z různých oblastí. Tabulka ukazuje, u kolika zadání šlo příčinu určit jednoznačně.

| Co o cizím výpočtu víme | Jedna chyba | Jedna nebo dvě chyby |
| --- | ---: | ---: |
| Jen daň po bonusu | 8 z 12 | 14 z 65 |
| Navíc dílčí základ ze zaměstnání (§ 6) | 12 z 12 | 65 z 65 |

- **Jedno číslo nestačí.** Vynechaný prodej sníží daň o 7 500 Kč, chybějící měsíční mzda 50 000 Kč také.
  Stejnou daň vysvětlovaly až tři různé kombinace.
- **Jeden vhodný řádek může rozhodnout.** V tomto příkladu stačil dílčí základ podle § 6. Jinde to může být jiný řádek.
- **Stejný výsledek neznamená stejný výpočet.** Zisk z prodeje omylem přičtený ke mzdě daň nezměnil vůbec.
  Zahraniční příjmy, pojistné nebo bonus by taková záměna změnit mohla.
- **Čas nevadí.** Model spočítal všechny varianty najednou za zlomek sekundy.

Jde o jediný příklad a chyby jsme vybrali sami. Jiné výklady ani pokažená pravidla jsme nezkoušeli.

## Kde by se postup dal použít dál

- **Studijní materiály.** Z odpovědi studenta by šlo poznat, [který omyl udělal](studijni-materialy.md#jak-ověřit-a-vysvětlit-řešení).
- **Oponentura.** U chybné částky v knize by nález uvedl i to, [jak nejspíš vznikla](oponentura-publikaci.md).
- **Naše ověření.** Stejně by šlo hledat příčinu, když se model neshodne s [vnějším případem](../../validation/README.md).

## Na co si dát pozor

- **Shoda částek není důkaz.** Nástroj najde možné vysvětlení. Potvrdit ho musí ten, kdo cizí výpočet dělal.
- **Chyba může být u nás.** [Soudní rozhodnutí](../rozhodnuti/0066-2026-12-25-soudni-rozhodnuti.md) odhalila dvě chyby
  v našem výpočtu. Výstup proto nesmí předpokládat, že pravdu má model.
- **Čím víc příčin zkoušíme, tím víc jich náhodou sedí.** Pořadí vysvětlení a doplňující řádek jsou proto stejně
  důležité jako samotné hledání.

## Otevřené otázky

- Které omyly se v praxi opravdu opakují a kde o nich najdeme doklad?
- Které řádky má uživatel po ruce u výplatní pásky, ročního zúčtování a přiznání?
- Kolik vysvětlení zbude u podnikatele, kde se do výsledku promítá daň, obě pojistná a zálohy?
- Má se u dvou současných chyb hledat dál, nebo už raději požádat o další řádek?
