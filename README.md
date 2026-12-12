# lean-cz-taxes

**Počítáme české daně v [Leanu 4](https://lean-lang.org).** Pro stejné příjmy a výdaje lze porovnat, kolik OSVČ
zbude po dani a pojistném při uplatnění skutečných výdajů, při využití výdajového paušálu a v paušálním režimu.

[Knihovna CzLaw](CzLaw/README.md) převádí pravidla daně z příjmů fyzických osob a pojistného OSVČ pro roky
2025 až 2027 na spustitelný výpočet.
Vlastnosti výpočtu ověřuje jádro Leanu a každá částka převzatá ze zákona má doslovnou citaci ustanovení, kterou
skript ověří proti otevřeným datům [e-Sbírky](https://opendata.eselpoint.cz/).

**Roční výpočet standardně používá korekce podle EPO.** Samostatná knihovna [CzFixes](CzFixes/README.md)
upraví procentní výdaje a koeficient zápočtu. Opírá se o
[záznamy za roky 2025 a 2026](examples/formulare/dpfdp7-prilohy.json). V dalších letech a u odhadů označí výstup
použité korekce jako neověřené. Pro čistý výpočet, k němuž se vztahují věty `CzLaw`, přidejte do kořene JSON
`"korekce": "zadne"`. [Přepínač a příklad](doc/vstup.md#korekce-podle-formulářů) · [Doklad změn](doc/vstup.md#doklad-v-json)

This Lean 4 model computes annual Czech personal income tax for 2025 through 2027 and the annual public health and pension
insurance premiums of a self-employed person, including the flat-rate regime with its flat tax and monthly flat
advances. Its proofs cover selected rules and thresholds. A command-line tool compares
JSON scenarios, and the build checks statutory quotations against the official e-Sbírka texts and reference
scenarios against rows of the official tax return and pension insurance forms and against published worked examples.
The annual CLI applies corrections observed in the 2025 and 2026 electronic tax returns by default. Set `"korekce": "zadne"`
at the JSON root to run the underlying legal model.

## Ukázka

Živnost s příjmy 1 500 000 Kč, která za rok zaplatí na výdajích 1 000 000 Kč, ve třech variantách: výdajový paušál
60 %, skutečné výdaje a paušální režim v prvním pásmu.

```bash
lake exe dpfo examples/varianty.json
```

```text
Varianta                        | 1. OSVC pausal | 2. OSVC skutecne | 3. OSVC pausalni dan
dilci zaklad § 7                |        600 000 |          500 000 |                    -
predepsana dan § 38b            |         59 160 |           44 160 |                    -
zdravotni: pojistne OSVC § 2    |         40 500 |           39 664 |                    -
duchodove: pojistne OSVC § 7/1  |         96 360 |           80 300 |                    -
pausalni: dan a pojistne za rok |              - |                - |              109 928
penezni tok po DPFO a pojistnem |        303 980 |          335 876 |              390 072
```

Po dani a pojistném zbude 303 980 Kč s výdajovým paušálem, 335 876 Kč se skutečnými výdaji a 390 072 Kč
v paušálním režimu. Výřez je zkrácený: celá tabulka má jedenáct variant a všechny mezivýsledky.
[Stejné varianty v Markdownu](examples/scenare/varianty.md) · [Vstupní JSON](examples/varianty.json) · [Očekávaný výstup](examples/varianty.txt)

## Vlastní scénář

V [Markdownu](doc/scenare.md) můžete mezi výpočty zapisovat poznámky, sdílet údaje z více souborů
a v nové variantě uvést jen to, co se změnilo. Po sestavení projektu zkuste následující příkazy.

```bash
./cz-tax diff examples/scenare/osvc.md
./cz-tax show examples/scenare/domacnost.md
./cz-tax years examples/scenare/roky.md
```

[Tři ukázkové rozhovory](doc/pribehy.md) vysvětlují, jaké údaje potřebujete a jak číst výsledky.
Své dokumenty a výstupy se skutečnými částkami ukládejte mimo repozitář.

### S vlastním agentem

Agentovi, který umí číst soubory a spouštět příkazy, stačí ukázat [návod pro agenta](skills/cz-taxes/SKILL.md).
Začít můžete třeba takto.

> Přečti si `skills/cz-taxes/SKILL.md`. Chci srovnat výdajový paušál a skutečné výdaje
> za rok 2026. Zeptej se mě na chybějící údaje a scénář ulož do `~/moje-dane/2026.md`.
> Kdybych dostal další zakázku, chci ji později porovnat s původním plánem.

[Jak zapojit agenta a chránit vstupy](doc/scenare.md#práce-s-agentem)

## Co model pokrývá

| Oblast | Předpis | Podrobnosti |
| --- | --- | --- |
| Daň z příjmů fyzických osob: příjmy podle § 6 až § 10, nezdanitelné části, slevy a zvýhodnění na děti, zálohy na další období | zákon č. 586/1992 Sb. | [Poplatník a příjmy](doc/hranice-modelu.md#poplatník-a-příjmy) |
| Paušální režim: pásma, paušální daň a zálohy | zákon č. 586/1992 Sb. | [Paušální režim](doc/hranice-modelu.md#paušální-režim) |
| Zdravotní pojistné OSVČ a OBZP | zákon č. 592/1992 Sb. | [Zdravotní pojistné OSVČ](doc/hranice-modelu.md#zdravotní-pojistné-osvč) |
| Důchodové pojistné OSVČ | zákony č. 589/1992 Sb. a č. 155/1995 Sb. | [Důchodové pojistné OSVČ](doc/hranice-modelu.md#důchodové-pojistné-osvč) |
| Den vzniku plátcovství DPH | zákon č. 235/2004 Sb. | [Obrat pro registraci k DPH](doc/hranice-modelu.md#obrat-pro-registraci-k-dph) |

Roční výpočet pokrývá roky 2025 až 2027. Model počítá pro daňového
rezidenta. Co přebírá ze vstupu a co vynechává, uvádí [Hranice modelu](doc/hranice-modelu.md).

## Proč výsledkům věřit

- **Věty.** Vlastnosti výpočtu dokazuje jádro Leanu. Například každých dalších 100 Kč základu zvýší daň podle § 16
  nejvýše o 23 Kč. [Co model počítá a dokazuje](doc/vysledky.md)
- **Citace.** Každé počítající pravidlo a každá částka ze zákona nese doslovný úryvek ustanovení. `just check` ho
  ověří proti znění z otevřených dat e-Sbírky.
- **Vnější případy.** Syntetické případy porovnáváme řádek po řádku s elektronickým přiznáním EPO, s přehledem ČSSZ
  a s úředními, zkouškovými a výukovými příklady. Každý rozdíl musí mít zapsaný důvod.
- **Vnější srovnání.** Samostatně lze spustit srovnání s 804 mzdovými scénáři OECD, s českým modelem Lexifiny a s [otevřenými kalkulačkami OSVČ a mezd](doc/overeni.md#otevřené-kalkulačky-osvč-a-mezd).
  [Jak se model ověřuje](doc/overeni.md)

## Jak to spustit

K sestavení potřebujete Lean 4 s Lake. Příkaz `just check` navíc používá `just`, Bash a Python 3.9 nebo novější
(pouze standardní knihovnu). Verzi Leanu pro tento projekt vybere `elan` podle souboru `lean-toolchain`.

- Na macOS s Homebrew nainstalujte nástroje příkazem `brew install elan-init just python`. [Balíček elan-init](https://formulae.brew.sh/formula/elan-init)
- Na Ubuntu 24.04 nainstalujte `sudo apt install just python3 git curl`, potom spusťte instalátor elanu a v novém terminálu přejděte do adresáře projektu. [Instalace elanu](https://lean-lang.org/install/manual/), [balíčky just pro další systémy](https://just.systems/man/en/packages.html)

```bash
lake build
just check
lake exe dpfo examples/varianty.json
```

## Dokumentace

| Dokument | Obsah |
| --- | --- |
| [Scénáře v Markdownu](doc/scenare.md) | komentáře, společné podklady, odvozené varianty, návaznost let a příkazy `cz-tax` |
| [Vstupní JSON](doc/vstup.md) | formát souboru s variantami, výchozí hodnoty a pravidla zadávání |
| [Hranice modelu](doc/hranice-modelu.md) | co model předpokládá, co přebírá ze vstupu a co nepočítá |
| [Co model počítá a dokazuje](doc/vysledky.md) | dokázané věty, konkrétní částky, skoky a body zvratu paušálního režimu |
| [Jak se model ověřuje](doc/overeni.md) | citace, vnější případy a jejich pokrytí, testovací data pro roky 2025 a 2026, srovnání s OECD, Lexifinou a otevřenými kalkulačkami |
| [Výkladové otázky](doc/otazky.md) | otevřené otázky a vyřešená výkladová rozhodnutí |
| [Struktura repozitáře a zdrojové texty](doc/vyvoj.md) | moduly, přidání dalšího předpisu a texty z e-Sbírky |
| [Sesterské projekty](doc/sesterske-projekty.md) | české i zahraniční příklady formalizace práva |
| [Backlog](BACKLOG.md) | plánovaná rozšíření a jejich pořadí |
| [AGENTS.md](AGENTS.md) | konvence citací, kódu a commitů |

## Příbuzné projekty

Český sesterský projekt **[thewulf7/lean-cz-law](https://github.com/thewulf7/lean-cz-law)** hledá v předpisech
z e-Sbírky například odkazy na chybějící odstavce nebo duplicitní číslování. Jeho nálezy zveřejňuje
**[Žurnálka](https://zurnalka.cz/)**.

Projekt navazuje na úvahy o jazyce [Catala](https://catala-lang.org) (2023–2025) a na kanadský projekt
[lean-canadian-law](https://github.com/richardsondx/lean-canadian-law). Ten vedle křížových odkazů ve federálních
zákonech ověřuje i vlastnosti výpočtu dávky Canada Workers Benefit. České i zahraniční příklady formalizace práva
a náměty pro tento model shrnuje [index sesterských projektů](doc/sesterske-projekty.md).

## Licence

Kód je pod licencí [MIT](LICENSE). Texty předpisů v `sources/esbirka/` pocházejí z otevřených dat e-Sbírky; právní předpisy
jsou úředními díly a autorskoprávní ochraně nepodléhají (§ 3 písm. a) zákona č. 121/2000 Sb., autorský zákon).
