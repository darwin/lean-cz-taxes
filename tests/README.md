# Testy projektu

[Vývoj](../doc/vyvoj.md) · [Nástroje](../tools/README.md) · [E2E zkoušky s agenty](e2e/README.md) ·
[Vnější případy](../validation/README.md)

Z kořene projektu spusťte `just check-fast` pro rychlou kontrolu nebo `just check` pro všechny místní testy
včetně sestavení modelu, kontroly citací a porovnání s vnějšími případy.
[Stejný seznam kroků](../tools/run_checks.py) používá i [CI](../.github/workflows/check.yml). Novou sadu do něj doplňte,
jinak kontrola selže.

Po `./alenka sestav` můžete spustit jednu sadu nebo jediný test.

```bash
just check-e2e
python3 -BEs tests/test_scenarios.py ScenarioTests.test_published_variants
python3 -I tests/test_cli.py
```

## Kterou sadu vybrat

| Oblast | Testy |
| --- | --- |
| Doklady | [Existence vět a povolené axiomy v Leanu](Proofs.lean), [splnitelné a potřebné předpoklady vět](Hypotheses.lean), [odmítnutí podvržené věty druhým jádrem](test_check_kernel.py), [vazby na použitá pravidla, zpráva a snímek](test_proofs.py), [důkaz výpočtu a odmítnutí podvržené částky](test_certificate.py), [odmítnutí pokaženého pravidla](test_mutate_rules.py), [věty nad návrhem zákona](test_proposals.py), [druhé čtení zákona](test_second_reading.py) bez volání druhého modelu |
| Výpočty | [Příkazy modelu](test_cli.py), [roční zúčtování](test_settlement.py), [slevy na pojistném](test_premium_discounts.py), [riziková práce a příspěvek na spoření](test_hazardous_work.py), [odvody zaměstnavatele](test_remittances.py), [úrazové pojištění](test_accident_insurance.py), [firmy](test_business.py), [DPH](test_vat.py), [daň z nemovitých věcí](test_property.py), [přehled pro zdravotní pojišťovnu](test_health_report.py), [propojené subjekty a přenosy podle ID](test_linked.py) a [nezávislost na pořadí položek](test_order.py) |
| Odmítnutý vstup | [Příklad pro každé hlášení o chybě](test_rejections.py), které při čtení vstupu vypisuje model |
| Vynechané údaje | [Upozornění nebo důvod pro každou výchozí hodnotu](test_omissions.py), která něco říká o uživateli |
| Scénáře | [Zápis, výsledky a návaznost roků](test_scenarios.py), [změny proti základu](test_changes.py), [průzkumy variant](test_matrix.py), [shoda názvů](test_names.py), [investiční výpis](test_broker.py), [plánování](test_planning.py) a [formáty snímků](test_snapshots.py) |
| E2E | [Předání plánu a přehrání doložených výpočtů](test_e2e.py) · [komentované rozhovory](../examples/rozhovory.md) |
| Výklady | [Zahraniční zápočet, skupiny derivátů a kontrakty](test_views.py) včetně přiřazení dokladů a upozornění za více let, akcií, ztrát, původu údajů, snímků, výběru výplaty z firem a omezení EPO. [Kontroly v Leanu](Views.lean) ověřují registr, dosazení do modelu a dopad koeficientu na zápočet. |
| Rozhraní | [Shoda českých a anglických názvů](test_aliases.py), [instalace, přenos modelu, soukromý plán a doplňování](test_environment.py), [terminál](test_terminal.py), [pořadí variant, odkazy a obsah zpráv](test_presentation.py), [pracovní XML pro EPO](test_epo.py) a [přepočet podaných přiznání](test_epo_recalculation.py) |
| Podklady modelu | [Obnova znění](test_esel_extract.py), [citace](test_check_quotes.py), [odkazy mezi ustanoveními](test_check_references.py), [necitovaná ustanovení](test_check_provisions.py), [vnější případy](test_external_cases.py) a [změny jejich zdrojů](test_case_sources.py) bez sítě |
| Příbuzné projekty | [Výběr, změny a kontrola zprávy](test_related_projects.py) nad místními repozitáři bez sítě |
| Dokumentace | [Odkazy a spustitelné ukázky](test_docs.py), [přehled příkazů](command_reference.py) a [gramatika a katalog polí](test_grammar.py) |
| Spouštění kontrol | [Úplnost seznamu a rozdělených sad, hlášení selhání](test_run_checks.py) |
| Vydání | [Odznak a upozornění na vývoj](release_docs.py), [zkouška archivu a příprava textu vydání](check_release.py) |
| Web | [Kontrola odkazů a otisků](check_links.py) a [testy odpovědí serveru bez sítě](test_links.py) |
| Prohlížeč | [Ovládání a tisk HTML zpráv](test_report.py), [sestavení galerie](fixtures/gallery.py) a [šablona rozcestníku](fixtures/gallery.html) |

