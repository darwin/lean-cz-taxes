# lean-cz-taxes

**Kolik mi po dani a pojistném zbude?** V nástroji **Berně** popíšete svou situaci v Markdownu, přidáte variantu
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

Všechny příkazy mají i [anglickou podobu](doc/prikazy.md#všechny-příkazy-a-volby).
Například `./berne diff examples/scenare/osvc.md` provede stejné porovnání.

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
Podklady můžete sdílet mezi variantami a [propojit několik let](doc/scenare.md#nezávislé-roky-a-řada-let).
Před rozhodnutím zkontrolujte, [zda máte podklady pro svou otázku](doc/scenare.md#stačí-údaje-pro-moji-otázku).
Příkaz `./berne over examples/scenare/osvc.md --ucel tok --striktni` hlídá i vynechané pojistné.
[Snímek výpočtu](doc/podklady.md#snímek-výpočtu) umožní po aktualizaci modelu zopakovat původní zadání.
Dokumenty a výstupy se skutečnými údaji ukládejte **mimo tento veřejný repozitář**.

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

Roční výpočet pro daňového rezidenta podporuje **2020 až 2027**.
[Rok 2020](doc/hranice-modelu.md#rok-2020) počítá superhrubou mzdu, solidární zvýšení a úlevy OSVČ.
[Příklad dílny](examples/scenare/roky-historie.md) propojuje všech osm let.
[Rok 2021](doc/hranice-modelu.md#rok-2021) rozlišuje měsíční a roční zvýhodnění na děti.
[Rok 2022](doc/hranice-modelu.md#rok-2022) má jedinou paušální zálohu a změnu limitu pro registraci k DPH.
[Rok 2023](doc/hranice-modelu.md#rok-2023) zahrnuje slevu na studenta, školkovné a dvě snížené sazby DPH.
[Pět let v truhlárně](examples/scenare/roky-2023.md) ukazuje přenos ztráty a záloh.
[Rok 2024](doc/hranice-modelu.md#rok-2024) má vlastní pravidla pro dohody, pojistné a investice.
Při [registraci k DPH v roce 2024](doc/dph.md#obrat-v-roce-2024) doložte také obrat od února 2023.
[Přehled pokrytí podle roku](doc/overeni.md#pokrytí-podle-roku) ukazuje, co už máme ověřené.
Pro další roky lze [zadat předpoklady](doc/vstup/roky.md#rok-bez-vyhlášených-parametrů).

| Co řešíte | Co lze porovnat |
| --- | --- |
| [Podnikání](doc/hranice-modelu.md#poplatník-a-příjmy) | DPFO, zdravotní a důchodové pojistné OSVČ, skutečné výdaje, výdajový paušál a [paušální režim](doc/hranice-modelu.md#paušální-režim) |
| [Mzda](doc/vstup/prijmy.md#zaměstnání-a-dohody) a [domácnost](doc/plany.md#rozdělení-v-domácnosti) | Měsíční mzdy, [souběhy DPP a DPČ](doc/vstup/prijmy.md#více-vztahů-a-dpč), odpočty, slevy a zvýhodnění na děti |
| [Kapitál, nájem a prodeje](doc/vstup/ostatni.md#ostatní-příjmy) | Vybrané příjmy podle § 8 až § 10 včetně cenných papírů a kryptoaktiv |
| [Plánování](doc/nastroje.md#platební-kalendář) | Hranice, doplatky, zálohy, termíny a přenos ztráty mezi roky |
| [Samostatné výpočty](doc/plany.md#osvč-nebo-sro) | [DPPO, odpisy, ztráty](doc/dppo.md), [příjem z více firem](doc/spolecnik.md), srovnání s OSVČ a [tuzemská DPH z dokladů](doc/dph.md) |

Podmínky jednotlivých výpočtů a vynechané případy uvádějí [Hranice modelu](doc/hranice-modelu.md).

Projděte si [plán rodičů a firem](doc/propojene-scenare.md), [výpis brokera](doc/kontrakty.md)
nebo [pracovní přiznání v EPO](doc/epo.md). [Další příklady podle situace](examples/README.md)

## Proč výsledkům věřit

<!-- rozsah:zacatek -->

| Co ověřujeme | Počet | Co počítáme do přehledu |
| --- | ---: | --- |
| [Pravidla](doc/overeni.md#citace) | 453 | Deklarace s citací pravidla včetně konstant |
| [Důkazy](doc/overeni.md#věty) | 309 | Veřejné věty v Leanu, z toho 174 obecných a 135 konkrétních příkladů |
| [Citace](doc/overeni.md#citace) | 1490 | Úryvky porovnávané s e-Sbírkou včetně podmínek a výluk |
| [Vnější případy](doc/overeni.md#přehled-a-pokrytí) | 356 | Syntetická zadání s doloženým výsledkem včetně vysvětlených odchylek |

<!-- rozsah:konec -->

- **Pravidla a důkazy.** [CzLaw](model/CzLaw/README.md) obsahuje spustitelná pravidla a
  [věty o jejich vlastnostech](doc/vysledky.md). Jejich důkazy ověřuje jádro Leanu.
  V [dokladu](doc/vystup.md#věty-k-použitým-pravidlům) zjistíte, která pravidla věta zmiňuje,
  kde v kódu si ověříte její předpoklady a jestli zahrnuje formulářovou korekci.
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

Compare Czech personal income tax and insurance contributions for 2020–2027. Write a [Markdown scenario](examples/scenare/osvc.md) yourself or
with [your agent](skills/cz-taxes/SKILL.md), derive alternatives and carry losses across years. Run `./berne build` and then
`./berne diff examples/scenare/osvc.md`. The CLI compiles the document to JSON for a Lean 4 model with machine-checked
proofs, statutory quotations and comparisons with published examples. Separate commands cover [corporate income tax](doc/dppo.md) and
[domestic VAT](doc/dph.md). Personal income tax calculations apply corrections observed in Czech electronic tax returns for 2025 and
2026 by default. Set `korekce = "zadne"` before the first variant to use the underlying model.

## Licence

Kód má licenci [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky.
Právní předpisy jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb.).
