# [backlog_dppo_priznani] Řádky přiznání DPPO a výplata zisku po úpravách

## Výplata a ponechání zisku

- V příkazu `sro` rozlišit účetní zisk po dani, doloženou částku k rozdělení, skutečnou výplatu a zisk ponechaný ve firmě. Při hledání mzdy pokaždé přepočítat i změněnou daň.
- Propojit výsledek s [porovnáním právních forem](../tools/legal_form.py). Porovnat úplnou a částečnou výplatu ze stejného zisku. Přidat případ, kdy vyšší základ daně nezvyšuje částku dostupnou společníkovi.

## K posouzení po etapě C

[Doložené běhy EPO](../doc/overeni.md#přiznání-sro-a-výplata-podílu) začínají jedinou částkou na řádku 10. Propojit celý firemní výpočet s přiznáním.

- Sdílet mezi dokladem a kontrolou EPO mapu mezisoučtů, příloh, daně, záloh a salda pro příslušný vzor. Rozlišit částky vložené do formuláře a částky ověřené jeho výpočtem.
- Porovnat [DPPDP9](../examples/formulare/dppdp9.json) a [DPPD10](../examples/formulare/dppd10.json) na firmě s odpisem, ztrátou, darem a zálohami.