Kdy spustit kterou kontrolu, popisuje [Kontrola při vývoji](../doc/vyvoj.md#kontrola-při-vývoji). Odkazy na web, schémata EPO
a zprávy v Chromu mají vlastní příkazy, protože potřebují síť nebo další závislosti.

## Sdílené podklady

- [Společné nastavení](fixtures/__init__.py) zpřístupní moduly z `tools/` při přímém spuštění testů
  a zajistí úklid dočasných adresářů. Test CLI běží samostatně v izolovaném režimu Pythonu.
- [Scénáře](fixtures/scenario.py) připravují vstup mimo repozitář a spouštějí `alenka`.
  [Dvojice zápisů](fixtures/names.py) ověřují slovník nezávisle na katalogu.
  [Pseudoterminál](fixtures/console.py) umožňuje otestovat barvy, šířku výstupu i odpovědi na dotazy.
- [Podklady k EPO](fixtures/epo.py) spojují řádky přiznání s uloženými záznamy a skládají umělé podepsané soubory.
- [Čtení Markdownu](fixtures/markdown.py) prochází [uživatelské příklady](../examples/README.md).
  Testy načítají [doklady k DPH](e2e/zadani/0017.md) a [výpis brokera](e2e/zadani/0023.md) přímo z příloh zadání.
  Výpočet z výpisu porovnáváme s [přímo zadanými úhrny](fixtures/prenos.md).
- [Hlášení o chybách](fixtures/rejections.py) čte ze zdrojů modelu. K novému hlášení doplňte do
  [tabulky](test_rejections.py) vstup, který ho vyvolá, nebo důvod, proč se nemůže objevit.
- [Umělé předpisy a citace](fixtures/laws.py) slouží testům kontrol, které procházejí znění zákonů.
- [Otisky úředních souborů](fixtures/web.py) zahrnují i schémata XSD pro testy EPO.
- [Přehled E2E zkoušek](e2e/README.md) sestavuje [generátor](e2e_index.py).
  [Příprava zkoušky](e2e_prepare.py) odděluje pracovní soubory profilů a návštěv.
  [Kontrola záznamů](test_e2e.py) ověřuje i [předání souborů](e2e/postup.md).
  U snímků 0023 a 0024 pořízených před zavedením [kontroly hotovosti](../doc/kontrakty.md#kontrola-hotovosti)
  test ověří, že při přepočtu přibyl stav `neovereno` a odpovídající upozornění. Novější snímky už obojí
  obsahují. U snímků 0007 a 0018 stejně přibyla upozornění na [vynechané údaje](../doc/scenare.md#co-výpočet-předpokládá).
  Test vždy porovná celý výsledek včetně dokladů. Uložené soubory zůstávají beze změny.
  [Přehrání v CLI](fixtures/visits.py) se obejde bez volání agentů.
