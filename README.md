# ![Mikádo a kočičí brýle](tools/alenka.svg) Alenka

[![Verze Alenky](doc/obrazky/verze.svg)](CHANGELOG.md)
[![Kontrola modelu][ci]][kontroly]
[![Licence MIT](doc/obrazky/mit.svg)](LICENSE)

<!-- verze -->
> [!WARNING]
> **Vývojová verze 2027.2-dev**
>
> Pro běžnou práci doporučujeme stabilní vydání **2027.1**.
> [Dokumentace 2027.1](https://github.com/darwin/lean-cz-taxes/blob/v2027.1/README.md) ·
> [Stáhnout zdroje (ZIP)](https://github.com/darwin/lean-cz-taxes/archive/refs/tags/v2027.1.zip)
<!-- /verze -->

## Kolik mi po daních zbude čistého?

V Markdownu [popíšete svou situaci](examples/scenare/osvc.md) a přidáte variantu. Alenka porovná výsledky a ukáže,
co rozdíl v daních a pojistném způsobilo. Výpočet běží na vašem počítači v [Leanu 4](https://lean-lang.org).

**[Galerie šesti ukázek](doc/galerie.md)** · [První vlastní výpočet](doc/rychly-start.md) ·
[Instalace s agentem](#s-vlastním-agentem) · [Dokumentace](doc/README.md) · [English](#english-overview)

**Co znamená stabilní vydání?** Má pevně dané zdroje, které prošly [kontrolami](doc/overeni.md) a zkouškou instalace.
Pravidla i důkazy píšou jazykové modely. Projekt zatím formálně neposoudil žádný daňový odborník.
[Co ověřit před rozhodnutím](doc/spolehlivost.md#před-rozhodnutím)

## Komu se hodí

- **Řešíte vlastní daně a pojistné.** [Spočítáte si](doc/rychly-start.md), kolik zaplatíte a která možnost vyjde lépe.
- **Přiznání k dani z příjmů vám připravil poradce.** Požádejte ho o XML pro EPO a Alenka přiznání
  [přepočítá](doc/epo.md#přepočet-bez-scénáře). Chybějící dar může odhalit až
  [porovnání s vašimi podklady](doc/epo.md#podané-přiznání).
- **Jste daňový poradce.** S klientem projdete varianty a u více přiznání najednou zkontrolujete
  [dopočtené řádky](doc/epo.md#přepočet-bez-scénáře).
  [Tři případy z jedné sezony](doc/pro-danare.md)
- **Zkoumáte právo nebo připravujete zákony.** Uvidíte [dopad novely](doc/aviza.md) na konkrétní poplatníky i to,
  která dokázaná tvrzení by po změně přestala platit.
- **Vyvíjíte daňový software nebo AI agenta.** Dostanete výsledky v JSON s citacemi zákona a k porovnání
  stovky [případů s doloženým výsledkem](doc/overeni.md#vnější-případy).

S [vaší konkrétní situací](doc/s-agentem.md) vám může pomoci i AI agent. V Alence spočítá varianty
a ukáže vám, [z jakých pravidel výsledek vychází](#proč-výsledkům-věřit), včetně citací předpisů.

Ať už projekt použijete k čemukoli, [za výsledky neručíme](#bez-záruky).

## Ukázky

### Výdajový paušál, nebo skutečné výdaje?

Živnostník v roce 2026 přijal 1 500 000 Kč a zaplatil 1 000 000 Kč uznatelných výdajů.
V [jeho scénáři](examples/scenare/osvc.md) stačí k porovnání s výdajovým paušálem dva řádky.

```alenka
varianta "Skutečné výdaje" z "Výdajový paušál"
    osvc.vydaje = "skutecne"
```

**Se skutečnými výdaji mu zbude o 31 896 Kč víc.** Z účtu v obou případech odešel stejný milion.
Změnilo se, kolik si živnostník mohl odečíst při výpočtu daně a pojistného.

[![Skutečné výdaje proti výdajovému paušálu a složení částky, která zbude navíc](doc/obrazky/zprava.png)](doc/galerie.md)

### Je v přiznání všechno?

Programátorka darovala 20 000 Kč a potvrzení poslala poradci. V [přiznání](examples/epo-bez-daru.xml) dar chybí,
i když všechny součty souhlasí. Chybu ukáže až porovnání s [jejími podklady](examples/scenare/dar-v-podkladech.md).

| Řádek | Položka | Podle podkladů | V přiznání |
| --- | --- | ---: | ---: |
| 46 | Uplatněné dary | 20 000 Kč | — |
| 91 | Doplatek (+) / přeplatek (−) | 71 160 Kč | 74 160 Kč |

**Bez kontroly by zaplatila o 3 000 Kč víc.** [Jak zkontrolovat vlastní přiznání](doc/epo.md#podané-přiznání)

### Komu má fond vyplatit peníze dřív?

[Svěřenský fond](examples/scenare/fond.md) má zakladatelce a jejímu synovi vyplatit po 100 000 Kč, jednomu v září
a druhému v listopadu. Ze zisku může rozdělit 120 000 Kč, zbytek doplatí z peněz, které do něj zakladatelka vložila.

| Výplata | Ze zisku | Sražená daň | Příjemce dostane |
| --- | ---: | ---: | ---: |
| Září | 100 000 Kč | 15 000 Kč | 85 000 Kč |
| Listopad | 20 000 Kč | 3 000 Kč | 97 000 Kč |

**Kdo dostane peníze až v listopadu, má o 12 000 Kč víc.** Podle
[zákona](sources/esbirka/sb-1992-586/2026-08-01.md#-21c) se nejdřív vyplácí zisk a daň se tady sráží jen z něj.
[Další příklady fondů a holdingů](doc/fond-a-holding.md)

## Jak to spustit

### S vlastním agentem

Alenku sestavíte přímo ze zdrojů. Agentovi s přístupem k souborům a terminálu můžete zadat celý úkol najednou.

> Připrav mi na tomto počítači Alenku z <https://github.com/darwin/lean-cz-taxes>.
> Pokud už projekt mám, použij ho. Pro novou instalaci vyber poslední stabilní vydání.
> Přečti si v projektu `skills/alenka-dane/SKILL.md`, pomoz mi doplnit chybějící nástroje a sestav model.
> Sděl mi používanou verzi, ověř instalaci a na přiložené ukázce OSVČ mi vysvětli rozdíl mezi výdajovým
> paušálem a skutečnými výdaji. Zatím použij jen smyšlené údaje.

Chcete-li [konkrétní vydání nebo průběžný vývoj](doc/rychly-start.md#instalace), uveďte místo posledního
stabilního vydání přímo číslo verze nebo vývojovou větev `dev`.

[První vlastní scénář s agentem](doc/s-agentem.md#první-návštěva) · [Aktualizace](doc/rychly-start.md#aktualizace)

### V terminálu

Pro [instalaci na macOS nebo Ubuntu](doc/rychly-start.md#instalace) potřebujete Python 3.9 nebo novější
a správce verzí Leanu `elan`. Ve [Windows](doc/rychly-start.md#windows) běží Alenka v Ubuntu přes WSL.
Z kořene repozitáře `lean-cz-taxes` spusťte tyto příkazy.

```bash
./alenka sestav
./alenka diagnostika
./alenka porovnej examples/scenare/osvc.md
```

Terminál ukáže rozdíly v Kč proti výdajovému paušálu. [Celý scénář](doc/pribehy.md#1-stejné-podnikání-tři-způsoby-výpočtu)
obsahuje i třetí možnost. Předpokládá, že živnostník už od ledna splňuje podmínky prvního pásma paušálního režimu.

<!-- vysledek: osvc -->
```text
Varianta         Proti variantě   Δ odvody  Δ zbude
───────────────────────────────────────────────────
Skutečné výdaje  Výdajový paušál   −31 896  +31 896
První pásmo      Výdajový paušál   −86 092  +86 092
```

Příkaz `./alenka spocitej examples/scenare/osvc.md` zobrazí částky. [Zprávu v prohlížeči](doc/nastroje.md#zpráva-o-variantách)
vytvoříte pomocí `./alenka zprava`. [Příkazy a volby](doc/prikazy.md) můžete zadávat i anglicky.

### Vlastní scénář

Spusťte `./alenka zaloz`, vyberte si [šablonu a rok](doc/podklady.md#začněte-šablonou) a doplňte údaje.
Příkaz `./alenka otazky CESTA.md` ukáže, co chybí. V [rychlém startu](doc/rychly-start.md)
si můžete nejprve vyzkoušet přidání zakázky za 200 000 Kč.

**Vlastní soubory ukládejte mimo repozitář.** Běžná HTML zpráva obsahuje i skryté podklady a další varianty.
Pro konzultaci můžete připravit [samostatný výběr výsledků](doc/nastroje.md#výběr-ke-sdílení).

[Práce s agentem](doc/s-agentem.md) · [Deník živnostníka ve třech letech](examples/denik/README.md)

## Co model pokrývá

Roční výpočet pro daňového rezidenta podporuje **roky 2020 až 2027**. Pracovní přiznání fyzické osoby
v [EPO](doc/epo.md) můžete připravit nebo zkontrolovat za **roky 2020 až 2026**. Přiznání, které jste už podali,
[přepočítáte i bez scénáře](doc/epo.md#přepočet-bez-scénáře).

| Co řešíte | Co můžete porovnat |
| --- | --- |
| [Podnikání](doc/hranice-modelu.md#poplatník-a-příjmy) | Daň a pojistné OSVČ, skutečné výdaje, výdajový paušál a [paušální režim](doc/hranice-modelu.md#paušální-režim) |
| [Mzda a dohody](doc/vstup/prijmy.md#zaměstnání-a-dohody) | Měsíční mzda, DPP, DPČ a souběhy zaměstnání |
| [Domácnost](doc/propojene-scenare.md) | Kdo z rodičů uplatní dítě nebo úroky |
| [Investice a nájem](doc/vstup/ostatni.md#ostatní-příjmy) | Dividendy, nájem, prodeje cenných papírů a kryptoaktiv |
| [Firmy](doc/dppo.md) | DPPO, odpisy, ztráty, výplata zisku a [srovnání s OSVČ](doc/plany.md#osvč-nebo-sro) |
| [DPH](doc/dph.md) | Registrace, doklady, odpočet, kontrolní hlášení a obchody přes hranice |
| [Nemovitosti](doc/nemovitosti.md) | Daň z bytu, domu, garáže a pozemku, koeficienty a splátky |
| [Plánování](doc/nastroje.md) | Doplatky, zálohy, termíny a [kombinace možných změn](doc/scenare.md#průzkum-celých-variant) |

[Příklady podle situace](examples/README.md) · [Hranice modelu](doc/hranice-modelu.md) · [Časté otázky](doc/faq.md)

### Co se liší podle roku

Podívejte se na [parametry jednotlivých let](doc/hranice-modelu.md#parametry-jednotlivých-let),
[ověření podle roku](doc/overeni.md#pokrytí-podle-roku) a [omezení pro rok 2027](doc/hranice-modelu.md#rok-2027).
[Příklad dílny](examples/scenare/roky-historie.md) ukazuje přenos ztráty a záloh přes osm období.

### Proč výsledkům věřit

Jádro Leanu kontroluje důkazy o funkcích, které počítají vaše výsledky. Správnost výkladu zákona tím zaručit nelze.
Proto vedle důkazů ověřujeme doslovné citace proti e-Sbírce a výsledky porovnáváme s formuláři a publikovanými příklady.

[Kdy se na výsledek mohu spolehnout?](doc/spolehlivost.md) Na příkladu nájmu poznáte, na které otázky
už podklady stačí. Před rozhodnutím zkontrolujte [předpoklady](doc/hranice-modelu.md) a
[otevřené otázky](doc/otazky.md).

<!-- rozsah:zacatek -->

| Co ověřujeme | Počet | Co počítáme do přehledu |
| --- | ---: | --- |
| [Pravidla](doc/overeni.md#citace) | 834 | Deklarace s citací pravidla včetně konstant |
| [Důkazy](doc/overeni.md#věty) | 887 | Veřejné věty v Leanu, z toho 412 obecných a 475 konkrétních příkladů |
| [Citace](doc/overeni.md#citace) | 3050 | Úryvky porovnávané s e-Sbírkou včetně podmínek a výluk |
| [Vnější případy](doc/overeni.md#přehled-a-pokrytí) | 881 | Zadání s doloženým výsledkem včetně vysvětlených odchylek |

<!-- rozsah:konec -->

Roční výpočet DPFO standardně používá [korekce podle EPO](model/CzFixes/README.md) doložené pro roky 2020 až 2026.
Pro další roky a odhady označí použité korekce jako neověřené.
[V dokladu](doc/vystup.md#věty-k-použitým-pravidlům) dohledáte použitá pravidla i předpoklady důkazů.

[Jak může 40 haléřů rozhodnout o 17 948 Kč?](doc/halere.md) Spusťte přímo tento článek a sledujte,
jak zaokrouhlení výdajů ovlivní pojistné a co o výsledku dokazuje Lean.

## Dokumentace

[Průvodce dokumentací](doc/README.md) · [Tahák](doc/tahak.md) · [Scénáře v Markdownu](doc/scenare.md) ·
[Reference JSON](doc/vstup.md) · [Čtení výsledků](doc/vystup.md) · [Změny](CHANGELOG.md)

[Model v Leanu](model/README.md) · [Vývoj](doc/vyvoj.md) · [Rozhodnutí](doc/rozhodnuti/README.md) ·
[Backlog](BACKLOG.md) · [Jak nahlásit chybu nebo přispět](CONTRIBUTING.md)

Jméno má po hrdince knihy *Alenka v říši divů* od Lewise Carrolla. V logu si Alenka nasadila brýle na čtení zákonů.
Sledovat odkazy z paragrafu na paragraf je jako padat králičí norou.

Když král u soudu přečte pravidlo číslo 42, Alenka ho odmítne, protože si ho král právě vymyslel. Tady stejně neprojde
[citace, která v zákoně není](doc/rozhodnuti/0006-2026-12-09-citace-pravidel.md).

## English overview

The `-dev` suffix on the [version badge](doc/obrazky/verze.svg) marks a development build.
Each [stable release](https://github.com/darwin/lean-cz-taxes/releases) fixes the source revision and has passed
the project's tests and installation checks. Language models write the rules and proofs. The project has yet to
undergo a formal review by a tax professional.

Alenka is the Czech name of Alice, who fell down the rabbit hole in *Alice in Wonderland* by Lewis Carroll.
The tool compares Czech tax and insurance scenarios for 2020–2027. The [gallery](doc/galerie.md) shows six reports
with fictional data and the commands to generate them locally.

To run the [Markdown example](examples/scenare/osvc.md) locally, install Python 3.9 or later and
[elan](https://lean-lang.org/install/manual/). From the repository root, run `./alenka build` and
`./alenka diff examples/scenare/osvc.md`. Separate commands cover [corporate income tax](doc/dppo.md),
[real estate tax](doc/nemovitosti.md) and [VAT](doc/dph.md). [What Lean proves](doc/what-lean-proves.md)
explains the model, its assumptions and how we check the results.

## Licence

Kód má licenci [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky.
Právní předpisy jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb.).

## Bez záruky

**Projekt používáte na vlastní odpovědnost.** Za správnost výpočtů, dokumentace ani výkladu zákona neručíme
a výsledky nejsou daňové ani právní poradenství. Za přiznání, radu nebo program, které na nich postavíte,
odpovídáte vy. Záruku i odpovědnost za škodu vylučuje také [licence MIT](LICENSE).

## Pomozte nám ověřit Alenku

Zkuste [přepočítat bez scénáře](doc/epo.md#přepočet-bez-scénáře) přiznání k dani z příjmů fyzických osob, které jste
podali za některý z let 2020 až 2026. Stačí [soubor XML nebo potvrzení P7S](doc/epo.md#podané-přiznání).
Alenka na vašem počítači porovná dopočtené řádky. Nic neodesílá.

```bash
./alenka epo prepocitej ~/priznani-2025.xml
```

> [!WARNING]
> **Případnou neshodu nejdřív ověřte.** Mýlit se může i Alenka. Pokud zjistíte, že daň má být vyšší než poslední známá
> daň, a ještě běží lhůta pro její stanovení, musíte **podat dodatečné přiznání a rozdíl doplatit**.
> [Lhůty a povinnosti podle § 141 daňového řádu](doc/epo.md#když-přepočet-nesedí)

**Ptáte se pro kamaráda?** Doporučujeme, aby se na vaše XML pro změnu [zeptal on](doc/epo.md#ptám-se-pro-kamaráda).

```console
$ ./alenka epo anonymizuj ~/priznani-2025.xml | ./alenka epo prepocitej --ptam-se-pro-kamarada
Přiznání za rok 2025 (DPFDP7)
Sedí  Souhlasí 16 z 16 dopočtených hodnot.

Vzkažte kamarádovi, že všechny dopočtené řádky sedí. A že ho zdravím.
```

**A ještě kamarádovi vzkažte, ať si s Alenkou vede vlastní scénář.** Klidně [několik let po sobě](doc/podklady.md).
Ať do něj průběžně zapisuje údaje z dokladů a každé nové přiznání ještě před podáním
[porovná se scénářem pro daný rok](doc/epo.md#kontrola-xml). Třeba tak odhalí
[zapomenutý dar](#je-v-přiznání-všechno), i když všechny součty sedí.

## Našli jste chybu v Alence?

[Nahlaste nám ji prosím](CONTRIBUTING.md#jak-nahlásit-chybu) bez osobních údajů.
**Přiznání ani výpis s volbou `--detail` nám neposílejte.**

[ci]: https://github.com/darwin/lean-cz-taxes/actions/workflows/check.yml/badge.svg
[kontroly]: https://github.com/darwin/lean-cz-taxes/actions/workflows/check.yml
