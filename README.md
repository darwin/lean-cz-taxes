# lean-cz-taxes

**Kolik mi po dani a pojistném zbude?** Popište svou situaci v Markdownu, přidejte variantu
a porovnejte, co se změnilo. Scénář si můžete vést sami nebo [s vlastním agentem](#s-vlastním-agentem).
Výpočet běží lokálně v [Leanu 4](https://lean-lang.org).

Například živnostník za rok 2026 přijal 1 500 000 Kč a zaplatil 1 000 000 Kč uznatelných výdajů.
V [jeho scénáři](examples/scenare/osvc.md) stačí k porovnání s výdajovým paušálem dva řádky.

```dane
varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"
```

**Se skutečnými výdaji mu zbude o 31 896 Kč víc.** V obou variantách odešla z účtu stejná částka.
Liší se výdaje uplatněné při výpočtu daně a pojistného.

[První vlastní výpočet](doc/rychly-start.md) · [S agentem](doc/s-agentem.md) · [Tahák](doc/tahak.md) ·
[Katalog výpočtů](doc/README.md#co-mohu-spočítat) · [Ověření výsledku](#proč-výsledkům-věřit) ·
[Model v Leanu](model/README.md) · [Vývoj modelu](doc/vyvoj.md)

## Jak to spustit

Potřebujete Lean 4 s Lake a Python 3.9 nebo novější.
[Instalace pro macOS a Ubuntu](doc/rychly-start.md#instalace) popisuje i výběr správné verze Leanu.
Tyto tři příkazy z kořene repozitáře sestaví model, ověří instalaci a porovnají varianty.

```bash
./cz-tax build
./cz-tax doctor
./cz-tax diff examples/scenare/osvc.md
```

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

Volba `--detail` ukáže i změny vstupů. [Výstup v terminálu](doc/scenare.md#výstup-v-terminálu)
se přizpůsobí šířce okna a respektuje `NO_COLOR`. Pro strojové zpracování použijte `--json`.

Pro celkové částky spusťte `./cz-tax run examples/scenare/osvc.md`. Stejné výsledky si můžete
[otevřít jako samostatnou zprávu](doc/nastroje.md#zpráva-o-variantách) s podklady, výpočtem a citacemi.

<details>
<summary>Porovnat náhledy terminálu a HTML zprávy</summary>

![Terminál se složením odvodů a čistým tokem tří variant OSVČ](doc/obrazky/terminal.png)

![Zpráva za rok 2026 s vybraným prvním pásmem a rozdílem proti výdajovému paušálu](doc/obrazky/zprava.png)

</details>

## Vlastní scénář

Spusťte **`./cz-tax init`**. Průvodce vám pomůže [vybrat šablonu a rok](doc/podklady.md#začněte-šablonou)
a založí soukromý soubor s místy pro vaše údaje. Co ještě chybí, ukáže `./cz-tax pending CESTA.md`.
V [rychlém startu](doc/rychly-start.md) si můžete nejdřív vyzkoušet přidání zakázky za 200 000 Kč.

Do dokumentu můžete psát poznámky, sdílet podklady mezi variantami a [propojit několik let](doc/scenare.md#nezávislé-roky-a-řada-let).
Před rozhodnutím zkontrolujte, [zda máte podklady pro svou otázku](doc/scenare.md#stačí-údaje-pro-moji-otázku).
Příkaz `./cz-tax check examples/scenare/osvc.md --ucel tok --strict` hlídá i vynechané pojistné.
[Snímek výpočtu](doc/podklady.md#snímek-výpočtu) umožní po aktualizaci modelu zopakovat původní zadání.
Dokumenty a výstupy se skutečnými údaji ukládejte **mimo tento veřejný repozitář**.

### Když rozhodnutí ovlivní víc lidí

V [plánu manželů](doc/propojene-scenare.md#kdo-uplatní-klárku) zjistíte, komu se vyplatí uplatnit dítě.
[Společník ve dvou firmách](doc/propojene-scenare.md#ze-které-firmy-vyplatit-zisk) porovná mzdy
a podíly na zisku. Do téhož plánu můžete připojit [soukromý výpis brokera](doc/propojene-scenare.md#jak-připojit-soukromý-výpis).
[Začít můžete rozhovorem s agentem](doc/s-agentem.md#když-máte-podíly-ve-více-firmách).
U [fondu a holdingu](doc/fond-a-holding.md) sledujte, kdy peníze dostane člověk.
[Tři roky holdingu](examples/scenare/roky-holdingu.md) ukazují, co se stane, když o výplatě rozhodnete
v prosinci a peníze odejdou v lednu. Všechny tyto příklady můžete měnit přímo v Markdownu.

### Ze scénáře do EPO a zpět

[Průvodce EPO](doc/epo.md) pro fyzické osoby za roky 2025 a 2026 ukáže částky přímo
v [barevném náhledu přiznání](doc/obrazky/epo.png).
Kliknutím na pole dohledáte vstup nebo vysvětlení rozdílu.
Příkaz `epo export` připraví nové pracovní XML nebo doplní kopii rozepsaného přiznání.
Pomocí `epo check` pak porovnáte soubor uložený v EPO s vybranou variantou. Nic se neodesílá.

<!-- overit -->
```bash
./cz-tax epo guide examples/denik/2026/plan.md --varianta "Skutečnost"
```

### S vlastním agentem

Agentovi s přístupem k souborům a terminálu můžete dát rovnou tento úkol.

> Přečti si `skills/cz-taxes/SKILL.md`. Chci srovnat výdajový paušál a skutečné výdaje
> za rok 2026. Zeptej se mě na chybějící údaje a scénář ulož do `~/moje-dane/2026.md`.
> Kdybych dostal další zakázku, chci ji později porovnat s původním plánem.

[Návod pro práci s agentem](doc/s-agentem.md) vás provede od prvních otázek po uzavření roku.
Jak se k plánu vrátit za rok, ukazuje [jeden živnostník ve třech letech](examples/denik/README.md).
Příkaz `./cz-tax pending examples/denik/vyhled.md` dohledá, co ještě čeká na potvrzení.

[Gramatika scénářů](doc/gramatika/v1.md) a [katalog polí](doc/gramatika/katalog-v1.json) pomohou s vlastním
zápisem. Třeba `./cz-tax katalog varianta osvc.vydaje --json` vypíše možnosti a výchozí volbu pro výdaje OSVČ.

[Návod pro agenta](skills/cz-taxes/SKILL.md) · [Soukromí a nastavení](doc/s-agentem.md#první-návštěva) ·
[Tři příběhy](doc/pribehy.md) · [Komentované přepisy](examples/rozhovory.md) ·
[E2E zkoušky předání plánu mezi agenty](tests/e2e/README.md)

## Co model pokrývá

Roční výpočet pro daňového rezidenta podporuje **2025, 2026 a 2027**.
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

## Proč výsledkům věřit

[Jak může 40 haléřů rozhodnout o 17 948 Kč?](doc/halere.md) Spusťte příklad a sledujte jednu částku
od vstupu přes ustanovení zákona a chování formuláře až po důkaz v Leanu.

- **Pravidla a důkazy.** [CzLaw](model/CzLaw/README.md) obsahuje spustitelná pravidla a
  [věty o jejich vlastnostech](doc/vysledky.md). Jejich důkazy ověřuje jádro Leanu.
  V [dokladu](doc/vystup.md#věty-k-použitým-pravidlům) zjistíte, která pravidla věta zmiňuje,
  kde v kódu si ověříte její předpoklady a jestli zahrnuje formulářovou korekci.
- **Citace.** Kontrola porovnává doslovné úryvky u pravidel a zákonných částek se zněními
  z [otevřených dat e-Sbírky](https://opendata.eselpoint.cz/).
- **Vnější ověření.** [Porovnání po řádcích](doc/overeni.md) zachycuje shody i vysvětlené odchylky
  od formulářů a publikovaných příkladů. Samostatně lze výpočet srovnat s OECD, Lexifinou a otevřenými kalkulačkami.

[CzViews](model/CzViews/README.md) umožňuje spočítat stejný případ za různých výslovných předpokladů.
U [zahraničního zápočtu](examples/scenare/zapocet.md) porovnáte převod haléřů na celé Kč a uvidíte
zvlášť dopad na zápočet a na výslednou daň.
U [dvou skupin derivátů](examples/scenare/vyklady.md) zjistíte, o kolik se při společném a odděleném
omezení výdajů změní daň a zůstatky ztrát. V [plánu s několika firmami](doc/propojene-scenare.md#změní-výklad-výběr-firmy)
zjistíte i to, zda seskupení změní volbu mezi mzdou a výplatou zisku. Zařazení obchodů zůstává k posouzení.
Z [výpisu jednotlivých kontraktů](doc/kontrakty.md) lze ověřit i dopad na každý rok,
zápočet s kryptoaktivy a cenu akcií při uplatnění či přiřazení opce.
[Příklad převodu výpisu](skills/cz-taxes/references/vypisy.md) vede od smyšleného XML přes místní CSV
až ke kontrole hotovosti podle účtu a měny.

[Roční výpočet DPFO v CzTax](model/CzTax/README.md) standardně používá [korekce podle EPO](model/CzFixes/README.md)
doložené pro roky 2025 a 2026.
Pro další roky a odhady označí použité korekce jako neověřené. Pro čistý model nastavte v Markdownu
za rok před první variantu `korekce = "zadne"`. [Volba v JSON a její dopady](doc/vstup.md#korekce-podle-formulářů)

## Dokumentace

[Rozcestník](doc/README.md) · [Příklady podle situace](examples/README.md) · [Scénáře v Markdownu](doc/scenare.md) ·
[Reference JSON](doc/vstup.md) · [Čtení výsledků](doc/vystup.md) · [Časté otázky](doc/faq.md) ·
[Otevřené otázky](doc/otazky.md) · [Náměty a rešerše](doc/namety/README.md) · [Backlog](BACKLOG.md) ·
[Rozhodnutí o modelu a nástrojích](doc/rozhodnuti/README.md) · [Pravidla pro přispěvatele](AGENTS.md)

## Příbuzné projekty

České daně v Leanu počítá také Lexifina. [Porovnání nad 26 scénáři](doc/lexifina.md) ukazuje,
jak se liší výsledky při odpočtu darů nebo zaokrouhlení výdajů. V [přehledu dalších projektů](doc/pribuzne-projekty.md)
najdete i [porovnání s úředními formuláři](doc/pribuzne-projekty.md#formuláře-a-zaokrouhlování)
a [důkazy o dopadu novel](doc/pribuzne-projekty.md#změny-pravidel-a-různé-výklady).

Český projekt [thewulf7/lean-cz-law](https://github.com/thewulf7/lean-cz-law) hledá
v předpisech z e-Sbírky například chybějící odstavce nebo duplicitní číslování.
Nálezy zveřejňuje [Žurnálka](https://zurnalka.cz/). Další inspirací byly [Catala](https://catala-lang.org)
a [lean-canadian-law](https://github.com/richardsondx/lean-canadian-law).

## English overview

Compare Czech personal income tax and insurance contributions for 2025–2027. Write a [Markdown scenario](examples/scenare/osvc.md) yourself or
with [your agent](skills/cz-taxes/SKILL.md), derive alternatives and carry losses across years. Run `./cz-tax build` and then
`./cz-tax diff examples/scenare/osvc.md`. The CLI compiles the document to JSON for a Lean 4 model with machine-checked
proofs, statutory quotations and comparisons with published examples. Separate commands cover [corporate income tax](doc/dppo.md) and
[domestic VAT](doc/dph.md). Personal income tax calculations apply corrections observed in Czech electronic tax returns for 2025 and
2026 by default. Set `korekce = "zadne"` before the first variant to use the underlying model.

## Licence

Kód má licenci [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky.
Právní předpisy jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb.).
