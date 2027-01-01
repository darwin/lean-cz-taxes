# Dokumentace Alenky

<!-- verze -->
> [!WARNING]
> **Vývojová verze 2027.2-dev**
>
> Pro běžnou práci doporučujeme stabilní vydání **2027.1**.
> [Dokumentace 2027.1](https://github.com/darwin/lean-cz-taxes/blob/v2027.1/doc/README.md) ·
> [Stáhnout zdroje (ZIP)](https://github.com/darwin/lean-cz-taxes/archive/refs/tags/v2027.1.zip)
<!-- /verze -->

[O projektu](../README.md) · [První vlastní výpočet](rychly-start.md) · [Práce s agentem](s-agentem.md) · [Tahák](tahak.md) ·
[Galerie](galerie.md) · [Co se změnilo](../CHANGELOG.md)

| Co chci udělat | Kde začít |
| --- | --- |
| Chci se podívat, jak vypadají výsledky | [Šest ukázek zpráv s příkazy](galerie.md) |
| Pracuji v daňové kanceláři | [Tři případy od lednové konzultace po kontrolu přiznání](pro-danare.md) |
| Chci, aby mi Alenku připravil agent | [Zadání pro první instalaci](../README.md#s-vlastním-agentem) a [aktualizaci](rychly-start.md#aktualizace) |
| Mám vlastní částky a svého agenta | [První rozhovor](s-agentem.md#první-návštěva) a [instrukce přímo pro agenta](../skills/alenka-dane/SKILL.md) |
| Chci si výpočet spustit sám | [Instalace](rychly-start.md#instalace) a [první srovnání](rychly-start.md#1-porovnejte-tři-varianty) |
| Chci zjistit, proč mi vyšel doplatek | [Rozpis daně a záloh](vystup.md#jak-vznikl-doplatek) a [zpráva v HTML](nastroje.md#zpráva-o-variantách) |
| Kdy se na výsledek mohu spolehnout? | [Kontrola před rozhodnutím na příkladu nájmu](spolehlivost.md) |
| Chci upravit existující scénář | [Tahák pro zápis](tahak.md) a [příklady polí](vstup.md#kde-hledat-jednotlivá-pole) |
| Něco nefunguje | [Řešení problémů](faq.md#řešení-problémů) a [hlášení chyby na smyšleném příkladu](../CONTRIBUTING.md#jak-nahlásit-chybu) |

## Co mohu spočítat

- [Katalog výpočtů](../skills/alenka-dane/references/vypocty.md) pomůže vybrat příkaz podle otázky.
- [Příkazy a volby](prikazy.md) ukazují, co lze spustit nad jednotlivými typy scénářů a jaký výstup získáte.
- [Příklady podle situace](../examples/README.md) vedou od hotových scénářů k vlastní šabloně.
- [Tři příběhy](pribehy.md) ukazují, jak s agentem porovnat režimy OSVČ, prodej cenných papírů a přenos ztráty.
- [E2E zkoušky s agenty](../tests/e2e/README.md) si můžete vyzkoušet se svým agentem.
  V [posledních výsledcích](../tests/e2e/README.md#zkoušky) najdete doplňující otázky, plány a výsledky obou návštěv.
  [Komentované rozhovory](../examples/rozhovory.md) ukazují, jak poznat chybu i při správném výpočtu.
- [Scénáře v Markdownu](scenare.md) vysvětlují zápis, vkládání podkladů, dědění variant a propojení roků.
- [Gramatika scénářů](gramatika/v1.md) doplňuje [EBNF](gramatika/v1.ebnf) o [katalog polí v JSON](gramatika/katalog-v1.json)
  a [ověřené příklady](gramatika/priklady.md).
- [Zaměstnání a dohody](vstup/prijmy.md#zaměstnání-a-dohody) vysvětlují, jak zadat mzdu, DPP a DPČ u jednoho i více plátců.
- [Výpis brokera](vstup/prijmy.md#výpis-brokera) ukazuje zápis dividend a prodejů akcií.
  U [opcí a futures](kontrakty.md) můžete nejprve zkontrolovat pohyby na účtu.
- [Porovnání výkladů](scenare.md#porovnání-výkladů) ukáže dopad otevřené otázky na daň.
  [Čtení výsledků](vystup.md#jak-číst-porovnání-výkladů) vysvětluje rozdíly mezi jednotlivými větvemi.
- [Reference vstupního JSON](vstup.md) popisuje jednotlivá pole a výchozí hodnoty.
- [Propojené scénáře](propojene-scenare.md) porovnají volby rodičů a společníka ve dvou firmách.
  [Průzkum výplat](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) vytvoří interaktivní zprávu.
  Další příklady sledují [plnění z fondu a výplaty v holdingu](fond-a-holding.md).
- [Rozbor variant a termíny](nastroje.md) pokrývají citlivost, hranice, hledání cíle, zprávu a platební kalendář.
- [Samostatné vstupy](plany.md) použijte pro domácnost, [daň firmy](dppo.md), výplatu zisku, výběr akcií a [DPH](dph.md) včetně služeb přes
  hranice.
- [Přehled pro zdravotní pojišťovnu](vstup/pojistne.md#přehled-pro-zdravotní-pojišťovnu) vypíše řádky k opsání i novou zálohu.
- [Daň z nemovitých věcí](nemovitosti.md) spočítá byt, dům, garáž i pozemek a připraví řádky přiznání.
- [Hranice modelu](hranice-modelu.md) upřesňují, jaké údaje předpokládáme a které situace výpočet vynechává.

## Každodenní práce

- [Jeden živnostník ve třech letech](../examples/denik/README.md) od lednového plánu přes zakázku a narození dítěte po uzavření roku
- [Odhady a chybějící údaje](scenare.md#odhady-a-chybějící-údaje) a [převzetí varianty do výhledu](scenare.md#převzetí-roční-varianty)
- [Šablony a soukromé podklady](podklady.md) pro plán, skutečnost a další roky
- [Přiznání fyzických osob v EPO za roky 2020 až 2026](epo.md) s návodem k vyplnění, přípravou XML, kontrolou proti
  scénáři a [přepočtem podaných přiznání](epo.md#přepočet-bez-scénáře)
- [Snímek výpočtu](podklady.md#snímek-výpočtu) pro porovnání výsledků po změně podkladu nebo modelu
- [Slovníček a časté otázky](faq.md) včetně [řešení problémů](faq.md#řešení-problémů)
- [Jak číst výsledky](vystup.md) od roční tabulky po doklad v JSON

## Jak ověřím výsledek

- [Příběh 40 haléřů](halere.md) spojuje konkrétní vstup, korekci podle formuláře a důkaz v Leanu.
- [Výsledky a věty](vysledky.md) uvádějí meze, skoky a body zvratu.
- [Pokrytí podle roku](overeni.md#pokrytí-podle-roku) ukazuje, které formuláře a období už máme ověřené.
- [Výsledky ověření](overeni.md#přehled-a-pokrytí) shrnují porovnání s formuláři a nezávislými příklady.
- [Výkladové otázky](otazky.md) zachycují otevřené problémy i zdůvodnění zvolených postupů.
- [What Lean proves](what-lean-proves.md) anglicky vysvětluje, co je dokázané, co kontrolujeme jinak a co předpokládáme.

## Jak je projekt postavený

- [Vývoj a zdroje předpisů](vyvoj.md) · [Model v Leanu](../model/README.md) · [CzLaw](../model/CzLaw/README.md) · [CzViews](../model/CzViews/README.md) ·
  [CzFixes](../model/CzFixes/README.md) · [CzForms](../model/CzForms/README.md) · [CzTax](../model/CzTax/README.md)
- [Mapa nástrojů](../tools/README.md) · [Zdrojová znění předpisů](../sources/README.md) · [Příprava vydání](vyvoj.md#příprava-vydání)
- [Dopad návrhu zákona](aviza.md) · [Lexifina](lexifina.md) · [Příbuzné projekty](pribuzne-projekty.md) a [jejich sledování](sledovani/README.md)
- [Rozhodnutí o modelu a nástrojích](rozhodnuti/README.md) vysvětlují, proč
  [oddělujeme korekce podle formulářů](rozhodnuti/0011-2026-12-12-korekce-formularu.md), jak
  [uchováváme výsledek](rozhodnuti/0014-2026-12-12-snimky-vypoctu.md) a jak
  [verzujeme scénáře](rozhodnuti/0017-2026-12-15-verze-scenaru.md).
- [Rozvoj modelu](rozvoj.md) · [Náměty a rešerše](namety/README.md) · [Backlog](../BACKLOG.md) ·
  [Pravidla pro přispěvatele](../AGENTS.md)
