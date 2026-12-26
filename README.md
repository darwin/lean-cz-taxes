# lean-cz-taxes

**Kolik mi po dani a pojistném zbude?** Popíšete svou situaci v Markdownu, přidáte variantu
a porovnáte, co se změnilo. Scénář si můžete vést sami nebo [s vlastním agentem](#s-vlastním-agentem).
Výpočet běží lokálně v [Leanu 4](https://lean-lang.org).

Například živnostník za rok 2026 přijal 1 500 000 Kč a zaplatil 1 000 000 Kč uznatelných výdajů.
V [jeho scénáři](examples/scenare/osvc.md) stačí k porovnání s výdajovým paušálem dva řádky.

```berne
varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"
```

**Se skutečnými výdaji mu zbude o 31 896 Kč víc.** V obou variantách odešla z účtu stejná částka.
Liší se výdaje uplatněné při výpočtu daně a pojistného.

[První vlastní výpočet](doc/rychly-start.md) · [S agentem](#s-vlastním-agentem) · [Galerie](doc/galerie.md) ·
[Dokumentace](doc/README.md) · [Model v Leanu](model/README.md) · [Co se změnilo](CHANGELOG.md)

[Jak může 40 haléřů rozhodnout o 17 948 Kč?](doc/halere.md) Spusťte přímo tento článek. Uvidíte,
jak zaokrouhlení výdajů ovlivní pojistné a co přesně o výsledku dokazuje Lean.

## Jak to spustit

Pro sestavení potřebujete Lean 4 s Lake a Python 3.9 nebo novější.
S [hotovým modelem](doc/rychly-start.md#hotový-model) stačí pro výpočty Python.
[Instalace pro macOS a Ubuntu](doc/rychly-start.md#instalace) popisuje i výběr správné verze Leanu.
Tyto tři příkazy z kořene repozitáře sestaví model, ověří instalaci a porovnají varianty.

```bash
./berne sestav
./berne diagnostika
./berne porovnej examples/scenare/osvc.md
```

Samotné `./berne` ukáže první kroky. Úplný přehled příkazů získáte přes `./berne --help`.
Všechny příkazy mají i [anglickou podobu](doc/prikazy.md#všechny-příkazy-a-volby).
Například `./berne diff examples/scenare/osvc.md` provede stejné porovnání.

> **Proč `berne`?** [Berně](https://ssjc.ujc.cas.cz/search.php?heslo=bern%C4%9B&hsubstr=no) je starší výraz pro daň.
> Odtud pochází i dnešní [„berňák“](https://statistikaamy.csu.gov.cz/berni-rula-zavedla-poradek).
> V názvech obou programů píšeme *berně* bez diakritiky. Přes `berne` zadáváte příkazy,
> `berne-model` počítá daně a pojistné v Leanu.

## Ukázka

V terminálu uvidíte rozdíly v Kč. Obě varianty porovnáváme s výdajovým paušálem.

<!-- vysledek: osvc -->
```text
Varianta         Proti variantě   Δ odvody  Δ čistý tok
───────────────────────────────────────────────────────
Skutečné výdaje  Výdajový paušál   −31 896      +31 896
První pásmo      Výdajový paušál   −86 092      +86 092
```

Druhé srovnání předpokládá, že živnostník už od ledna splňuje podmínky prvního pásma paušálního režimu.
[Všechny tři výsledky a jejich předpoklady](doc/pribehy.md)

Příkaz `./berne spocitej examples/scenare/osvc.md` zobrazí částky. Přepínač `--detail` přidá rozpis,
`--json` vrátí strojový výsledek. Stejné varianty můžete [prozkoumat v prohlížeči](doc/nastroje.md#zpráva-o-variantách).

```bash
./berne zprava examples/scenare/osvc.md --html --vystup ~/srovnani.html
```

[![Zpráva OSVČ s výběrem varianty a rozkladem změny čistého toku](doc/obrazky/zprava.png)](doc/galerie.md)

## Vlastní scénář

Spusťte **`./berne zaloz`**. Průvodce vám pomůže [vybrat šablonu a rok](doc/podklady.md#začněte-šablonou)
a založí soukromý soubor s místy pro vaše údaje. Co ještě chybí, ukáže `./berne otazky CESTA.md`.
V [rychlém startu](doc/rychly-start.md) si můžete nejdřív vyzkoušet přidání zakázky za 200 000 Kč.

Bloky s údaji označte [značkou `berne`](doc/scenare.md#jak-se-zapisují-vstupy). Mezi ně můžete psát poznámky.
Podklady můžete sdílet mezi variantami, hotové změny [skládat](doc/scenare.md#skládání-variant)
a [propojit několik let](doc/scenare.md#nezávislé-roky-a-řada-let). Nevíte-li, co z toho nastane,
[průzkum](doc/scenare.md#průzkum-celých-variant) spočítá všechny kombinace a ukáže, na čem volba závisí.
Před rozhodnutím zkontrolujte, [zda máte podklady pro svou otázku](doc/scenare.md#stačí-údaje-pro-moji-otázku).
Příkaz `./berne over examples/scenare/osvc.md --ucel tok --striktni` hlídá i vynechané pojistné.
[Snímek výpočtu](doc/podklady.md#snímek-výpočtu) umožní po aktualizaci modelu zopakovat původní zadání.
Dokumenty a výstupy se skutečnými údaji ukládejte **mimo tento veřejný repozitář**.

České názvy polí a voleb najdete v [katalogu](doc/gramatika/v1.md#názvy-polí-a-voleb).
Zápis v JSON získáte příkazem `./berne preloz examples/scenare/hotovost.md --ceske-nazvy`.
Starší scénáře můžete dál používat beze změny.

### S vlastním agentem

Agentovi s přístupem k souborům a terminálu můžete dát rovnou tento úkol.

> Přečti si `skills/cz-taxes/SKILL.md`. Chci srovnat výdajový paušál a skutečné výdaje
> za rok 2026. Zeptej se mě na chybějící údaje a scénář ulož do `~/moje-dane/2026.md`.
> Kdybych dostal další zakázku, chci ji později porovnat s původním plánem.

[Návod pro práci s agentem](doc/s-agentem.md) vás provede od prvních otázek po uzavření roku.
Jak se k plánu vrátit za rok, ukazuje [jeden živnostník ve třech letech](examples/denik/README.md).
Příkaz `./berne otazky examples/denik/vyhled.md` dohledá, co ještě čeká na potvrzení.

[Komentované rozhovory](examples/rozhovory.md) · [Zkoušky předání plánu mezi agenty](tests/e2e/README.md)

## Co model pokrývá

Roční výpočet pro daňového rezidenta podporuje **roky 2020 až 2027**.
Pracovní přiznání fyzické osoby v [EPO](doc/prikazy.md#formuláře-epo-podle-roku) můžete připravit
nebo zkontrolovat za **roky 2020 až 2026**.

| Co řešíte | Co lze porovnat |
| --- | --- |
| [Podnikání](doc/hranice-modelu.md#poplatník-a-příjmy) | DPFO, zdravotní a důchodové pojistné OSVČ, skutečné výdaje, výdajový paušál a [paušální režim](doc/hranice-modelu.md#paušální-režim) |
| [Mzda](doc/vstup/prijmy.md#zaměstnání-a-dohody) a [domácnost](doc/plany.md#rozdělení-v-domácnosti) | Měsíční mzdy, [souběhy DPP a DPČ](doc/vstup/prijmy.md#více-vztahů-a-dpč), odpočty, slevy a zvýhodnění na děti |
| [Kapitál, nájem a prodeje](doc/vstup/ostatni.md#ostatní-příjmy) | Vybrané příjmy podle § 8 až § 10 včetně cenných papírů a kryptoaktiv |
| [Plánování](doc/nastroje.md#platební-kalendář) | Hranice, doplatky, zálohy, termíny a přenos ztráty mezi roky |
| [Rodina a více firem](doc/propojene-scenare.md) | Kdo uplatní dítě a úroky, [ze které firmy vyplatit zisk](doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk), [fond a holding](doc/fond-a-holding.md) |
| [Samostatné výpočty](doc/plany.md#osvč-nebo-sro) | [DPPO, odpisy, ztráty](doc/dppo.md), srovnání s OSVČ a [DPH z dokladů](doc/dph.md) včetně [kráceného odpočtu](doc/dph.md#krácený-a-poměrný-odpočet), [odpočtu při registraci](doc/dph.md#nákupy-před-registrací), [zboží přes hranice](doc/dph.md#zboží-přes-hranice), [prodeje spotřebitelům do EU](doc/dph.md#prodej-spotřebitelům-do-eu), [změn u majetku](doc/dph.md#změny-u-majetku), [nezaplacených nákupů](doc/dph.md#nezaplacený-nákup) i [prodejů](doc/dph.md#nezaplacený-prodej), [zrušení registrace](doc/dph.md#zrušení-registrace), [přenesení daňové povinnosti](doc/dph.md#přenesení-daňové-povinnosti), [kontrolního hlášení](doc/dph.md#kontrolní-hlášení) a služeb [ze zahraničí](doc/dph.md#služby-ze-zahraničí) a [do zahraničí](doc/dph.md#služby-do-zahraničí) |
| [Nemovitosti](doc/nemovitosti.md) | Daň z bytu, domu, garáže a pozemku, místní koeficienty, podíly, osvobození, řádky přiznání, lhůty a splátky |

[Hranice modelu](doc/hranice-modelu.md) · [Výpis brokera](doc/vstup/prijmy.md#výpis-brokera) ·
[Opce a futures](doc/kontrakty.md) · [Další příklady podle situace](examples/README.md)

### Co se liší podle roku

| Rok | Na co se zaměřit |
| --- | --- |
| [2020](doc/hranice-modelu.md#rok-2020) | Superhrubá mzda, solidární zvýšení a úlevy OSVČ. [Co si připravit](doc/podklady.md#podklady-pro-rok-2020) |
| [2021](doc/hranice-modelu.md#roky-2021-až-2024) | Rozdíl mezi měsíčním a ročním zvýhodněním na děti |
| [2022](doc/hranice-modelu.md#roky-2021-až-2024) | Jedna výše paušální zálohy a [změna limitu pro registraci k DPH](doc/dph.md#obrat-v-letech-2020-až-2024) |
| [2023](doc/hranice-modelu.md#roky-2021-až-2024) | Sleva na studenta, školkovné a dvě snížené sazby DPH. [Pět let v truhlárně](examples/scenare/roky-2023.md) |
| [2024](doc/hranice-modelu.md#roky-2021-až-2024) | [Dohody bez prohlášení](doc/vstup/prijmy.md#měsíční-rozpis-mzdy), minimum OSVČ a [kryptoaktiva](doc/vstup/ostatni.md#kryptoaktiva-do-roku-2025). Pro [registraci k DPH](doc/dph.md#obrat-v-letech-2020-až-2024) potřebujete obrat od února 2023. |
| [2025 a 2026](doc/hranice-modelu.md#parametry-jednotlivých-let) | [Deník živnostníka](examples/denik/README.md) ukazuje přechod od uzavřeného roku k plánu a skutečnosti. |
| [2027](doc/hranice-modelu.md#rok-2027) | Model používá vyhlášené parametry. Některé nové slevy zatím vynechává. |

Na [příkladu dílny](examples/scenare/roky-historie.md) uvidíte, jak se mezi osmi roky přenášejí ztráty a zálohy.

<!-- overit -->
```bash
./berne roky examples/scenare/roky-historie.md
```

[Parametry jednotlivých let](doc/hranice-modelu.md#parametry-jednotlivých-let) ·
[Ověření podle roku](doc/overeni.md#pokrytí-podle-roku) ·
[Odhad pro další roky](doc/vstup/roky.md#rok-bez-vyhlášených-parametrů)

## Proč výsledkům věřit

<!-- rozsah:zacatek -->

| Co ověřujeme | Počet | Co počítáme do přehledu |
| --- | ---: | --- |
| [Pravidla](doc/overeni.md#citace) | 829 | Deklarace s citací pravidla včetně konstant |
| [Důkazy](doc/overeni.md#věty) | 859 | Veřejné věty v Leanu, z toho 391 obecných a 468 konkrétních příkladů |
| [Citace](doc/overeni.md#citace) | 3017 | Úryvky porovnávané s e-Sbírkou včetně podmínek a výluk |
| [Vnější případy](doc/overeni.md#přehled-a-pokrytí) | 656 | Zadání s doloženým výsledkem včetně vysvětlených odchylek |

<!-- rozsah:konec -->

**Model včetně důkazů píšou jazykové modely.** Který z nich změnu napsal, uvádí historie commitů.
Výsledky proto opíráme o tři kontroly níže. Správnost výkladu zákona z nich neplyne, a tak zapisujeme
[předpoklady a zjednodušení](doc/hranice-modelu.md) i [sporná místa](doc/otazky.md).

- **Pravidla a důkazy.** [CzLaw](model/CzLaw/README.md) obsahuje spustitelná pravidla a
  [věty o jejich vlastnostech](doc/vysledky.md). Jejich důkazy ověřuje jádro Leanu
  a po něm ještě [nezávisle napsané druhé jádro](doc/overeni.md#věty).
  V [dokladu](doc/vystup.md#věty-k-použitým-pravidlům) zjistíte, která pravidla věta zmiňuje,
  kde v kódu si ověříte její předpoklady a jestli zahrnuje formulářovou korekci.
  Roční výsledky vlastního scénáře nechá jádro potvrdit [příkaz `dukaz`](doc/vystup.md#důkaz-výpočtu).
- **Citace.** Kontrola porovnává doslovné úryvky u pravidel a zákonných částek se zněními
  z [otevřených dat e-Sbírky](https://opendata.eselpoint.cz/).
- **Vnější ověření.** [Porovnání po řádcích](doc/overeni.md) zachycuje shody i vysvětlené odchylky
  od formulářů a publikovaných příkladů. Samostatně lze výpočet srovnat s OECD, Lexifinou a otevřenými kalkulačkami.

[CzViews](model/CzViews/README.md) ukáže, co změní odlišné předpoklady například
u [zahraničního zápočtu](examples/scenare/zapocet.md). Právní posouzení vstupů zůstává na uživateli.

[Roční výpočet DPFO v CzTax](model/CzTax/README.md) standardně používá [korekce podle EPO](model/CzFixes/README.md)
doložené pro roky 2020 až 2026.
Pro další roky a odhady označí použité korekce jako neověřené. Pro čistý model nastavte v Markdownu
za rok před první variantu `korekce = "zadne"`. [Volba v JSON a její dopady](doc/vstup.md#korekce-podle-formulářů)

## Dokumentace

[Rozcestník](doc/README.md) · [Příklady podle situace](examples/README.md) · [Scénáře v Markdownu](doc/scenare.md) ·
[Reference JSON](doc/vstup.md) · [Čtení výsledků](doc/vystup.md) · [Časté otázky](doc/faq.md) ·
[Otevřené otázky](doc/otazky.md) · [Náměty a rešerše](doc/namety/README.md) · [Backlog](BACKLOG.md) ·
[Rozhodnutí o modelu a nástrojích](doc/rozhodnuti/README.md) · [Pravidla pro přispěvatele](AGENTS.md)

[Vývoj](doc/vyvoj.md) · [Tahák](doc/tahak.md) · [Příbuzné projekty](doc/pribuzne-projekty.md)

## English overview

Compare Czech personal income tax and insurance contributions for 2020–2027. Run `./berne build`, then
`./berne diff examples/scenare/osvc.md`. Write a [Markdown scenario](examples/scenare/osvc.md) yourself or with [your agent](skills/cz-taxes/SKILL.md), compare alternatives
and carry losses across years. Separate commands cover [corporate income tax](doc/dppo.md), [real estate tax](doc/nemovitosti.md) and [VAT](doc/dph.md), including
partial deduction, the VAT control statement, the domestic reverse charge, services bought from abroad or sold to
foreign customers and the One Stop Shop return for sales to EU consumers.

The CLI compiles your scenario to JSON for a Lean 4 model with machine-checked proofs, statutory quotations
and comparisons with published examples. By default, personal income tax calculations apply
[corrections](model/CzFixes/README.md) verified against Czech electronic tax forms for 2020–2026.
The model flags corrections for later years and estimates as unverified. To disable corrections,
set `korekce = "zadne"` after the year and before the first variant.

Language models write the model, including its proofs. [What Lean proves](doc/what-lean-proves.md) separates
the proofs from checks against the statutes, comparisons with official forms and our own reading of the law.

## Licence

Kód má licenci [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky.
Právní předpisy jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb.).
