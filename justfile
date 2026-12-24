set shell := ["bash", "-euo", "pipefail", "-c"]
# Just 1.21 v Ubuntu 24.04 podporuje predani argumentu pres "$@" jen jako globalni nastaveni.
set positional-arguments

bulk := ".tmp/esel/.bulk"

# sestavi model a overi vsechny vety
build:
    ./berne sestav

# ulozi balicek sestaveneho modelu pro totoznou platformu, vcetne zaznamu o sestaveni
package-model target: build
    python3 -BEs tools/build_model.py "$1"

# zkontroluje Markdown bez sestaveni modelu
rumdl:
    python3 -BEs tools/check_markdown.py

# zalomi dlouhe odstavce a znovu zkontroluje dokumentaci
rumdl-fmt:
    python3 -BEs tools/check_markdown.py --fmt

# overi Markdown, mistni odkazy, kotvy, prikazy a vysledky prikladu v dokumentaci
check-docs: rumdl build
    python3 -BEs tests/test_docs.py
    python3 -BEs tests/test_grammar.py
    python3 -BEs tests/test_links.py

# overi webove odkazy, otisky urednich podkladu a historicke revize
check-links *args:
    python3 -BEs tests/check_links.py "$@"

# obnov prehled prikazu z parseru a behu nad verejnymi scenari
cli-reference: build
    python3 -BEs tests/command_reference.py --write

# priprav oddelene adresare pro obe navstevy, bez volani agentu
e2e-prepare +args: build
    python3 -BEs tests/e2e_prepare.py "$@"

# obnov prehled E2E zkousek z poslednich vysledku bez volani agentu
e2e-index:
    python3 -BEs tests/e2e_index.py --write

# prehraj zaznamy E2E zkousek bez volani agentu
check-e2e: build
    python3 -BEs tests/test_e2e.py

# over i strukturu pracovnich XML proti schematum podporovanych formularu
check-epo: build
    python3 -BEs tests/test_epo.py --xsd

# otevri synteticke HTML zpravy v Chromu a over i tisk na A4
check-report: build
    uv run --script tests/test_report.py

# po uspesne kontrole obnov nahledy v dokumentaci
update-previews: build
    uv run --script tests/test_report.py --write-previews

# rychla zpetna vazba pri praci na rozhrani, scenarich nebo dokumentaci
check-fast: rumdl build
    python3 -BEs tests/test_docs.py DocumentationTests.test_links
    python3 -BEs tests/test_linked.py LinkedTests.test_family LinkedTests.test_owner
    python3 -BEs tests/test_scenarios.py ScenarioTests.test_init ScenarioTests.test_published_variants ScenarioTests.test_model_diagnostics ScenarioTests.test_receipt_reuse
    python3 -BEs tests/test_presentation.py
    python3 -BEs tests/test_environment.py
    python3 -BEs tests/test_aliases.py

# zmeri samostatne behy CLI nad prilozenymi scenari
bench: build
    python3 -BEs tools/benchmark.py

# overi model, prilozene texty, citace, odkazy mezi ustanovenimi, historicka zneni, extrakci zdroju, rozhrani prikazu a shodu s vnejsimi pripady
check: check-docs
    cd model && lake env lean ../tests/Views.lean
    cd model && lake env lean ../tests/Proofs.lean
    python3 -BEs tests/test_proofs.py
    python3 -BEs tools/source_manifest.py verify
    python3 -BEs tools/check_quotes.py
    python3 -BEs tests/test_check_quotes.py
    python3 -BEs tools/check_references.py
    python3 -BEs tests/test_check_references.py
    python3 -BEs tests/test_esel_extract.py
    python3 -BEs tools/findings.py
    python3 -I tests/test_cli.py
    python3 -BEs tests/test_settlement.py
    python3 -BEs tests/test_premium_discounts.py
    python3 -BEs tests/test_hazardous_work.py
    python3 -BEs tests/test_remittances.py
    python3 -BEs tests/test_accident_insurance.py
    python3 -BEs tests/test_business.py
    python3 -BEs tests/test_linked.py
    python3 -BEs tests/test_vat.py
    python3 -BEs tests/test_property.py
    python3 -BEs tests/test_broker.py
    python3 -BEs tests/test_views.py
    python3 -BEs tests/test_names.py
    python3 -BEs tests/test_scenarios.py
    python3 -BEs tests/test_epo.py
    python3 -BEs tests/test_terminal.py
    python3 -BEs tests/test_presentation.py
    python3 -BEs tests/test_environment.py
    python3 -BEs tests/test_aliases.py
    python3 -BEs tests/test_planning.py
    python3 -BEs tests/test_e2e.py
    python3 -BEs tests/test_external_cases.py
    python3 -BEs tools/external_cases.py

# stahne a overi vsechny exporty vydani v manifestu
fetch:
    python3 -BEs tools/source_manifest.py fetch --bulk "{{bulk}}"

# znovu vytahne zneni podle manifestu z overenych exportu a zapise jejich otisky
sources:
    python3 -BEs tools/source_manifest.py build --bulk "{{bulk}}"
    python3 -BEs tools/source_manifest.py record
