# [backlog_dppo_priznani] Řádky přiznání DPPO a výplata zisku po úpravách

[Doložené běhy EPO](../doc/overeni.md#přiznání-sro-a-výplata-podílu) začínají jedinou částkou na řádku 10. Propojit celý firemní výpočet s přiznáním a s [porovnáním právních forem](../tools/legal_form.py).

- Sdílet mezi dokladem a kontrolou EPO mapu mezisoučtů, příloh, daně, záloh a salda pro příslušný vzor. Rozlišit částky vložené do formuláře a částky ověřené jeho výpočtem.
- V příkazu `sro` rozlišit účetní zisk po dani, doloženou částku k rozdělení, skutečnou výplatu a zisk ponechaný ve firmě. Při hledání mzdy pokaždé přepočítat i změněnou daň.
- Porovnat [DPPDP9](../examples/formulare/dppdp9.json) a [DPPD10](../examples/formulare/dppd10.json) na firmě s odpisem, ztrátou, darem a zálohami. Přidat případ, kdy vyšší základ daně nezvyšuje částku dostupnou společníkovi.
