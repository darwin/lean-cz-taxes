# Nástroje projektu

[Dokumentace](../doc/README.md) · [Architektura](../doc/vyvoj.md#od-scénáře-k-dokladu) · [Příklady](../examples/README.md) · [Zdrojová znění](../sources/README.md)

Pro vlastní výpočet začněte [tahákem](../doc/tahak.md). Tady najdete, kam sáhnout při změně
příkazu a jak ji ověřit. Příkazy níže spouštějte z kořene projektu po `./alenka sestav`.
Běžné příkazy [`alenka`](../alenka) vystačí s Pythonem 3.9 a jeho standardní knihovnou.

## Od scénáře k výsledku

| Co potřebuji změnit | Kde začít |
| --- | --- |
| Příkazy a volby | [cli_parser.py](cli_parser.py) definuje příkazy a kontroluje kombinace voleb. [cli_names.py](cli_names.py) spojuje české a anglické názvy se stejnou akcí. [cli_help.py](cli_help.py) upravuje nápovědu a [completion.py](completion.py) z definic voleb vytváří doplňování pro shell. |
| Spuštění příkazu | [scenario_cli.py](scenario_cli.py) vybírá a spouští výpočet. [cli_diagnostics.py](cli_diagnostics.py) spojí chybu se scénářem a sestaví doporučený další příkaz. |
| Instalace | [doctor.py](doctor.py) ověřuje místní instalaci. [build_model.py](build_model.py) sleduje vstupy sestavení a vytvoří přenositelný balíček pro stejnou platformu. |
| Nový scénář | [scenario_init.py](scenario_init.py) vybere [šablonu](../examples/sablony/) a nastaví rok. Se snímky sdílí [private_files.py](private_files.py) pro vytvoření souboru bez přepsání původního. |
| Zápis a překlad | [scenario_reader.py](scenario_reader.py) načte bloky `alenka` a při každém vložení ověří [shodu verzí](../doc/scenare.md#verze-zápisu). [scenario_values.py](scenario_values.py) čte hodnoty a rozbaluje seznamy. [scenarios.py](scenarios.py) zpracuje příkazy a řídí překlad do [JSON](../doc/vstup.md). |
| Původ údajů a diagnostika | [scenario_sections.py](scenario_sections.py) sleduje původ polí ve variantě nebo roce i po dědění. [scenario_document.py](scenario_document.py) vybírá varianty a spojuje otázky a chyby modelu s místy v podkladech. |
| Změny a průzkumy | [scenario_changes.py](scenario_changes.py) nechá [změny proti základu](../doc/scenare.md#změny-proti-základu) spočítat Leanem, u seznamů spojí každou část s jejím zápisem a u [složených variant](../doc/scenare.md#skládání-variant) ohlásí střety. [scenario_matrix.py](scenario_matrix.py) rozvine [průzkum](../doc/scenare.md#průzkum-celých-variant) do složených variant a vyřadí kombinace, které model nepřijme. Kombinace samotných polí propojeného plánu převezme hotové z Leanu. |
| Katalog polí | [scenario_catalog.py](scenario_catalog.py) vyhledá cestu od zvoleného kontextu v [katalogu JSON](../doc/gramatika/katalog-v1.json) pro [aktuální gramatiku](../doc/gramatika/v1.md). [scenario_names.py](scenario_names.py) podle téhož katalogu převádí názvy polí a voleb před děděním. |
| Výstupy příkazů | [scenario_output.py](scenario_output.py) připraví z výsledku a kontroly údaje pro JSON, prostý text a terminál. [scenario_fields.py](scenario_fields.py) prochází cesty k hodnotám a porovnává rozbalené varianty. Pro výpis páruje řádky seznamů podle jmen nebo obsahu. |
| Volání výpočtu | [model_cli.py](model_cli.py) spouští Lake v [model/](../model/README.md) a předává JSON programu `alenka-model`. Odvození variant a vlastní výpočet patří do [CzTax](../model/CzTax/README.md) a [CzLaw](../model/CzLaw/README.md). [years.py](years.py) spojuje roční výpočty a přebírá dědění mezi roky z Leanu. [year_transfers.py](year_transfers.py) přenáší ztráty, zálohy, příspěvky na spoření a údaje z přehledů pojistného. |
| Propojené subjekty | [linked.py](linked.py) řídí roční výpočet a seskupuje průzkumy. [linked_review.py](linked_review.py) vybírá subjekty a kontroluje úplnost a srovnatelnost. [linked_years.py](linked_years.py) přenáší stav podle ID a u osob používá stejné přenosy jako samostatný plán. [test_linked.py](../tests/test_linked.py) ověřuje vazby, částky a snímky. |
| Doklady a výstupy propojeného plánu | [linked_sources.py](linked_sources.py) spojuje odvozené údaje s podklady. [linked_receipt.py](linked_receipt.py) doplní společný doklad o citace, výklady a věty. [linked_output.py](linked_output.py) připraví výstup příkazu a [linked_report.py](linked_report.py) sestaví přehledy a [offline zprávu](linked_report.html). |
| Odpověď na otázku uživatele | [review.py](review.py) hodnotí úplnost pro zvolený účel. [omissions.py](omissions.py) rozhoduje, které vynechané údaje výstup oznámí, a u ostatních drží důvod. [scenario_summary.py](scenario_summary.py) vybírá z výpočtu stručný JSON. [receipt.py](receipt.py) připojí k výsledku citace a výklady. |
| Snímky výpočtů | [snapshots.py](snapshots.py) řídí vytvoření a přepočet snímku. [Výpočet s doklady](scenario_receipts.py) sdílí s víceletým porovnáním výkladů. [snapshot_format.py](snapshot_format.py) čte a zapisuje soubory a ověřuje otisky. [snapshot_rows.py](snapshot_rows.py) připraví řádky různých druhů dokladů, [snapshot_diff.py](snapshot_diff.py) zjistí rozdíly a [snapshot_report.py](snapshot_report.py) sestaví souhrn a textové výstupy. |
| Věty v dokladu | [proofs.py](proofs.py) vybere z [katalogu Leanu](../model/CzTax/Proofs.lean) věty k použitým deklaracím a vyznačí jejich rozsah. |
| Důkaz výpočtu | [certificate.py](certificate.py) převezme z [Leanu](../model/CzTax/Certificate.lean) zdroj s větami, nechá ho ověřit jádrem a zkontroluje použité axiomy. |
| Kontrakty | [contract_history.py](contract_history.py) spojí události téhož investora přes hranici roku a zachová jejich původ. [contracts.py](contracts.py) předá události Leanu a sestaví kontrolu uzavřených pozic. [contract_years.py](contract_years.py) porovná dotčené roky. |
| Porovnání výkladů | [interpretations.py](interpretations.py) vybere účel a sestaví roční větve. S řadou let sdílí [přiřazení kontrol a rozdíly mezi větvemi](view_branches.py). [view_report.py](view_report.py) připraví text, Markdown a HTML. [Popisy výkladů a rozhodnutí](view_descriptions.py) používají i roční a propojené zprávy. |
| Výsledky průzkumu | [matrix_results.py](matrix_results.py) přiřadí částky ke kombinacím a vybere kombinace pro podrobný rozbor. [matrix_decision.py](matrix_decision.py) určí nejlepší volby, jejich možné ztráty, rozhodující okolnosti a přínos jednotlivých změn. [matrix_groups.py](matrix_groups.py) pojmenuje skupiny kombinací. [matrix_json.py](matrix_json.py) zapíše výsledek do JSON. [matrix_table.py](matrix_table.py) připraví rozvržení tabulek pro terminál, Markdown a HTML. [matrix_report.py](matrix_report.py) sestaví doporučení a textové přehledy. |
| Terminál | [presentation.py](presentation.py) sjednocuje názvy a formáty pro více výstupů. [scenario_views.py](scenario_views.py) skládá přehledy pomocí [terminal.py](terminal.py). Průběh na chybovém výstupu řídí [progress.py](progress.py). |
| EPO pro DPFO | [epo.py](epo.py) řídí příkazy. [epo_fields.py](epo_fields.py) mapuje částky z [Leanu](../model/CzTax/Epo.lean) na řádky obou přiznání. [epo_transfer.py](epo_transfer.py) používá stejnou mapu pro srovnání, návod i export do [XML](epo_xml.py). Přiznání z podepsaného souboru vyjme [epo_envelope.py](epo_envelope.py). Při přepočtu bez scénáře převezme zadané údaje [epo_inputs.py](epo_inputs.py) a výsledek porovná [epo_recalculation.py](epo_recalculation.py). [epo_html.py](epo_html.py) spojí přehled a [sazbu přiznání](epo_form.py) se styly [přehledu](epo.css) a [formuláře](epo_form.css) i s [ovládáním](epo.js) do samostatné stránky. |
| Výběr ke sdílení | [shared_report.py](shared_report.py) sestaví samostatný Markdown nebo [HTML pro tisk](shared_report.css) jen z vybraných částek a upozornění. |
| Zpráva | [report.py](report.py) připraví doklad a hranice. [report_sections.py](report_sections.py) sestaví pořadí, rozdíly a oddíly pro Markdown i HTML. [report_html.py](report_html.py) spojí [přehled variant](report_overview.py), rozpis výpočtu, [podklady](report_evidence.py) a citace. Do stránky vloží [styly](report.css) a [ovládání](report.js) přímo do souboru HTML. Přes [report_components.py](report_components.py) zprávy sdílejí [logo Alenky](alenka.svg) a [vzhled označení modelu](report_identity.css). Přepínače a tabulku [průzkumu](../doc/nastroje.md#zpráva-o-průzkumu) skládá [matrix_html.py](matrix_html.py) s vlastními [styly](matrix_report.css) a [ovládáním](matrix_report.js) pro roční zprávu i propojený plán. Se zprávou o výkladech, společníkovi a propojeném plánu sdílí [barvy a tisk](report_theme.css) i [volbu vzhledu](report_theme.js). |

## Jak vybrat výpočet

[Návod k rozborům](../doc/nastroje.md) pracuje s variantami scénáře.
[Samostatné plány](../doc/plany.md) mají vlastní vstupní JSON.

| Otázka | Nástroje |
| --- | --- |
| Kde se mění výsledek? | Nad společným průchodem [scan.py](scan.py) pracují [citlivost](sensitivity.py), [profil příjmů](income_profile.py), [vzdálenost od hranic](reserves.py) a [hledání cíle](goal_seek.py). [find_boundary.py](find_boundary.py) srovnává konkrétní hranici živnosti s větou v Leanu. |
| Kterou možnost porovnat? | [Paušální režim](flat_regime.py), [živnost a s. r. o.](legal_form.py), [rozdělení v domácnosti](household.py) a [výběr akcií k prodeji](share_lots.py) |
| Jak promítnout DPH do ceny a plateb? | [Příkaz `alenka dph`](scenario_cli.py) přeloží [pojmenované doklady](scenario_vat.py) z Markdownu nebo [CSV](scenario_csv.py) do seznamů pro [model DPH](../model/CzTax/Vat.lean). Pro `--formy` připojí [srovnání s OSVČ](legal_form.py). |
| Co opsat do přehledu pro zdravotní pojišťovnu? | [Příkaz `alenka prehled`](health_report.py) předá výsledek ročního výpočtu [řádkům přehledu](../model/CzTax/HealthReport.lean) a ověří, že souhlasí. |
| Kolik zaplatím za nemovitosti? | [Příkaz `alenka nemovitosti`](scenario_property.py) předá pojmenované nemovitosti [modelu](../model/CzTax/Property.lean). Čtení řádků sdílí s DPH [scenario_ledgers.py](scenario_ledgers.py). |
| Kdy budu platit a co je zatím odhad? | [Kalendář plateb](payment_calendar.py) pro DPFO i [DPPO](../doc/dppo.md) a [porovnání odhadu s vyhlášeným rokem](estimate.py) |
| Co by změnil návrh zákona? | [proposals.py](proposals.py) předá upravené hodnoty do dočasného prostředí [Proposal.lean](Proposal.lean). S volbou `--vety` v [ProposalTheorems.lean](ProposalTheorems.lean) zjistí, které věty by přestaly platit. Stejnou cestu používá [mutate_constants.py](mutate_constants.py) ke zkoušce, které změny zachytí vnější případy. |
| Odmítnou věty chybu ve výpočtu? | [mutate_rules.py](mutate_rules.py) mění pravidla po jednom místě a v [Mutants.lean](Mutants.lean) k nim hledá protipříklady vět. S volbou `--pripady` změny zkusí i na vnějších případech. Vzorky a přehrání důkazů sdílí s návrhy zákona v [RuleChanges.lean](../model/RuleChanges.lean). |
| Potvrdí věty i jiné jádro než Lean? | [check_kernel.py](check_kernel.py) vyveze veřejné věty se vším, na čem stojí, a nechá je ověřit programem nanoda. |
| Přečte zákon stejně i někdo jiný? | [second_reading.py](second_reading.py) zadá text zákona a případy dalším modelům přes [model_readers.py](model_readers.py) a jejich odpovědi porovná s pravidly v Leanu. |

## Odkud pocházejí citace a kontrolní hodnoty

1. [source_manifest.py](source_manifest.py) ověřuje dávku a řídí obnovu. [source_batch.py](source_batch.py)
   vybírá znění a zajišťuje výměnu celé sady. [esel_extract.py](esel_extract.py) spojí fragmenty
   a [law_text.py](law_text.py) z nich vytvoří [přiložené texty](../sources/README.md).
2. [law_show.py](law_show.py) zobrazí ustanovení i s podřízenými uzly. [check_quotes.py](check_quotes.py)
   ověří citace a čísla z Leanu. [findings.py](findings.py) prověří historii odkazu na zrušený strop.
   [check_references.py](check_references.py) zkontroluje [odkazy mezi ustanoveními](../doc/overeni.md#odkazy-mezi-ustanoveními),
   které v textu předpisů najde [law_references.py](law_references.py). [check_provisions.py](check_provisions.py) hledá
   [necitovaná ustanovení](../doc/overeni.md#necitovaná-ustanovení), která nikdo neposoudil.
3. [external_cases.py](external_cases.py) porovná model se [záznamy](../doc/overeni.md).
   [case_records.py](case_records.py) načte záznamy a zkontroluje zdroj, období i porovnávané řádky.
   [case_model.py](case_model.py) seskupí roční varianty, spustí model a přečte hodnoty z výsledku.
   [case_comparison.py](case_comparison.py) vybírá a porovnává řádky i pro zkoušky změn pravidel.
   U příkazů bez ročního dokladu určí dotčená pravidla [case_rules.py](case_rules.py).
   U DPH je podle témat rozlišuje [case_vat.py](case_vat.py).
   [case_summary.py](case_summary.py) spočítá pokrytí a sestaví přehledy pro terminál a dokumentaci.
   Změny v [živých zdrojích případů](../doc/overeni.md#sledování-zdrojů) hlásí [case_sources.py](case_sources.py).
   K dalším srovnáním slouží [české kalkulačky a OpenFisca](compare_calculators.py),
   [Lexifina](compare_lexifina.py) a [OECD Taxing Wages](compare_oecd.py).
4. [related_projects.py](related_projects.py) sleduje [příbuzné projekty](../doc/sledovani/README.md), připraví podklady
   o jejich změnách a zkontroluje zprávu.

## Jak změnu ověřit

Příkazy pro jednotlivé fáze práce uvádí [Kontrola při vývoji](../doc/vyvoj.md#kontrola-při-vývoji).
Kroky úplné kontroly spouští souběžně [run_checks.py](run_checks.py).
[Přehled testů](../tests/README.md) ukazuje, které sady ověřují jednotlivé nástroje a jak je spustit samostatně.
[Kontrola Markdownu](../doc/vyvoj.md#kontrola-markdownu) používá [check_markdown.py](check_markdown.py) i bez sestaveného modelu.
Rychlost příkazů na syntetických datech změří `just bench` pomocí [benchmark.py](benchmark.py).
