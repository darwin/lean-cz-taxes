# Nástroje projektu

[Dokumentace](../doc/README.md) · [Architektura](../doc/vyvoj.md#od-scénáře-k-dokladu) · [Příklady](../examples/README.md) · [Zdrojová znění](../sources/README.md)

Pro vlastní výpočet začněte [tahákem](../doc/tahak.md). Tady najdete, kam sáhnout při změně
příkazu a jak ji ověřit. Příkazy níže spouštějte z kořene projektu po `lake build`.
Běžné příkazy [`cz-tax`](../cz-tax) vystačí s Pythonem 3.9 a jeho standardní knihovnou.

## Od scénáře k výsledku

| Co potřebuji změnit | Kde začít |
| --- | --- |
| Příkaz, volby, nápověda | [scenario_cli.py](scenario_cli.py) řídí jednotlivé příkazy. [cli_help.py](cli_help.py) upravuje nápovědu a [completion.py](completion.py) z definic voleb vytváří doplňování pro shell. [doctor.py](doctor.py) ověřuje místní instalaci. |
| Nový scénář | [scenario_init.py](scenario_init.py) vybere [šablonu](../examples/sablony/) a nastaví rok. Se snímky sdílí [private_files.py](private_files.py) pro vytvoření souboru bez přepsání původního. |
| Zápis a diagnostika | [scenario_reader.py](scenario_reader.py) načte bloky `dane` a při každém vložení ověří [shodu verzí](../doc/scenare.md#verze-zápisu). [scenario_values.py](scenario_values.py) čte hodnoty a rozbaluje seznamy. [scenarios.py](scenarios.py) přeloží scénář do [JSON](../doc/vstup.md) a zachová původ údajů. |
| Katalog polí | [scenario_catalog.py](scenario_catalog.py) vyhledá cestu od zvoleného kontextu v [katalogu JSON](../doc/gramatika/katalog-v1.json) pro [aktuální gramatiku](../doc/gramatika/v1.md). |
| Volání výpočtu | [model_cli.py](model_cli.py) předá JSON programu `dpfo`. Odvození variant a vlastní výpočet patří do [CzTax](../CzTax/README.md) a [CzLaw](../CzLaw/README.md). [years.py](years.py) spojuje roční výpočty a přenáší zůstatky. |
| Propojené subjekty | [linked.py](linked.py) vybírá ID, kontroluje úplnost a seskupuje průzkumy. [linked_years.py](linked_years.py) přenáší stav podle ID. [linked_report.py](linked_report.py) připraví společné výpisy i [offline zprávu](linked_report.html). [test_linked.py](test_linked.py) ověřuje vazby, částky a snímky. |
| Odpověď na otázku uživatele | [review.py](review.py) hodnotí úplnost pro zvolený účel. [receipt.py](receipt.py) připojí k výsledku citace a výklady. [snapshots.py](snapshots.py) uchová a porovná snímky. |
| Terminál | [presentation.py](presentation.py) sjednocuje názvy a formáty pro více výstupů. [scenario_views.py](scenario_views.py) skládá přehledy pomocí [terminal.py](terminal.py). Průběh na chybovém výstupu řídí [progress.py](progress.py). |
| EPO pro DPFO | [epo.py](epo.py) řídí příkazy. [epo_fields.py](epo_fields.py) mapuje částky z [Leanu](../CzTax/Epo.lean) na řádky obou přiznání. [epo_transfer.py](epo_transfer.py) používá stejnou mapu pro srovnání, návod i export do [XML](epo_xml.py). [epo_html.py](epo_html.py) spojí přehled a [sazbu přiznání](epo_form.py) se styly [přehledu](epo.css) a [formuláře](epo_form.css) i s [ovládáním](epo.js) do samostatné stránky. |
| Zpráva | [report.py](report.py) sestaví zprávu nad výsledky a hranicemi. [report_html.py](report_html.py) vloží [styly](report.css) a [ovládání](report.js) přímo do souboru HTML. |

## Jak vybrat výpočet

[Návod k rozborům](../doc/nastroje.md) pracuje s variantami scénáře.
[Samostatné plány](../doc/plany.md) mají vlastní vstupní JSON.

| Otázka | Nástroje |
| --- | --- |
| Kde se mění výsledek? | Nad společným průchodem [scan.py](scan.py) pracují [citlivost](sensitivity.py), [profil příjmů](income_profile.py), [vzdálenost od hranic](reserves.py) a [hledání cíle](goal_seek.py). [find_boundary.py](find_boundary.py) srovnává konkrétní hranici živnosti s větou v Leanu. |
| Jak se dělí příjem z více firem? | [Plán společníka](owner.py) a [samostatná stránka pro porovnání](owner.html) |
| Kterou možnost porovnat? | [Paušální režim](flat_regime.py), [živnost a s. r. o.](legal_form.py), [rozdělení v domácnosti](household.py) a [výběr akcií k prodeji](share_lots.py) |
| Jak promítnout DPH do ceny a plateb? | [Pojmenované doklady a CSV](scenario_vat.py) přeloží [příkaz `cz-tax dph`](scenario_cli.py) do seznamů pro [model DPH](../CzTax/Vat.lean). Pro `--formy` připojí [srovnání s OSVČ](legal_form.py). |
| Kdy budu platit a co je zatím odhad? | [Kalendář plateb](payment_calendar.py) pro DPFO i [DPPO](../doc/dppo.md) a [porovnání odhadu s vyhlášeným rokem](estimate.py) |
| Co by změnil návrh zákona? | [proposals.py](proposals.py) předá upravené hodnoty do dočasného prostředí [Proposal.lean](Proposal.lean). Stejnou cestu používá [mutate_constants.py](mutate_constants.py) ke zkoušce, které změny zachytí vnější případy. |

## Odkud pocházejí citace a kontrolní hodnoty

1. [source_manifest.py](source_manifest.py) ověřuje dávku a řídí obnovu. [source_batch.py](source_batch.py)
   vybírá znění a zajišťuje výměnu celé sady. [esel_extract.py](esel_extract.py) spojí fragmenty
   a [law_text.py](law_text.py) z nich vytvoří [přiložené texty](../sources/README.md).
2. [law_show.py](law_show.py) zobrazí ustanovení i s podřízenými uzly. [check_quotes.py](check_quotes.py)
   ověří citace a čísla z Leanu. [findings.py](findings.py) prověří historii odkazu na zrušený strop.
3. [external_cases.py](external_cases.py) porovná model se [záznamy](../doc/overeni.md).
   K dalším srovnáním slouží [české kalkulačky a OpenFisca](compare_calculators.py),
   [Lexifina](compare_lexifina.py) a [OECD Taxing Wages](compare_oecd.py).

## Jak změnu ověřit

Po malé úpravě spusťte `just check-fast`. Jednu sadu lze spustit přímo, například
`python3 -BEs tools/test_scenarios.py`. [Úplná kontrola](../justfile) `just check` zahrnuje tyto oblasti.

- **Vstupy a výpočty** pokrývají [CLI modelu](test_cli.py), [firmy](test_business.py), [DPH](test_vat.py), [scénáře](test_scenarios.py), [přiznání EPO](test_epo.py),
  [plánování](test_planning.py) a [opakované návštěvy s agentem](test_visits.py).
- **Rozhraní** ověřují [instalace a doplňování](test_environment.py), [terminál](test_terminal.py)
  a [prezentace a obsah HTML](test_presentation.py).
- **Dokumentaci** kontroluje [rumdl](check_markdown.py) spolu s [testy odkazů a spustitelných ukázek](test_docs.py).
  [Testy gramatiky a katalogu](test_grammar.py) navíc porovnávají pole se vstupy modelu a ověřují chybné příklady.
  Příkazy pro [kontrolu a zalomení](../doc/vyvoj.md#kontrola-markdownu) fungují i bez sestaveného modelu.
- **Podklady modelu** hlídají testy [obnovy znění](test_esel_extract.py),
  [citací](test_check_quotes.py) a [vnějších případů](test_external_cases.py).

Kontrola `just check-epo` přidá k místním testům stažení dvou oficiálních XSD přes `curl`, kontrolu
jejich otisků a ověření syntetických XML pomocí `xmllint`.

Zvlášť běží `just check-report` pro [ovládání a tisk](test_report.py) v Chromu
s [vlastními závislostmi](../doc/overeni.md#kontrola-html-zprávy). Rychlost příkazů
na syntetických datech změří `just bench` pomocí [benchmark.py](benchmark.py).
