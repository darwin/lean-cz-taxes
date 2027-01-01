# Jak se model ověřuje

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md) · [Výkladové otázky](otazky.md)

Jakou oporu má konkrétní částka? [Průchod příkladem](halere.md) vede od vstupu přes
výpočet a záznam EPO až k důkazu. Při kontrole vlastního výsledku začněte
[ročním dokladem](vystup.md#doklad-v-json).

[Pokrytí podle roku](#pokrytí-podle-roku) · [Výsledky porovnání](#přehled-a-pokrytí) ·
[Věty](#věty) · [Citace](#citace) · [Jak přidat případ](#formát-záznamu) ·
[Testování dokumentace](#kontrola-dokumentace)

## Pokrytí podle roku

Všechna uvedená období mají v projektu [vyhlášené parametry](hranice-modelu.md) a vlastní období výpočtu.
Tabulka shrnuje **doložená porovnání** pro vybrané případy. Podpora roku sama o sobě nezaručuje
shodu všech řádků s formulářem ani pokrytí všech změn zákona.

| Oblast | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DPFO a korekce | [Plné](../validation/formulare/dpfdp5-prilohy.json) a [zkrácené](../validation/formulare/dpfzc1-2020.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp6-prilohy.json) a [zkrácené](../validation/formulare/dpfzc1.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp6-prilohy.json) a [zkrácené](../validation/formulare/dpfzc1.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp6-prilohy.json) a [zkrácené](../validation/formulare/dpfzc1.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp7-prilohy.json) a [zkrácené](../validation/formulare/dpfzc2.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp7-prilohy.json) a [zkrácené](../validation/formulare/dpfzc2.json) přiznání, korekce | [Plné](../validation/formulare/dpfdp7-prilohy.json) a [zkrácené](../validation/formulare/dpfzc2.json) přiznání, korekce | Korekce neověřené, [čekáme na EPO](../BACKLOG.md#sledovat) |
| Mzdy a dohody | [DPP](../validation/priklady/dpp-2020.json) | [DPČ](../validation/priklady/dpc-2021.json) | [DPP](../validation/priklady/dpp-2022.json) | [DPP](../validation/priklady/dpp-2023.json) a [DPČ](../validation/priklady/dpc-2023.json) | [Výpočty DPP a DPČ včetně rozdílů](../validation/priklady/finance-dohody-2024.json) | [Pojistné z DPP ve zkoušce KDP](../validation/priklady/kdp-zkousky-2025-jaro.json) | [Pracovní poměr a DPČ u jednoho plátce](../validation/priklady/fs-zalohy-ze-mzdy.json) | [Hranice DPP a DPČ a zdravotní minimum](../validation/priklady/zpmv-platby-2027.json) |
| Důchodové pojistné OSVČ | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2020.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2021.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2022.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2023.json) a [meze](../validation/priklady/cssz-minima-2024.json) | [Minima a maximum](../validation/priklady/cssz-minima-2024.json) a [přehled ČSSZ](../validation/formulare/cssz-osvc-2024.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc.json) | Zálohy z oddílu F přehledu za 2025. Na roční přehled čekáme. | [Vybrané hodnoty ČSSZ](../validation/priklady/cssz-udaje-2027.json) |
| Zdravotní pojistné OSVČ | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2020.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2021.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2022.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2023.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2024.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc.json) | Zálohy z přehledu za 2025 | [Vybrané platby ZP MV](../validation/priklady/zpmv-platby-2027.json) |
| Paušální režim | Režim ještě neexistoval. | [Záloha](../validation/priklady/fs-pausalni-zalohy-2021.json) | [Záloha](../validation/priklady/fs-pausalni-zalohy-2022.json) | [Všechna pásma](../validation/priklady/fs-pausalni-zalohy-2023.json) | [Všechna pásma](../validation/priklady/fs-pausalni-zalohy-2024.json) | [Měsíční zálohy](../validation/priklady/fs-pausalni-zalohy.json) | Zálohy podle pásem | Zálohy podle pásem, přirážka čeká na ověření v EPO |
| DPPO bez úprav základu | [II. oddíl EPO](../validation/formulare/dppdp8.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppd10.json) | Bez porovnání s přiznáním |
| DPH | [Tři sazby](../validation/formulare/dphdp3.json) a [identifikovaná osoba](../validation/priklady/pohoda-dph-sluzby-2020.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Přechod do ledna](../validation/priklady/fs-dph-platcovstvi-2025.json) a [únorové EPO](../validation/formulare/dphdp3.json) | [Registrace](../validation/priklady/fs-dph-platcovstvi-2025.json) a [lhůta odpočtu](../validation/priklady/fs-dph-odpocet-2025.json) a [souhrnné hlášení](../validation/priklady/dauc-souhrnne-hlaseni-2025.json) | [Tuzemské doklady i služby přes hranice](../validation/formulare/dphdp3.json) a [kontrolní hlášení](../validation/formulare/dphkh1.json) | [Lednový nákup z EU po dosažení limitu v roce 2026](../validation/priklady/ucetni-portal-limit-zbozi-2027.json), bez porovnání s přiznáním |
| Termíny v daném kalendářním roce | [Test zákonných lhůt](../tests/test_cli.py) | [Test zákonných lhůt](../tests/test_cli.py) | [Test zákonných lhůt](../tests/test_cli.py) | Lhůty za toto období jsou ověřené až v roce 2024. | [Oznámení a lednová záloha](../validation/priklady/fs-lhuty-tiskove-zpravy.json) | [Daňový kalendář](../validation/priklady/fs-danovy-kalendar.json) | Daňový kalendář | [Daňový kalendář](../validation/priklady/fs-danovy-kalendar.json) a [oznámení](../validation/priklady/fs-lhuty-tiskove-zpravy.json) |

Formulář DPH jen sečte zadané základy a daně. Výběr sazby, období a místa plnění ověřují
[testy DPH](../tests/test_vat.py), den přiznání [příklady pořízení zboží z EU](../validation/priklady/dauc-dph-nakupy-z-eu.json) a zařazení do kontrolního hlášení
[odpovědi Finanční správy](../validation/priklady/fs-kontrolni-hlaseni-dotazy.json). Odpisy, ztráty a vyúčtování firmy mají [vlastní testy](../tests/test_business.py).
U vozidel M1 porovnáváme také [tabulky odpisů Finanční správy](../validation/priklady/fs-odpisy-m1.json). Zdroj čísluje roky od pořízení, v modelu
začínáme rokem 2024.

[Rok 2027](hranice-modelu.md#rok-2027) má například vlastní limity a nové slevy.
U [odhadu dalšího období](vstup/roky.md#rok-bez-vyhlášených-parametrů) zkontrolujte použitý rok pravidel
a nahrazené parametry. Každá použitá korekce v odhadu je označena jako neověřená.

## Přehled a pokrytí

Každý případ představuje syntetické zadání s doloženým výsledkem. Jeden případ může ověřovat
víc hodnot. Nejvíc nám o výpočtu řeknou hodnoty, které zdroj sám dopočítal. Některé řádky
formuláře jen zopakují zadanou částku.

- **Odchylka** je rozdíl proti zdroji. Ukládáme původní hodnotu, výsledek modelu a důvod rozdílu.
  Nová nevysvětlená odchylka kontrolu zastaví.
- **Část mimo model** je údaj, který model vůbec nepočítá. Uvádíme ho zvlášť s vysvětlením.
- **Pokrytí** pod tabulkou rozlišuje použití deklarace ve výpočtu a skutečné porovnání řádku. I použitá sazba může být
  pro konkrétní výsledek bez vlivu. To zkoušíme [změnou konstant](#které-částky-případy-hlídají).

Přehled sestavuje `tools/external_cases.py` ze záznamů. Současně načítá seznam citací a katalog
veřejných vět z Leanu pro [souhrn v README](../README.md#proč-výsledkům-věřit). Vygenerované počty
popisují rozsah kontrol. Správnost právního posouzení z nich nelze odvodit. Po změně případu, pravidla,
citace nebo věty přehledy obnoví `python3 -BEs tools/external_cases.py --write-doc` po sestavení modelu.
`just check` ověří obsah obou přehledů.

<!-- vnejsi-pripady:zacatek -->

| Druh zdroje | Zdrojů | Případů | Porovnaných hodnot | Z toho dopočítal zdroj | Odchylek s důvodem | Částí mimo model |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| formulář | 28 | 230 | 1906 | 1535 | 36 | 4 |
| úřední příklad | 48 | 319 | 880 | 789 | 8 | 34 |
| zkouška | 5 | 17 | 66 | 64 | 1 | 8 |
| výuka | 83 | 239 | 1124 | 1016 | 56 | 23 |
| nezávislý model | 4 | 46 | 103 | 101 | 1 | 7 |
| soudní rozhodnutí | 7 | 40 | 88 | 76 | 2 | 3 |
| **celkem** | **175** | **891** | **4167** | **3581** | **104** | **79** |

Výsledek v soudních rozhodnutích: sám dovodil 6×, potvrdil proti námitce 23×, převzal bez sporu 11×.

Z 834 deklarací s oporou pravidla se varianty vnějších případů dotknou 632.
Z 196 druhů řádků tabulky porovnávají případy 194.
U 174 z nich porovnáváme řádek samostatně nebo v součtu s výsledkem, který zdroj dopočítal.
U dalších 20 porovnáváme jen zadané hodnoty.

<details>
<summary>Jednotlivé zdroje a odkazy na záznamy</summary>

| Zdroj | Druh | Příkaz | Případů | Hodnot | Odchylek | Záznam |
| --- | --- | --- | ---: | ---: | ---: | --- |
| [ČPZP, přehled OSVČ za rok 2020 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2020/) | formulář | `dpfo` | 2 | 14 | 0 | [cpzp-osvc-2020.json](../validation/formulare/cpzp-osvc-2020.json) |
| [ČPZP, přehled OSVČ za rok 2021 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2021/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2021.json](../validation/formulare/cpzp-osvc-2021.json) |
| [ČPZP, přehled OSVČ za rok 2022 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2022/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2022.json](../validation/formulare/cpzp-osvc-2022.json) |
| [ČPZP, přehled OSVČ za rok 2023 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2023/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2023.json](../validation/formulare/cpzp-osvc-2023.json) |
| [ČPZP, přehled OSVČ za rok 2024 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2024/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2024.json](../validation/formulare/cpzp-osvc-2024.json) |
| [ČPZP, přehled OSVČ za rok 2025 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2025/) | formulář | `dpfo` | 11 | 54 | 0 | [cpzp-osvc.json](../validation/formulare/cpzp-osvc.json) |
| [ČPZP, přehledy OSVČ za roky 2020 až 2025, výpočet jednotlivých řádků](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2025/) | formulář | `prehled` | 19 | 198 | 0 | [cpzp-prehled.json](../validation/formulare/cpzp-prehled.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2020, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2020) | formulář | `dpfo` | 3 | 18 | 0 | [cssz-osvc-2020.json](../validation/formulare/cssz-osvc-2020.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2021, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2021) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2021.json](../validation/formulare/cssz-osvc-2021.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2022, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2022) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2022.json](../validation/formulare/cssz-osvc-2022.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2023, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2023) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2023.json](../validation/formulare/cssz-osvc-2023.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2024, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2024) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2024.json](../validation/formulare/cssz-osvc-2024.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2025, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025) | formulář | `dpfo` | 13 | 51 | 0 | [cssz-osvc.json](../validation/formulare/cssz-osvc.json) |
| [EPO, přiznání k dani z nemovitých věcí na rok 2026](https://adisspr.mfcr.cz/pmd/epo/novy/DNE_DP6) | formulář | `nemovitosti` | 26 | 90 | 0 | [dnedp6.json](../validation/formulare/dnedp6.json) |
| [Přiznání k dani z příjmů fyzických osob za rok 2020, přílohy č. 1 až 3, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP5) | formulář | `dpfo` | 6 | 56 | 0 | [dpfdp5-prilohy.json](../validation/formulare/dpfdp5-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob za roky 2021, 2022, 2023, přílohy č. 1 až 4, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP6) | formulář | `dpfo` | 19 | 163 | 0 | [dpfdp6-prilohy.json](../validation/formulare/dpfdp6-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob, elektronický formulář „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 1 | 9 | 1 | [dpfdp7-pausal.json](../validation/formulare/dpfdp7-pausal.json) |
| [Přiznání k dani z příjmů fyzických osob, přílohy č. 1 až 4, slevy a stránka Zálohy elektronického formuláře „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 62 | 693 | 16 | [dpfdp7-prilohy.json](../validation/formulare/dpfdp7-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob, elektronický formulář „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 2 | 16 | 6 | [dpfdp7.json](../validation/formulare/dpfdp7.json) |
| [Přiznání k dani z příjmů fyzických osob za rok 2020, pouze příjmy ze závislé činnosti z tuzemska, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC1) | formulář | `dpfo` | 1 | 14 | 0 | [dpfzc1-2020.json](../validation/formulare/dpfzc1-2020.json) |
| [Přiznání k dani z příjmů fyzických osob za roky 2021, 2022, 2023, pouze příjmy ze závislé činnosti z tuzemska, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC1) | formulář | `dpfo` | 3 | 33 | 0 | [dpfzc1.json](../validation/formulare/dpfzc1.json) |
| [Přiznání k dani z příjmů fyzických osob pro poplatníky mající pouze příjmy ze závislé činnosti ze zdrojů na území České republiky, elektronický formulář na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC2) | formulář | `dpfo` | 9 | 83 | 13 | [dpfzc2.json](../validation/formulare/dpfzc2.json) |
| [EPO, přiznání k dani z přidané hodnoty za březen 2026, oddíl C s opravou daně z nezaplacených prodejů](https://adisspr.mfcr.cz/pmd/epo/novy/DPH_DP3) | formulář | `dph` | 1 | 24 | 0 | [dphdp3-nedobytna.json](../validation/formulare/dphdp3-nedobytna.json) |
| [EPO, přiznání k dani z přidané hodnoty za roky 2020, 2021, 2022, 2023, 2024 a 2026, oddíl C](https://adisspr.mfcr.cz/pmd/epo/novy/DPH_DP3) | formulář | `dph` | 21 | 221 | 0 | [dphdp3.json](../validation/formulare/dphdp3.json) |
| [EPO, kontrolní hlášení DPH za květen 2026, oddíl C](https://adisspr.mfcr.cz/pmd/epo/novy/DPH_KH1) | formulář | `dph` | 2 | 19 | 0 | [dphkh1.json](../validation/formulare/dphkh1.json) |
| [EPO, daň z příjmů právnických osob za rok 2026, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_D10) | formulář | `sro` | 2 | 12 | 0 | [dppd10.json](../validation/formulare/dppd10.json) |
| [EPO, daň z příjmů právnických osob za rok 2020, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_DP8) | formulář | `sro` | 1 | 6 | 0 | [dppdp8.json](../validation/formulare/dppdp8.json) |
| [EPO, daň z příjmů právnických osob za roky 2021, 2022, 2023, 2024 a 2025, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_DP9) | formulář | `sro` | 6 | 36 | 0 | [dppdp9.json](../validation/formulare/dppdp9.json) |
| [22HLAV, paušální daň pro rok 2022, měsíční platba a vypořádání po skončení roku](https://www.22hlav.cz/termin-pro-prihlaseni-k-pausalni-dani-v-roce-2022-10-1-2022) | výuka | `dpfo` | 1 | 3 | 0 | [22hlav-pausalni-dan-2022.json](../validation/priklady/22hlav-pausalni-dan-2022.json) |
| [ABRA Flexi, Sleva pro pracující důchodce od 2025, příklady výpočtu 1 a 2](https://podpora.flexibee.eu/cs/articles/10485415-sleva-pro-pracujici-duchodce-od-2025) | výuka | `dpfo` | 2 | 8 | 0 | [abra-flexi-sleva-duchodce.json](../validation/priklady/abra-flexi-sleva-duchodce.json) |
| [ABRA Software, změny na pojistném od 1. 1. 2025, souhrnné mzdové listy, str. 6–7](https://help.abra.eu/cs/26.1/G3/Content/PartP_PDF_prirucky/PDF_by_Hand/LegislativaMetodikaCZ/Zmeny_na_pojistnem_2025.pdf#page=6) | nezávislý model | `dpfo` | 2 | 10 | 0 | [abra-rizikova-prace-2025.json](../validation/priklady/abra-rizikova-prace-2025.json) |
| [ACCA, zkouška TX-CZE, prosinec 2025, zpráva zkoušejícího, příklad 2](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_d25.pdf#page=4) | zkouška | `dpfo` | 1 | 4 | 0 | [acca-tx-cze-2025-12.json](../validation/priklady/acca-tx-cze-2025-12.json) |
| [ACCA, Taxation – Czech (TX-CZE), zpráva zkoušejícího za červen 2026, registrace k DPH](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_j26.pdf#page=4) | zkouška | `dph` | 1 | 1 | 0 | [acca-tx-cze-2026-06-dph.json](../validation/priklady/acca-tx-cze-2026-06-dph.json) |
| [ACCA, Taxation – Czech (TX-CZE), zpráva zkoušejícího za červen 2026](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_j26.pdf) | zkouška | `dpfo` | 1 | 1 | 0 | [acca-tx-cze-2026-06.json](../validation/priklady/acca-tx-cze-2026-06.json) |
| [Compex, Možný způsob zaúčtování dovozu zboží mimo EU, aktualizace 3. 5. 2021, str. 1–2](https://www.compex.cz/www/faq_dokumenty/Dovoz_zbozi_mimo_EU.pdf#page=1) | výuka | `dph` | 3 | 13 | 0 | [compex-dph-dovoz.json](../validation/priklady/compex-dph-dovoz.json) |
| [Consap, Zdravotní pojištění, pracovní listy, výpočet a odvod zdravotního pojištění, snímky 50–52](https://vzdelaniconsap.cz/wp-content/uploads/2024/08/3.lekce-Zdravotni-pojisteni-pracovni-listy.pdf#page=50) | výuka | `dpfo` | 4 | 11 | 0 | [consap-zdravotni-minimum-2024.json](../validation/priklady/consap-zdravotni-minimum-2024.json) |
| [ČSSZ, chyby v přehledu vedlejší činnosti za rok 2025, přihlášení k účasti v části E, s. 1](https://www.cssz.gov.cz/documents/20143/2100276/Chyba%2Bp%C5%99i%2Bvypln%C4%9Bn%C3%AD%2Bp%C5%99ehledu%2BOSV%C4%8C%2Bvykon%C3%A1vaj%C3%ADc%C3%AD%2Bvedlej%C5%A1%C3%AD%2B%C4%8Dinnost%2Bse%2Bm%C5%AF%C5%BEe%2Bprodra%C5%BEit.pdf/ce5131f2-4b03-dc24-5fb2-59f78b2eed4d#page=1) | úřední příklad | `dpfo` | 1 | 2 | 0 | [cssz-dobrovolna-ucast.json](../validation/priklady/cssz-dobrovolna-ucast.json) |
| [ČSSZ, minima a maxima důchodového pojištění OSVČ pro roky 2023 a 2024, strana 1](https://www.cssz.gov.cz/documents/20143/2571627/OSV%C4%8C23%2BTabulka%2Bminim.pdf/f13fc3a2-ba67-43d3-c3d5-63a8fa96a90a#page=1) | úřední příklad | `dpfo` | 7 | 21 | 0 | [cssz-minima-2024.json](../validation/priklady/cssz-minima-2024.json) |
| [ČSSZ, Sleva na pojistném pro OSVČ, která je poživatelem starobního důchodu, příklad pro přehled za rok 2025](https://www.cssz.gov.cz/sleva-na-pojistnem-pro-osvc-ktera-je-pozivatelem-starobniho-duchodu) | úřední příklad | `dpfo` | 1 | 4 | 0 | [cssz-osvc-sleva-duchodce.json](../validation/priklady/cssz-osvc-sleva-duchodce.json) |
| [ČSSZ, návody k vyplnění přehledu OSVČ krok za krokem za roky 2020 až 2025, oddíly D a E](https://eportal.cssz.cz/documents/20122/0/OSVC_2025_Jak_vyplnit_a_podat_Prehled_o_prijmech_a_vydajich_OSVC_za_rok_2025_krok_za_krokem.pdf/fc91b83e-eba5-a927-e8cd-2eab428735bf?t=1767167136557#page=9) | úřední příklad | `dpfo` | 8 | 52 | 0 | [cssz-prehled-krok-za-krokem.json](../validation/priklady/cssz-prehled-krok-za-krokem.json) |
| [ČSSZ, přehled o příjmech a výdajích OSVČ za roky 2025 a 2026: lhůty podání](https://www.cssz.gov.cz/web/cz/prehled-o-prijmech-a-vydajich) | úřední příklad | `terminy` | 6 | 6 | 0 | [cssz-prehled-lhuty.json](../validation/priklady/cssz-prehled-lhuty.json) |
| [ČSSZ, rozhodné částky pro účast OSVČ na důchodovém pojištění při vedlejší činnosti v roce 2025](https://www.cssz.gov.cz/documents/20143/3201321/OSVC25%2BRozhodn%C3%A9%2B%C4%8D%C3%A1stky.pdf/7cc1a387-fad8-bec3-520e-8a4a788f61ac) | úřední příklad | `dpfo` | 36 | 108 | 0 | [cssz-rozhodne-castky-2025.json](../validation/priklady/cssz-rozhodne-castky-2025.json) |
| [ČSSZ, sleva na pojistném zaměstnavatele v rámci JMHZ, příklad za květen na s. 1](https://www.cssz.gov.cz/documents/20143/2100276/AKTUALITA_Sleva_na_pojistne%CC%81m_zame%CC%8Cstnavatele_%28zkra%CC%81cene%CC%81_u%CC%81vazky%29__uplatn%CC%8Cova%CC%81ni%CC%81_v_ra%CC%81mci_JMHZ.pdf/b0bab853-ffe1-43b3-1bfd-949f9b7500e7#page=1) | úřední příklad | `propojene` | 1 | 2 | 0 | [cssz-sleva-zkracene-uvazky.json](../validation/priklady/cssz-sleva-zkracene-uvazky.json) |
| [ČSSZ, slevy na pojistném včetně otázek a odpovědí, aktualizováno 15. 4. 2026](https://www.cssz.gov.cz/slevy-na-pojistnem) | úřední příklad | `dpfo` | 29 | 42 | 1 | [cssz-slevy-na-pojistnem.json](../validation/priklady/cssz-slevy-na-pojistnem.json) |
| [ČSSZ, Výkon samostatné výdělečné činnosti a starobní důchod, Národní pojištění 7/2017, příklady na s. 8 (PDF s. 2)](https://www.cssz.gov.cz/documents/20143/247194/NP_7_2017_7_10.pdf/c29286a6-48fe-7c92-cde3-51517ac42424#page=2) | úřední příklad | `dpfo` | 1 | 4 | 0 | [cssz-stridani-cinnosti.json](../validation/priklady/cssz-stridani-cinnosti.json) |
| [ČSSZ, údaje důchodového a nemocenského pojištění pro rok 2027 (zveřejněno 9. 12. 2026)](https://www.cssz.gov.cz/web/cz/uvod/-/asset_publisher/GQ48v1KeNe0J/content/id/3375422) | úřední příklad | `dpfo` | 9 | 21 | 0 | [cssz-udaje-2027.json](../validation/priklady/cssz-udaje-2027.json) |
| [ČSSZ, dotazy a zajímavosti, zahájení vedlejší činnosti od 1. března 2027](https://www.cssz.gov.cz/dotazy-a-zajimavosti) | úřední příklad | `dpfo` | 1 | 2 | 0 | [cssz-zprosteni-zaloh.json](../validation/priklady/cssz-zprosteni-zaloh.json) |
| [Daně profi, Paušální režim a optimalizace daně z příjmů fyzických osob, tabulky výše paušální daně na rok 2024](https://www.dane.du.cz/33/pausalni-rezim-a-optimalizace-dane-z-prijmu-fyzickych-osob-osvobozeni-od-eet-uniqueidmRRWSbk196FNf8-jVUh4Erh15QSgtZoWZi_PLlijiKpZwRYsMFH_3w/?serp=1&uri_view_type=18&version_year=2023) | výuka | `dpfo` | 3 | 18 | 7 | [daneprofi-pausalni-dan-2024.json](../validation/priklady/daneprofi-pausalni-dan-2024.json) |
| [Daně pro lidi, roční zúčtování daně ze závislé činnosti za rok 2025, příklady 1 a 2](https://www.daneprolidi.cz/clanek/rocni-zuctovani-dane-ze-zavisle-cinnosti-2.htm) | výuka | `dpfo` | 2 | 3 | 0 | [daneprolidi-zuctovani-2025.json](../validation/priklady/daneprolidi-zuctovani-2025.json) |
| [DAUC, Nákupy z EU z pohledu DPH, příklady 5 a 6](https://www.dauc.cz/clanky/8899/nakupy-z-eu-z-pohledu-dph) | výuka | `dph` | 2 | 4 | 0 | [dauc-dph-nakupy-z-eu.json](../validation/priklady/dauc-dph-nakupy-z-eu.json) |
| [DAUČ, článek Úpravy odpočtu, krácení a vyrovnání (2017)](https://www.dauc.cz/clanky/6401/upravy-odpoctu-kraceni-a-vyrovnani) | výuka | `dph` | 4 | 4 | 0 | [dauc-dph-uprava-odpoctu.json](../validation/priklady/dauc-dph-uprava-odpoctu.json) |
| [DAUČ, články o snížení odpočtu při zrušení registrace (2020 a 2022)](https://www.dauc.cz/clanky/10843/snizeni-odpoctu-dane-pri-zruseni-registrace-platce) | výuka | `dph` | 3 | 5 | 0 | [dauc-dph-zruseni-registrace.json](../validation/priklady/dauc-dph-zruseni-registrace.json) |
| [DAUČ, Kdy se podává souhrnné hlášení (12. 3. 2025), příklady 3 a 4 na služby pro firmy z EU](https://www.dauc.cz/clanky/14889/kdy-se-podava-souhrnne-hlaseni) | výuka | `dph` | 2 | 6 | 0 | [dauc-souhrnne-hlaseni-2025.json](../validation/priklady/dauc-souhrnne-hlaseni-2025.json) |
| [Daňová a hospodářská kartotéka, Kdo, kdy a komu má uhradit zákonné pojištění odpovědnosti zaměstnavatele?](https://www.dauc.cz/clanky/3557/kdo-kdy-a-komu-ma-uhradit-zakonne-pojisteni-odpovednosti-zamestnavatele) | výuka | `propojene` | 2 | 3 | 0 | [dauc-urazove-pojisteni.json](../validation/priklady/dauc-urazove-pojisteni.json) |
| [Portál POHODA, DPČ s doplatkem do minima, výpočet v roce 2021](https://firmy.pohoda.cz/dane-ucetnictvi-mzdy/mzdy-a-prace/dohody-o-provedeni-prace-a-pracovni-cinnosti-v-roc/) | výuka | `dpfo` | 1 | 4 | 0 | [dpc-2021.json](../validation/priklady/dpc-2021.json) |
| [E15, zdanění dohody o pracovní činnosti v roce 2023, příklady přivýdělku, důchodce a podnikatelky](https://www.e15.cz/finexpert/danove-priznani/zdaneni-dohody-o-pracovni-cinnosti-v-roce-2023-v-prikladech-1394030) | výuka | `dpfo` | 3 | 8 | 0 | [dpc-2023.json](../validation/priklady/dpc-2023.json) |
| [Portál POHODA, dohody konané mimo pracovní poměr, příklady 1 a 2](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/mzdy-a-prace/dohody-konane-mimo-pracovni-pomer/) | výuka | `dpfo` | 4 | 14 | 0 | [dpp-2020.json](../validation/priklady/dpp-2020.json) |
| [E15, dohoda o provedení práce v roce 2022, přivýdělek a student](https://www.e15.cz/finexpert/vydelavame/dohoda-o-provedeni-prace-v-roce-2022-jak-se-pocitaji-dane-odvody-pojisteni-a-co-vypoved-1386667) | výuka | `dpfo` | 2 | 8 | 0 | [dpp-2022.json](../validation/priklady/dpp-2022.json) |
| [iPoradce, dohoda o provedení práce v roce 2023, příklad se studentem při odměně 10 001 Kč](https://www.i-poradce.cz/dokument/dohoda-o-provedeni-prace/162134) | výuka | `dpfo` | 1 | 4 | 0 | [dpp-2023.json](../validation/priklady/dpp-2023.json) |
| [Evropská komise, Vysvětlivky k pravidlům DPH pro elektronický obchod (2020)](https://vat-one-stop-shop.ec.europa.eu/system/files/2021-07/vatecommerceexplanatory_28102020_cs.pdf) | úřední příklad | `dph` | 3 | 6 | 0 | [ek-dph-limit.json](../validation/priklady/ek-dph-limit.json) |
| [Evropská komise, Pokyny k jednomu správnímu místu pro DPH (2021)](https://vat-one-stop-shop.ec.europa.eu/system/files/2021-07/OSS_guidelines_cs.pdf) | úřední příklad | `dph` | 5 | 17 | 0 | [ek-dph-oss.json](../validation/priklady/ek-dph-oss.json) |
| [Ekonomikon, společnost s ručením omezeným v roce 2026, rozdělení zisku a zdanění](https://ekonomikon.cz/byznys/druhy-obch-spolecnosti/sro/#k8) | výuka | `sro` | 1 | 5 | 0 | [ekonomikon-sro-2026.json](../validation/priklady/ekonomikon-sro-2026.json) |
| [EURODANĚ, maximální vyměřovací základ a vrácení přeplatku, praktický příklad 2](https://www.eurodane.cz/cz/blog/socialni-pojisteni-maximalni-vymerovaci-zaklad-a-vraceni-preplatku/) | výuka | `dpfo` | 1 | 2 | 1 | [eurodane-preplatek-zamestnance.json](../validation/priklady/eurodane-preplatek-zamestnance.json) |
| [Fakturoid, článek Zrušení registrace plátce DPH (2026)](https://www.fakturoid.cz/almanach/dane/zruseni-registrace-platce-dph) | výuka | `dph` | 4 | 6 | 0 | [fakturoid-dph-zruseni-registrace.json](../validation/priklady/fakturoid-dph-zruseni-registrace.json) |
| [Finance.cz, zdanění práce na dohodu v roce 2024, tabulky DPP v prvním pololetí a DPČ](https://www.finance.cz/clanky/545142-jake-je-zdaneni-prace-na-dohodu-v-roce-2023/) | výuka | `dpfo` | 8 | 32 | 8 | [finance-dohody-2024.json](../validation/priklady/finance-dohody-2024.json) |
| [Finance.cz, deset příkladů zdanění měsíční odměny z DPP v roce 2027](https://www.finance.cz/clanky/kolik-si-vydelate-na-dpp-v-roce-2027-zdaneni-v-10-praktickych-prikladech/) | výuka | `dpfo` | 10 | 44 | 0 | [finance-dpp-2027.json](../validation/priklady/finance-dpp-2027.json) |
| [Finance.cz, přeplatek na zdravotním pojištění OSVČ za rok 2024, příklad 6](https://www.finance.cz/clanky/552612-ktere-osvc-mohou-obdrzet-preplatek-na-zdravotnim-pojisteni-za-rok-2024/) | výuka | `dpfo` | 1 | 3 | 0 | [finance-preplatek-2024.json](../validation/priklady/finance-preplatek-2024.json) |
| [Finance.cz, přeplatky na daňovém bonusu za rok 2023, příklady 1 až 3](https://www.finance.cz/clanky/549352-rocni-danovy-bonus-2023/) | výuka | `dpfo` | 3 | 7 | 1 | [finance-rocni-bonus-2023.json](../validation/priklady/finance-rocni-bonus-2023.json) |
| [Finance.cz, zdravotní pojištění OSVČ za rok 2025 v příkladech](https://www.finance.cz/clanky/zdravotni-pojisteni-za-rok-2025-v-prikladech-v-cem-muze-byt-problem/) | výuka | `dpfo` | 3 | 11 | 0 | [finance-zdravotni-2025.json](../validation/priklady/finance-zdravotni-2025.json) |
| [Finanční zápisník, osoba bez zdanitelných příjmů, výpočet za celý rok 2026](https://www.financnizapisnik.cz/osoba-bez-zdanitelnych-prijmu-zdravotni-pojisteni/) | výuka | `dpfo` | 1 | 2 | 0 | [financni-zapisnik-obzp.json](../validation/priklady/financni-zapisnik-obzp.json) |
| [Finanční správa, daňový kalendář, měsíční odvody daně ze mzdy](https://financnisprava.gov.cz/cs/danovy-kalendar) | úřední příklad | `terminy` | 6 | 62 | 0 | [fs-danovy-kalendar-mzdy.json](../validation/priklady/fs-danovy-kalendar-mzdy.json) |
| [Finanční správa, daňový kalendář pro roky 2025 až 2027](https://financnisprava.gov.cz/cs/danovy-kalendar) | úřední příklad | `terminy` | 18 | 66 | 0 | [fs-danovy-kalendar.json](../validation/priklady/fs-danovy-kalendar.json) |
| [Finanční správa, databáze dotazů veřejnosti k dani z příjmů fyzických osob](https://app.fs.gov.cz/dotazy-verejnosti/) | úřední příklad | `dpfo` | 8 | 10 | 0 | [fs-dotazy-verejnosti.json](../validation/priklady/fs-dotazy-verejnosti.json) |
| [Generální finanční ředitelství, změny v nároku na odpočet DPH, příklady 3 až 7](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/94497_Novela_2025_Informace_zmeny_naroku_odpocet_dane.pdf) | úřední příklad | `dph` | 6 | 20 | 0 | [fs-dph-castecny-odpocet.json](../validation/priklady/fs-dph-castecny-odpocet.json) |
| [Generální finanční ředitelství, změny v nároku na odpočet DPH, příklad 2 na straně 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/94497_Novela_2025_Informace_zmeny_naroku_odpocet_dane.pdf#page=3) | úřední příklad | `dph` | 1 | 3 | 0 | [fs-dph-odpocet-2025.json](../validation/priklady/fs-dph-odpocet-2025.json) |
| [Generální finanční ředitelství, informace ke změnám v plátcovství DPH od 1. 1. 2025 (č. j. 11977/25/7100-30118-203500)](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/11977_25_Informace_ke_zmenam_v_platcovstv2025.pdf#page=3) | úřední příklad | `dph` | 6 | 8 | 0 | [fs-dph-platcovstvi-2025.json](../validation/priklady/fs-dph-platcovstvi-2025.json) |
| [Finanční správa, Povinnosti nově registrovaných plátců DPH dle § 79 odst. 7 ZDPH](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/informace-stanoviska-a-sdeleni/informace-ke-zmenam-v-oblasti-dph-od-01012025/povinnosti-nove-registrovanych-platcu-dph) | úřední příklad | `dph` | 1 | 6 | 0 | [fs-dph-registrace-2025.json](../validation/priklady/fs-dph-registrace-2025.json) |
| [Finanční správa, Kontrolní hlášení DPH, časté dotazy a odpovědi, oddíly III, IV, VI, VIII, X, XI a XVI](https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/kontrolni-hlaseni-dph/caste-dotazy-a-odpovedi) | úřední příklad | `dph` | 18 | 82 | 1 | [fs-kontrolni-hlaseni-dotazy.json](../validation/priklady/fs-kontrolni-hlaseni-dotazy.json) |
| [Finanční správa, Metodická informace k vyplnění kontrolního hlášení (platná od 1. 1. 2024), strana 14, příklad k části A.2](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Metodicka_informace_k_vyplneni_KH_20240101.pdf#page=14) | úřední příklad | `dph` | 1 | 4 | 0 | [fs-kontrolni-hlaseni-metodika.json](../validation/priklady/fs-kontrolni-hlaseni-metodika.json) |
| [Finanční správa, Metodická informace k vyplnění kontrolního hlášení (platná od 1. 1. 2024), strany 25 a 26, příklad opravy podle § 74a](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Metodicka_informace_k_vyplneni_KH_20240101.pdf#page=25) | úřední příklad | `dph` | 1 | 5 | 0 | [fs-kontrolni-hlaseni-nedobytna-odberatel.json](../validation/priklady/fs-kontrolni-hlaseni-nedobytna-odberatel.json) |
| [Finanční správa, Metodická informace k vyplnění kontrolního hlášení (platná od 1. 1. 2024), strana 19, příklad opravy podle § 46](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Metodicka_informace_k_vyplneni_KH_20240101.pdf#page=19) | úřední příklad | `dph` | 1 | 5 | 0 | [fs-kontrolni-hlaseni-nedobytna.json](../validation/priklady/fs-kontrolni-hlaseni-nedobytna.json) |
| [Finanční správa, lhůty přiznání za roky 2023 až 2025, žádosti o roční zúčtování za rok 2025 a oznámení o paušálním režimu pro roky 2024 až 2027](https://financnisprava.gov.cz/cs/financni-sprava/media-a-verejnost/tiskove-zpravy-gfr/tiskove-zpravy-2026/pausalni-dan-2027-nove-zalohy-a-moznost-eet-off) | úřední příklad | `terminy` | 13 | 15 | 1 | [fs-lhuty-tiskove-zpravy.json](../validation/priklady/fs-lhuty-tiskove-zpravy.json) |
| [Finanční správa, termíny přiznání a placení daně z nemovitých věcí v letech 2025 až 2027](https://financnisprava.gov.cz/cs/dane/dane/dan-z-nemovitych-veci/danove-priznani/termin-podani-danoveho-priznani) | úřední příklad | `nemovitosti` | 5 | 7 | 0 | [fs-nemovitosti-terminy.json](../validation/priklady/fs-nemovitosti-terminy.json) |
| [Finanční správa, spojená verze ZDP s odůvodněním změn v konsolidačním balíčku, § 30e, tabulky odpisů na str. 39](https://financnisprava.gov.cz/assets/cs/prilohy/d-zakony/Spojena_verze_ZDP-konsolidacni_balicek.pdf#page=39) | úřední příklad | `sro` | 9 | 28 | 1 | [fs-odpisy-m1.json](../validation/priklady/fs-odpisy-m1.json) |
| [Finanční správa, dotazy a odpovědi k paušální dani](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/dotazy-a-odpovedi/dotazy-a-odpovedi-k-pausalni-dani) | úřední příklad | `dpfo` | 13 | 19 | 0 | [fs-pausalni-dan-dotazy.json](../validation/priklady/fs-pausalni-dan-dotazy.json) |
| [Finanční správa, obecné informace k paušální dani, úhrada záloh a vypořádání po skončení roku](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/obecne-informace) | úřední příklad | `dpfo` | 1 | 4 | 0 | [fs-pausalni-saldo.json](../validation/priklady/fs-pausalni-saldo.json) |
| [Finanční správa, měsíční paušální záloha v roce 2021](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/MP_k_poseckani_pausalnich_zaloh_c.j._71624_21.pdf#page=1) | úřední příklad | `pausalni-zaloha` | 1 | 4 | 0 | [fs-pausalni-zalohy-2021.json](../validation/priklady/fs-pausalni-zalohy-2021.json) |
| [Finanční správa, měsíční paušální záloha v roce 2022](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2021/zmena-castky-pausalni-dane-a-pausalnich) | úřední příklad | `pausalni-zaloha` | 1 | 4 | 0 | [fs-pausalni-zalohy-2022.json](../validation/priklady/fs-pausalni-zalohy-2022.json) |
| [Finanční správa, měsíční zálohy podle pásma paušálního režimu v roce 2023](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/informace-stanoviska-a-sdeleni/2022/informace-fo-zmeny-v-zakone-o-danich-z-prijmu-2023) | úřední příklad | `pausalni-zaloha` | 3 | 12 | 0 | [fs-pausalni-zalohy-2023.json](../validation/priklady/fs-pausalni-zalohy-2023.json) |
| [Finanční správa, měsíční zálohy podle pásma paušálního režimu v roce 2024](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-zakladnim-zmenam-v) | úřední příklad | `pausalni-zaloha` | 3 | 12 | 0 | [fs-pausalni-zalohy-2024.json](../validation/priklady/fs-pausalni-zalohy-2024.json) |
| [Finanční správa, informace k institutu paušální daně pro rok 2025, 2026 a 2027, měsíční zálohy podle pásma](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok) | úřední příklad | `pausalni-zaloha` | 10 | 40 | 0 | [fs-pausalni-zalohy.json](../validation/priklady/fs-pausalni-zalohy.json) |
| [Generální finanční ředitelství, Informace k aplikaci režimu přenesení daňové povinnosti na vybraná plnění v letech 2015 a 2016, části 3 a 4](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-GFR-k-aplikaci-RPDP-na-vybrana-plneni-v-letech-201.pdf) | úřední příklad | `dph` | 8 | 22 | 4 | [fs-preneseni-danove-povinnosti.json](../validation/priklady/fs-preneseni-danove-povinnosti.json) |
| [Finanční správa, pokyny k vyplnění souhrnného hlášení (tiskopis 25 5525, vzor 7), strana 1, příklad 1](https://financnisprava.gov.cz/assets/tiskopisy/5525_7.pdf#page=1) | úřední příklad | `dph` | 1 | 3 | 0 | [fs-souhrnne-hlaseni-pokyny.json](../validation/priklady/fs-souhrnne-hlaseni-pokyny.json) |
| [Finanční správa, příklady měsíční zálohy na daň ze mzdy a souběhu pracovněprávních vztahů u jednoho zaměstnavatele](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/zamestnanci-zamestnavatele/obecne-informace) | úřední příklad | `dpfo` | 9 | 10 | 0 | [fs-zalohy-ze-mzdy.json](../validation/priklady/fs-zalohy-ze-mzdy.json) |
| [Generální finanční ředitelství, Informace č. j. 2032/24/7100-30116-010207 k uplatňování DPH u vybraného osobního automobilu](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/2032-24-Informace-GFR-k-uplatnovani-DPH-u-vybraneho-osobniho.pdf) | úřední příklad | `dph` | 7 | 11 | 0 | [gfr-dph-automobil.json](../validation/priklady/gfr-dph-automobil.json) |
| [Generální finanční ředitelství, Informace č. j. 86122/19/7100-20116-050485, opravy odpočtu daně u dlužníka podle § 74a](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace_GFR_4-12-2019.pdf) | úřední příklad | `dph` | 2 | 10 | 0 | [gfr-dph-nedobytna-odberatel.json](../validation/priklady/gfr-dph-nedobytna-odberatel.json) |
| [Generální finanční ředitelství, Informace č. j. 86122/19/7100-20116-050485 k opravě základu daně v případě nedobytné pohledávky](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace_GFR_4-12-2019.pdf) | úřední příklad | `dph` | 10 | 31 | 0 | [gfr-dph-nedobytna-pohledavka.json](../validation/priklady/gfr-dph-nedobytna-pohledavka.json) |
| [Generální finanční ředitelství, Informace č. j. 39365/25/7100-30116-051722 k opravě odpočtu daně podle § 74b](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace_k_paragrafu_74b_ZDPH.pdf) | úřední příklad | `dph` | 11 | 40 | 0 | [gfr-dph-nezaplaceny-nakup.json](../validation/priklady/gfr-dph-nezaplaceny-nakup.json) |
| [Generální finanční ředitelství, Informace č. j. 55985/17/7100-20116-050485 k vyrovnání a úpravě odpočtu daně](https://financnisprava.gov.cz/assets/cs/obrazky/D/Informace-par77_ZDPH.pdf) | úřední příklad | `dph` | 6 | 8 | 0 | [gfr-dph-ztrata-majetku.json](../validation/priklady/gfr-dph-ztrata-majetku.json) |
| [Generální finanční ředitelství, informace ke změně výše limitu úhrnné částky úroků z úvěrů na bydlení](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf) | úřední příklad | `dpfo` | 5 | 5 | 0 | [gfr-uroky-z-uveru.json](../validation/priklady/gfr-uroky-z-uveru.json) |
| [Grantex, článek Daňové novinky 2027 (16. 12. 2026), lhůta tří měsíců](https://grantex.cz/blog/danove-novinky-2027-jake-zmeny-cekaji-zamestnance-podnikatele-a-firmy/) | výuka | `dph` | 1 | 1 | 0 | [grantex-dph-nezaplaceny-nakup.json](../validation/priklady/grantex-dph-nezaplaceny-nakup.json) |
| [Infoportál, Pojistné na sociální pojištění u zaměstnavatelů a zaměstnanců, příklad změny zaměstnavatele v září 2026](https://www.infoportal.cz/avs2/33/pojistne-na-socialni-pojisteni-u-zamestnavatelu-a-zamestnancu-uniqueidmRRWSbk196FNf8-jVUh4EtZkJFYKrujDfeTHvK5ZwKOkukZUzLWmsA/?coolurl=1&forcedesktop=on&sekce=33&uniqueid=mRRWSbk196FNf8-jVUh4EtZkJFYKrujDfeTHvK5ZwKOkukZUzLWmsA) | výuka | `dpfo` | 1 | 3 | 0 | [infoportal-vraceni-preplatku.json](../validation/priklady/infoportal-vraceni-preplatku.json) |
| [Kancelář 29, měsíční náklady zaměstnavatele v roce 2025, části 1 až 3](https://kancelar29.cz/kolik-stoji-udrzeni-zamestnance-v-roce-2025/) | výuka | `dpfo` | 5 | 16 | 2 | [kancelar29-naklady-2025.json](../validation/priklady/kancelar29-naklady-2025.json) |
| [Komora daňových poradců ČR, kvalifikační zkoušky jaro 2025, příklad k dani z příjmů fyzických osob (pan Veselý), klíč řešení](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/b617836-fd8c-47f4-935b-9cccf2c8431) | zkouška | `dpfo` | 5 | 20 | 0 | [kdp-zkousky-2025-jaro.json](../validation/priklady/kdp-zkousky-2025-jaro.json) |
| [Komora daňových poradců ČR, kvalifikační zkoušky podzim 2025, příklad k dani z příjmů fyzických osob, klíč řešení](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/1490edc-e722-4cdc-8834-44b70a7eb81) | zkouška | `dpfo` | 9 | 40 | 1 | [kdp-zkousky-2025-podzim.json](../validation/priklady/kdp-zkousky-2025-podzim.json) |
| [Kooperativa, převodník kódů OKEČ a CZ-NACE se sazbami zákonného pojištění](https://www.koop.cz/file/edee/2026/03/OkecPrevodnikPDF.pdf) | výuka | `propojene` | 1 | 137 | 5 | [koop-sazby-okec.json](../validation/priklady/koop-sazby-okec.json) |
| [Koordinační výbor GFŘ a KDP, zápis z 29. 4. 2026, příspěvek 625/30.04.25 k osvobození příjmů z úplatného převodu kryptoaktiv](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=40) | úřední příklad | `dpfo` | 2 | 2 | 0 | [kv-kdp-2026-04-kryptoaktiva.json](../validation/priklady/kv-kdp-2026-04-kryptoaktiva.json) |
| [LZDU, paušální daň v roce 2027, tabulka plateb a výpočet roční přirážky za EET OFF](https://lzdu.cz/blog/pausalni-dan-2027) | výuka | `dpfo` | 4 | 13 | 0 | [lzdu-pausalni-dan-2027.json](../validation/priklady/lzdu-pausalni-dan-2027.json) |
| [Matidal, článek Daňové změny 2027 (12. 10. 2026), lhůta tří měsíců](https://www.matidal.cz/danove-zmeny-2027-nejen-eet-ale-take-dulezite-novinky-v-dph) | výuka | `dph` | 2 | 4 | 0 | [matidal-dph-nezaplaceny-nakup.json](../validation/priklady/matidal-dph-nezaplaceny-nakup.json) |
| [MAX Reality, daň z prodeje nemovitosti, příklady prodeje pronajímaného bytu v roce 2026](https://www.max-reality.cz/dan-z-prodeje-nemovitosti/) | výuka | `dpfo` | 3 | 11 | 0 | [max-reality-prodej-bytu.json](../validation/priklady/max-reality-prodej-bytu.json) |
| [Forvis Mazars v e15, letní brigáda, srovnávací tabulka a rozpis pojistného z 23. 6. 2026](https://www.forvismazars.com/cz/cs/prehledy/forvis-mazars-v-mediich/archiv-2026/proc-si-u-letni-brigady-hlidat-hranici-vydelku) | výuka | `dpfo` | 2 | 13 | 0 | [mazars-dpp-2026.json](../validation/priklady/mazars-dpp-2026.json) |
| [Forvis Mazars, Payroll newsletter 2026, návrat slevy na studenta a školkovného od roku 2027](https://www.forvismazars.com/cz/cs/prehledy/newslettery/newslettery-ze-mzdove-oblasti/payroll-newslettery-2026/payroll-newsletter-archiv-2026/navrat-slevy-na-studenta-a-skolkovneho) | výuka | `dpfo` | 2 | 2 | 0 | [mazars-slevy-2027.json](../validation/priklady/mazars-slevy-2027.json) |
| [Ministerstvo financí, povinný příspěvek na produkty spoření na stáří, souběh s dosavadním příspěvkem](https://mf.gov.cz/cs/financni-trh/soukrome-penzijni-systemy/iii-pilir-doplnkove-penzijni-sporeni-a-p/povinny-prispevek-zamestnavatele-na-produkty-spore) | úřední příklad | `dpfo` | 1 | 2 | 0 | [mf-povinny-prispevek.json](../validation/priklady/mf-povinny-prispevek.json) |
| [Money.cz, návod Správné propsání opravy odpočteného DPH](https://money.cz/navod/spravne-propsani-opravy-odpocteneho-dph/) | výuka | `dph` | 1 | 3 | 0 | [money-dph-nezaplaceny-nakup.json](../validation/priklady/money-dph-nezaplaceny-nakup.json) |
| [Money.cz, článek DPH za poslední zdaňovací období roku 2020, 2. díl](https://money.cz/novinky-a-tipy/dane/dph-za-posledni-zdanovaci-obdobi-roku-2020-2-dil/) | výuka | `dph` | 3 | 3 | 0 | [money-dph-uprava-odpoctu.json](../validation/priklady/money-dph-uprava-odpoctu.json) |
| [Money, dvě dohody o provedení práce u jednoho zaměstnavatele v roce 2026](https://money.cz/novinky-a-tipy/mzdy-a-personalistika/dohody-o-provedeni-prace-od-1-1-2025/) | výuka | `dpfo` | 1 | 7 | 0 | [money-dve-dpp.json](../validation/priklady/money-dve-dpp.json) |
| [MPSV, otázky a odpovědi k povinnému příspěvku na produkty spoření na stáří](https://www.mpsv.cz/cms/documents/03c9c571-9ed4-b4c0-1329-830e06cfe02c/Rizikov%C3%A1%20pr%C3%A1ce%20%C3%BAvod_QaA%20(002)_revizeO52%20fin3_aktualizace.pdf) | úřední příklad | `propojene` | 7 | 16 | 0 | [mpsv-prispevek-na-sporeni.json](../validation/priklady/mpsv-prispevek-na-sporeni.json) |
| [Norman, změny pro OSVČ v roce 2027, příklady výpočtu (právní stav k 23. 12. 2026)](https://norman.finance/cz/blog/zmeny-2027-osvc) | výuka | `dpfo` | 6 | 12 | 0 | [norman-osvc-2027.json](../validation/priklady/norman-osvc-2027.json) |
| [Peníze.cz, Paušální daň 2025, tabulky měsíčních a ročních částek podle pásma](https://www.penize.cz/dan-z-prijmu-fyzickych-osob/465138-pausalni-dan-2025-prehled-vyse-dane-a-odvodu-podminky) | výuka | `dpfo` | 3 | 9 | 0 | [penize-pausalni-dan-2025.json](../validation/priklady/penize-pausalni-dan-2025.json) |
| [Podvojné účetnictví v praxi, oddíly 10.3 a 10.4, výplata celého zisku majiteli](https://pfinvize.cz/edu/ucetnictvi#:~:text=Z%201%20000%20000%20K%C4%8D%20zisku) | výuka | `sro` | 1 | 5 | 0 | [pfinvize-zisk.json](../validation/priklady/pfinvize-zisk.json) |
| [Podnikárium, kalkulačka čistého příjmu OSVČ pro roky 2026 a 2027, osvc-math.js verze 1792346167](https://podnikarium.cz/kalkulacky/prijmy-osvc/) | nezávislý model | `dpfo` | 16 | 64 | 0 | [podnikarium-cisty-prijem.json](../validation/priklady/podnikarium-cisty-prijem.json) |
| [Podnikatel.cz, příspěvek na produkty spoření na stáří, příklad oznámení 20. ledna 2026](https://www.podnikatel.cz/clanky/prispevek-na-produkty-sporeni-na-stari-a-dan-z-prijmu/) | výuka | `dpfo` | 1 | 2 | 0 | [podnikatel-prvni-prispevek.json](../validation/priklady/podnikatel-prvni-prispevek.json) |
| [Podnikatel.cz, článek o místním koeficientu v Říčanech (24. 6. 2026)](https://www.podnikatel.cz/clanky/ricany-letos-omylem-zvysily-dan-z-nemovitosti-pro-rok-2027-schvalily-vyrazne-snizeni/) | výuka | `nemovitosti` | 3 | 3 | 1 | [podnikatel-ricany-nemovitosti.json](../validation/priklady/podnikatel-ricany-nemovitosti.json) |
| [Podnikatel.cz, rozdělení vyměřovacího základu u náročných profesí, příklad za březen 2025](https://www.podnikatel.cz/clanky/zmeny-ve-vypoctu-vymerovaciho-zakladu-u-narocnych-profesi-od-roku-2025/) | výuka | `dpfo` | 1 | 4 | 0 | [podnikatel-rizikova-prace.json](../validation/priklady/podnikatel-rizikova-prace.json) |
| [Podnikatel.cz, DPP podle zákona o zemědělství a uplatnění slevy na pojistném, odpověď ČSSZ ke dvěma souběžným dohodám](https://www.podnikatel.cz/clanky/dpp-podle-zakona-o-zemedelstvi-a-uplatneni-slevy-na-pojistnem/) | výuka | `dpfo` | 2 | 2 | 0 | [podnikatel-sezonni-dpp.json](../validation/priklady/podnikatel-sezonni-dpp.json) |
| [Podnikmag, Svěřenský fond pro podnikatele, modelová čísla pro plnění dceři](https://www.podnikmag.cz/sverensky-fond-podnikatel/#:~:text=Modelov%C3%A1%20%C4%8D%C3%ADsla) | výuka | `propojene` | 1 | 2 | 0 | [podnikmag-fond.json](../validation/priklady/podnikmag-fond.json) |
| [Portál POHODA, články Odpočet DPH v krácené výši (2012) a Odpočet DPH a korekční mechanismy, 2. část (2022)](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/odpocet-dph-v-kracene-vysi) | výuka | `dph` | 5 | 18 | 0 | [pohoda-dph-castecny-odpocet.json](../validation/priklady/pohoda-dph-castecny-odpocet.json) |
| [Portál POHODA, článek Neuhrazené závazky a DPH (2025)](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/ucetnictvi/neuhrazene-zavazky-a-dph/) | výuka | `dph` | 3 | 5 | 0 | [pohoda-dph-nezaplaceny-nakup.json](../validation/priklady/pohoda-dph-nezaplaceny-nakup.json) |
| [Portál POHODA, článek Zvláštní režim jednoho správního místa v roce 2024 (2024)](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/zvlastni-rezim-jednoho-spravniho-mista-one-stop-s/) | výuka | `dph` | 1 | 14 | 0 | [pohoda-dph-oss.json](../validation/priklady/pohoda-dph-oss.json) |
| [Portál POHODA, článek Odpočet DPH a korekční mechanismy – 5. část (2022)](https://portal.pohoda.cz/?p=13022) | výuka | `dph` | 4 | 4 | 0 | [pohoda-dph-prodej-majetku.json](../validation/priklady/pohoda-dph-prodej-majetku.json) |
| [Portál POHODA, článek Odpočet DPH 12 měsíců zpětně od registrace (2015)](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/odpocet-dph-12-mesicu-zpetne-od-registrace/) | výuka | `dph` | 3 | 3 | 0 | [pohoda-dph-registrace.json](../validation/priklady/pohoda-dph-registrace.json) |
| [Portál POHODA, přijetí služeb ze zahraničí z pohledu DPH (22. 5. 2020), příklad neplátce s reklamou od irské společnosti](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/prijeti-sluzeb-ze-zahranici-z-pohledu-dph/) | výuka | `dph` | 1 | 4 | 0 | [pohoda-dph-sluzby-2020.json](../validation/priklady/pohoda-dph-sluzby-2020.json) |
| [Portál POHODA, článek Úprava odpočtu daně (2013)](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/uprava-odpoctu-dane) | výuka | `dph` | 4 | 4 | 0 | [pohoda-dph-uprava-odpoctu.json](../validation/priklady/pohoda-dph-uprava-odpoctu.json) |
| [Portál POHODA, články o zrušení registrace k DPH (2015, 2019 a 2023)](https://portal.pohoda.cz/?p=15176) | výuka | `dph` | 3 | 10 | 0 | [pohoda-dph-zruseni-registrace.json](../validation/priklady/pohoda-dph-zruseni-registrace.json) |
| [Portál POHODA, DPP v letech 2024 a 2025, tabulka 2 a komentář k výpočtům](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/mzdy-a-prace/dohody-o-provedeni-prace-z-hlediska-dani-a-odvodu-od-1-1-2025/) | výuka | `dpfo` | 6 | 42 | 4 | [pohoda-dpp-2024-2025.json](../validation/priklady/pohoda-dpp-2024-2025.json) |
| [Portál POHODA, Svěřenský fond v účetnictví a daních, výplata obmyšlenému](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/ucetnictvi/sverenecky-fond-v-ucetnictvi-a-danich/#:~:text=Vybran%C3%A9%20%C3%BA%C4%8Detn%C3%AD%20z%C3%A1pisy) | výuka | `propojene` | 1 | 5 | 0 | [pohoda-fond.json](../validation/priklady/pohoda-fond.json) |
| [Portál POHODA, povinné odvody SP a ZP podnikatele FO v příkladech, tabulky 1 až 3](https://portal.pohoda.cz/pro-podnikatele/jak-zacit-podnikat/povinne-odvody-sp-a-zp-podnikatele-fo-v-prikladech/) | výuka | `dpfo` | 6 | 40 | 0 | [pohoda-osvc-2025.json](../validation/priklady/pohoda-osvc-2025.json) |
| [Portál POHODA, úprava základu daně při přechodu na paušální daň, příklad 1](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dan-z-prijmu/uprava-zakladu-dane-pri-prechodu-na-pausalni-dan/) | výuka | `dpfo` | 1 | 1 | 0 | [pohoda-prechod-na-pausalni-dan.json](../validation/priklady/pohoda-prechod-na-pausalni-dan.json) |
| [Portál POHODA, Souhrnné hlášení, příklad počtu plnění u deseti dodávek a jednoho dobropisu](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/souhrnne-hlaseni) | výuka | `dph` | 1 | 1 | 0 | [pohoda-souhrnne-hlaseni.json](../validation/priklady/pohoda-souhrnne-hlaseni.json) |
| [Portál POHODA, srážková daň z podílu na zisku pro fyzické osoby, příklad společníka A](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dan-z-prijmu/srazkova-dan-z-podilu-na-zisku-pro-fyzicke-osoby/) | výuka | `sro` | 1 | 2 | 1 | [pohoda-srazka-podil.json](../validation/priklady/pohoda-srazka-podil.json) |
| [Portál POHODA, Zákonné pojištění odpovědnosti za pracovní úrazy](https://portal.pohoda.cz/zakon-a-pravo/pracovni-pravo/zakonne-pojisteni-odpovednosti-za-pracovni-urazy/) | výuka | `propojene` | 2 | 3 | 0 | [pohoda-urazove-pojisteni.json](../validation/priklady/pohoda-urazove-pojisteni.json) |
| [Portál POHODA, zvýšení limitu pro registraci DPH a související novinky, příklad 3](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/zvyseni-limitu-pro-registraci-dph-a-souvisejici-novinky/) | výuka | `dpfo` | 1 | 9 | 0 | [pohoda-zmena-pasma-2023.json](../validation/priklady/pohoda-zmena-pasma-2023.json) |
| [Poradce, DPH u služeb a zboží v roce 2025, příklady 6 až 9 s plněními z roku 2024](https://www.i-poradce.cz/dokument/dph-u-sluzeb-a-zbozi-v-roce-2025/164382) | výuka | `dph` | 4 | 8 | 0 | [poradce-dph-zbozi.json](../validation/priklady/poradce-dph-zbozi.json) |
| [Poradce, Podíl na zisku, příklad Neuznané náklady závisí na výši podílu na zisku](https://www.i-poradce.cz/dokument/podil-na-zisku/165702#:~:text=Neuznan%C3%A9%20n%C3%A1klady) | výuka | `propojene` | 1 | 2 | 0 | [poradce-holding.json](../validation/priklady/poradce-holding.json) |
| [Poradce, Pojištění – zdravotní, sociální, nemocenské, příklady 39 a 40 k maximálnímu vyměřovacímu základu](https://www.i-poradce.cz/dokument/pojisteni-zdravotni-socialni-nemocenske/165782) | výuka | `dpfo` | 2 | 5 | 1 | [poradce-maximum-zamestnance.json](../validation/priklady/poradce-maximum-zamestnance.json) |
| [Poradce, OSVČ a paušální daň, tabulka roční paušální daně a veřejných pojistných za rok 2023](https://www.i-poradce.cz/dokument/osvc-pausalni-dan/161778) | výuka | `dpfo` | 3 | 15 | 3 | [poradce-pausalni-dan-2023.json](../validation/priklady/poradce-pausalni-dan-2023.json) |
| [Poradce, OSVČ z pohledu daně z příjmů a pojištění v roce 2024, příklad 49](https://www.i-poradce.cz/dokument/osvc-z-pohledu-dane-z-prijmu-a-pojisteni-v-roku-2024/163477) | výuka | `dpfo` | 1 | 9 | 0 | [poradce-pausalni-rezim-2024.json](../validation/priklady/poradce-pausalni-rezim-2024.json) |
| [Poradce, prodej cenných papírů a podílu obchodní korporace, příklad 1](https://www.i-poradce.cz/dokument/prodej-cennych-papiru-a-podilu-obchodni-korporace/164055) | výuka | `dpfo` | 1 | 3 | 0 | [poradce-prodej-podilu.json](../validation/priklady/poradce-prodej-podilu.json) |
| [Poradce, Roční zúčtování záloh a daňového zvýhodnění za rok 2025, příklady B až D](https://www.i-poradce.cz/dokument/rocni-zuctovani-zaloh-a-danoveho-zvyhodneni-za-rok-2025/165399) | výuka | `dpfo` | 3 | 45 | 0 | [poradce-rocni-zuctovani-2025.json](../validation/priklady/poradce-rocni-zuctovani-2025.json) |
| [Poradce, zálohy na daň z příjmů, příklad 2 za rok 2024](https://www.i-poradce.cz/dokument/zalohy-na-dan-z-prijmu/164682) | výuka | `dpfo` | 1 | 4 | 0 | [poradce-zalohy-2024.json](../validation/priklady/poradce-zalohy-2024.json) |
| [Poradce, Daně v praxi, oddíl 4.1 o odpočtu daru a části ztráty v roce 2026](https://www.i-poradce.cz/dokument/dane-v-praxi/166014) | výuka | `dpfo` | 1 | 9 | 0 | [poradce-ztrata-a-dar.json](../validation/priklady/poradce-ztrata-a-dar.json) |
| [Spočti si, časový test při prodeji nemovitosti, dva pronajímané byty nabyté rok po sobě](https://spoctisi.cz/magazin/casovy-test-prodej-nemovitosti) | výuka | `dpfo` | 2 | 6 | 0 | [spoctisi-prodej-bytu.json](../validation/priklady/spoctisi-prodej-bytu.json) |
| [TCC, důchodová reforma a vyšší odvod za organizaci, příklad za leden 2025](https://tcc.cz/en/inspirace/mzdy-a-pracovni-pravo/639-duchodova-reforma-rizikove-prace-a-vyssi-mira-odvodu-pojistneho-za-organizaci-od-ledna-2025) | výuka | `dpfo` | 1 | 4 | 0 | [tcc-rizikova-prace.json](../validation/priklady/tcc-rizikova-prace.json) |
| [Účetní Portál, nákup z EU za 5 000 Kč a povinnost přiznat českou DPH v lednu 2027, příklad z 19. 12. 2026](https://www.ucetni-portal.cz/clanky/nakup-z-eu-za-5-000-kc-kdy-neplatce-v-lednu-2027-prizna-ceskou-dph) | výuka | `dph` | 2 | 3 | 0 | [ucetni-portal-limit-zbozi-2027.json](../validation/priklady/ucetni-portal-limit-zbozi-2027.json) |
| [Účetní Portál, Pořízení zboží z JČS – 2025, třída 1–004, str. 1](https://data.ucetni-portal.cz/posts/files/29421_raYDX0raxk.pdf#page=1) | výuka | `dph` | 1 | 4 | 0 | [ucetni-portal-porizeni-zbozi.json](../validation/priklady/ucetni-portal-porizeni-zbozi.json) |
| [Účetnictví GD, Daňový kalendář 2026, zákonné pojištění odpovědnosti zaměstnavatele](https://www.ucetnictvi-gd.cz/danovy-kalendar/2026/) | výuka | `terminy` | 1 | 4 | 0 | [ucetnictvi-gd-kalendar-2026.json](../validation/priklady/ucetnictvi-gd-kalendar-2026.json) |
| [Účto 2000, dohoda o pracovní činnosti mimo zaměstnání malého rozsahu, příklady odměn za únor 2025](https://www.ucto2000.cz/UCTOINFO/pk25020.htm) | výuka | `dpfo` | 2 | 8 | 0 | [ucto-dpc-2025.json](../validation/priklady/ucto-dpc-2025.json) |
| [Univerzita Pardubice, Daňové zatížení a další vybrané aspekty zaměstnávání, modelové mzdy v roce 2025, s. 59–66](https://dk.upce.cz/server/api/core/bitstreams/0ce2a712-2983-4438-bc82-950b9eac2583/content#page=59) | výuka | `dpfo` | 3 | 18 | 4 | [upce-zkracene-uvazky.json](../validation/priklady/upce-zkracene-uvazky.json) |
| [UTB ve Zlíně, Uplatnění paušální daně u fyzické osoby, čtyři případové studie v kapitole 9, s. 42–62](https://digilib.k.utb.cz/bitstream/handle/10563/51837/kili%C3%A1nov%C3%A1_2022_dp.pdf?sequence=-1#page=42) | výuka | `dpfo` | 28 | 192 | 0 | [utb-pausalni-dan.json](../validation/priklady/utb-pausalni-dan.json) |
| [Veterinární univerzita Brno, cvičení k sociálnímu a zdravotnímu pojištění 2026, řešený příklad OSVČ](https://cit.vfu.cz/ekonomika/cviceni/4%20SOCA%20ZDRA%202026%20_studenti%20s%20vysledky.pdf#page=41) | výuka | `dpfo` | 2 | 9 | 1 | [vetuni-pojistne-osvc-2025.json](../validation/priklady/vetuni-pojistne-osvc-2025.json) |
| [Veterinární univerzita Brno, Ekonomika, cvičení 2: daň z příjmů, měsíční mzdy pro rok 2026 s výsledky](https://cit.vfu.cz/ekonomika/cviceni/2%20CVICENI%20DAN%20z%20PRIJMU%20_s%20vysledky.pdf) | výuka | `dpfo` | 14 | 53 | 8 | [vfu-mesicni-mzdy-2026.json](../validation/priklady/vfu-mesicni-mzdy-2026.json) |
| [Veterinární univerzita Brno, Ekonomika, cvičení 3: roční zúčtování za rok 2025 s výsledky](https://cit.vfu.cz/ekonomika/cviceni/3%20CVICENI%20ROCNI%20ZUCTOVANI%20_s%20vysledky.pdf) | výuka | `dpfo` | 5 | 52 | 1 | [vfu-rocni-zuctovani-2025.json](../validation/priklady/vfu-rocni-zuctovani-2025.json) |
| [VUT v Brně, Optimální forma podnikání pro nově založený tetovací salon, tabulky 19 a 22](https://www.vut.cz/www_base/zav_prace_soubor_verejne.php?file_id=267045#page=63) | výuka | `dpfo` | 2 | 16 | 7 | [vut-cisty-prijem-osvc.json](../validation/priklady/vut-cisty-prijem-osvc.json) |
| [VUT v Brně, Zdanění příjmů studentů v České republice, tabulka 29 a její výklad na s. 69](https://www.vut.cz/www_base/zav_prace_soubor_verejne.php?file_id=281174#page=69) | výuka | `dpfo` | 1 | 10 | 1 | [vut-prijmy-studentu.json](../validation/priklady/vut-prijmy-studentu.json) |
| [Jan Žáček, lean-cz-law, daň z přidané hodnoty na rok 2027, nálezy a skoky na hranicích](https://github.com/jan-zacek/lean-cz-law/blob/be77affdab55fdb9cdd0347b5ea95cfbb741694a/zakony/235-2004-dan-z-pridane-hodnoty/README.md) | nezávislý model | `dph` | 10 | 11 | 1 | [zacek-dph.json](../validation/priklady/zacek-dph.json) |
| [Jan Žáček, lean-cz-law, daň z nemovitých věcí na rok 2027, modeloví poplatníci a skoky na hranicích](https://github.com/jan-zacek/lean-cz-law/blob/8c03ce69b82e4a26abbba5534b037ff04b8cc2f0/zakony/338-1992-dan-z-nemovitych-veci/README.md#modeloví-poplatníci-kč-ročně) | nezávislý model | `nemovitosti` | 18 | 18 | 0 | [zacek-nemovitosti.json](../validation/priklady/zacek-nemovitosti.json) |
| [Zdravotní pojišťovny VZP, ČPZP a ZP MV: termíny přehledu OSVČ a splatnost záloh](https://www.vzp.cz/platci/informace/osvc/prehled-o-vysi-danoveho-zakladu-osvc-a-doplatek-pojistneho/aktualni-terminy-pro-podani-prehledu) | úřední příklad | `terminy` | 10 | 10 | 0 | [zp-prehled-a-zalohy.json](../validation/priklady/zp-prehled-a-zalohy.json) |
| [Zdravotní pojišťovna ministerstva vnitra ČR, souhrn změn v platbách pojistného od 1. 1. 2027](https://www.zpmvcr.cz/o-nas/aktuality/souhrn-zmen-v-platbach-pojistneho-od-112027) | úřední příklad | `dpfo` | 6 | 7 | 0 | [zpmv-platby-2027.json](../validation/priklady/zpmv-platby-2027.json) |
| [Rozsudek Městského soudu v Praze, daň z nemovitých věcí](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `nemovitosti` | 1 | 4 | 0 | [dan-z-bytu.json](../validation/rozsudky/dan-z-bytu.json) |
| [Rozsudky správních soudů, daň z příjmů fyzických osob](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `dpfo` | 7 | 9 | 1 | [dan-z-prijmu-osob.json](../validation/rozsudky/dan-z-prijmu-osob.json) |
| [Rozsudky správních soudů, kontrolní hlášení, odpočet a nedobytná pohledávka](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `dph` | 5 | 16 | 0 | [dph-lhuty.json](../validation/rozsudky/dph-lhuty.json) |
| [Rozsudky správních soudů, obrat a registrace k DPH](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `dph` | 7 | 13 | 1 | [dph-registrace.json](../validation/rozsudky/dph-registrace.json) |
| [Rozsudky správních soudů, pojistné OSVČ](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `dpfo` | 14 | 37 | 0 | [osvc-pojistne.json](../validation/rozsudky/osvc-pojistne.json) |
| [Rozsudky Nejvyššího správního soudu, podíly na zisku mezi firmami](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `propojene` | 3 | 4 | 0 | [podily-na-zisku.json](../validation/rozsudky/podily-na-zisku.json) |
| [Rozsudky správních soudů, zaměstnání malého rozsahu](https://vyhledavac.nssoud.cz/) | soudní rozhodnutí | `dpfo` | 3 | 5 | 0 | [zamestnani-maleho-rozsahu.json](../validation/rozsudky/zamestnani-maleho-rozsahu.json) |

</details>

<!-- vnejsi-pripady:konec -->

`just check` vypíše také seznam deklarací s oporou pravidla, kterých se žádný případ nedotkl, a druhů řádků tabulky,
které žádný případ neporovnává. Dotčené deklarace se berou z [dokladu varianty](vystup.md#doklad-v-json), u ostatních příkazů ze seznamu v
nástroji a z deklarací u porovnávaných lhůt v JSON. Doklad uvádí pravidla celé větve výpočtu. Deklarace je tedy
„dotčená“, i když by se její chyba v porovnaném řádku neprojevila. Řádky s měsícem, plátcem, rokem ztráty nebo pořadím
nemovité věci tvoří jeden druh.

## Co spouští kontrola projektu

`just check` sestaví model, prověří zdroje, citace, historická znění, příklady, dokumentaci a nástroje.
Zvlášť se spouští zkouška změnou konstant i srovnání s [OECD](#hromadné-srovnání-mezd-s-oecd),
[Lexifinou](#porovnání-s-lexifinou) a [otevřenými kalkulačkami](#otevřené-kalkulačky-osvč-a-mezd).

### Věty

`./alenka sestav` ověří jádrem Leanu všechny věty modelu. Jejich přehled s konkrétními částkami uvádí
[Co model počítá a dokazuje](vysledky.md).

Při každém sestavení [kontrola axiomů](../model/CzTax/Proofs.lean) projde všechny deklarace knihoven
včetně soukromých pomocných kroků. Povoluje jen tři standardní axiomy Leanu `propext`, `Quot.sound`
a `Classical.choice`. Nedokončený důkaz přes `sorry`, vlastní axiom nebo `native_decide`, které spoléhá
na překladač, sestavení zastaví a vypíše dotčené deklarace.

`model/.lake/build/bin/alenka-model vety` vypíše katalog z téhož sestavení. [Kontrola v Leanu](../tests/Proofs.lean)
ověří existenci každé věty, shodu vazeb s jejím výrokem a na záporných vzorcích i kontrolu axiomů.
[Testy dokladu](../tests/test_proofs.py) navíc porovnají veřejné deklarace ve zdrojích, druhy a umístění vět,
zachování důkazů ve snímku a [rozsah důkazů po korekcích](vystup.md#věty-k-použitým-pravidlům).

Každou veřejnou větu pak ověří ještě [druhé jádro](../tools/check_kernel.py). Nanoda je napsaná v Rustu nezávisle na
Leanu a dodává se s ním. Odmítne i větu, kterou by do sestavení vložil metaprogram bez kontroly jádra. Ta by kontrolou
axiomů prošla. Když druhé jádro některý důkaz nezvládne v mezích paměti a času, nástroj větu vypíše a důkaz je potřeba
upravit. Volba `--veta <jméno>` zkusí jen vybranou větu. Důvody postupu uvádí
[rozhodnutí 0064](rozhodnuti/0064-2026-12-25-nezavisle-jadro.md).

Věta s předpoklady, které si odporují, by prošla a nic by neříkala. Každá věta se třemi a více předpoklady má proto
[příklad](../tests/Hypotheses.lean) s konkrétními hodnotami, které je všechny splní. Bez něj kontrola neprojde.
Odmítne i větu omezenou na vyhlášené roky, když to její důkaz nepotřebuje. Zbytečně by pak neplatila pro
[odhad roku](rozhodnuti/0071-2026-12-26-vety-pro-odhad.md).

[Testy důkazu výpočtu](../tests/test_certificate.py) sestaví [důkaz](vystup.md#důkaz-výpočtu) pro všechna doložená roční
zadání z let 2020 až 2027, nechají ho ověřit jádrem a porovnají potvrzené částky s tabulkou. Podvržená částka, `sorry`
ani přidaný axiom nesmějí projít.

### Citace

Příkaz `just check` ověří každý úryvek z modulů `Quotes.lean` proti příslušnému uzlu znění v `sources/esbirka/` a vypíše
počet citací, pokrytých deklarací a číselných hodnot. Úryvek nesmí končit uprostřed slova. U předpisů vedených v
manifestu po obdobích musí citovaná podoba ustanovení v roce citace opravdu platit a konec její účinnosti musí doložit
další znění nebo den uvedený přímo v textu. U novel mimo tento seznam kontrola ověří jen úryvek. Každá citace nese druh:
opora pravidla, podmínka přenesená na vstup, nebo ustanovení mimo model. Počítající deklarace musí mít aspoň jednu oporu
a výpis uvádí počty podle druhu. Ke každé číselné konstantě patří alespoň jeden úryvek s jedinou číselnou hodnotou.
Kontrola ji rozpozná jako částku v Kč, procento, násobek, díl (dvanáctinu) nebo desetinné číslo. V úryvku bez takové
hodnoty bere i počet hodin. Číslo musí být celé i v původním ustanovení včetně znaménka a všech skupin tisíců. Například
samotný konec částky 1 600 000 Kč nedokládá částku 600 000 Kč. Stejná kontrola platí pro historická znění. Průměrná mzda
a hranice sazby a bonusu se z takto ověřených konstant počítají.

Jak se znění vybírají pro jednotlivá období, popisuje [Zdroj dat](vyvoj.md#zdroj-dat).

### Odkazy mezi ustanoveními

[Kontrola odkazů](../tools/check_references.py) čte v textu předpisů odkazy jako „podle § 34 odst. 4 a 5“ nebo „podle
odstavce 3“. Projde všechna znění předpisů vyjmenovaných u období v klíči `periods` [manifestu](../sources/manifest.json) a hledá čtyři druhy
nálezů. Novely citované mimo tento seznam nečte.

| Oddíl evidence | Co kontrola našla |
| --- | --- |
| `bezCile` | Odkaz míří na ustanovení, které v témže znění není. |
| `necitovane` | Úsek citovaný jako opora pravidla odkazuje na ustanovení, které model necituje. |
| `presunute` | Citovaný text je v sousedním znění pod jiným číslem a táž deklarace ho tam necituje. |
| `zmenene` | Táž deklarace cituje stejné místo ve dvou zněních, ale text se z velké části změnil. |

Python připraví odkazy a osnovu znění. O tom, zda cíl v osnově je, rozhodne
[Lean](../model/CheckReferences.lean). Věta `orphans_eq_nil` říká, že výpis je prázdný právě tehdy, když má každý
předaný odkaz cíl v osnově každého svého znění. Správné přečtení odkazu z textu věta nezaručuje, ověřují ho
[testy](../tests/test_check_references.py). Tvar, který nástroj nepřečte, ohlásí jako chybu.

Existenci cíle neověřujeme u odkazů na předpisy mimo `sources/`, na články a přílohy, na výslovně uvedené dřívější
znění, uvnitř příloh a ve zrušovacích ustanoveních. Počty těchto odkazů kontrola vypíše. U rozsahu typu § 26 až 33
ověřuje oba krajní cíle. Přečíslování a změny neporovnává u úseků, které mají méně než čtyři významová slova.

Každý nález má v [evidenci](../validation/odkazy.json) důvod. Nový nález kontrolu zastaví, stejně jako záznam, který už
neplatí. Pokud nález neukazuje na chybu modelu, doplňte citaci, omezení do [hranic modelu](hranice-modelu.md) nebo
záznam s důvodem. V záznamu smí být seznamem jedno z polí `misto`, `cil` a `deklarace`:

```json
{
  "predpis": "586/1992 Sb.",
  "misto": ["§ 23a odst. 5 písm. c)", "§ 23c odst. 8 písm. c)"],
  "cil": "§ 34 odst. 5",
  "od": "2026-01-01",
  "duvod": "Odstavec 5 od 1. 1. 2026 v § 34 chybí, odkaz na něj zůstal."
}
```

Pole `od` a `do` uvádějí začátek účinnosti prvního a posledního znění s nálezem. Chybějí, pokud nález trvá od prvního
nebo do posledního sledovaného znění. U přesunutého a změněného textu označují obě porovnávaná znění.

Porovnání slov najde přesun nebo výraznou změnu textu. Drobnou změnu čísla nebo podmínky nezachytí. Proto má
[odkaz na zrušený strop v § 35c odst. 7](otazky/otazka_dpfo_strop_bonusu.md) dál
[vlastní kontrolu](../tools/findings.py): odstavec 3, na který míří, existuje, jen už neobsahuje maximum.

### Necitovaná ustanovení

Předchozí kontroly začínají u citací, nepoznají proto pravidlo, o kterém model vůbec neví.
[Kontrola necitovaných ustanovení](../tools/check_provisions.py) jde opačným směrem. Prochází stejná znění předpisů
a pro každý nález hledá posouzení v [evidenci](../validation/ustanoveni.json).

| Oddíl evidence | Co obsahuje |
| --- | --- |
| `paragrafy` | Paragraf, který necituje žádná deklarace v žádném znění. |
| `zmeny` | Odstavec, písmeno nebo bod citovaného paragrafu, které se od roku 2026 objevily nebo změnily a model je necituje. |
| `vybrane` | Předpis, ze kterého model potřebuje jen vyjmenovaná ustanovení. Jeho necitované paragrafy se neposuzují. |

Pole `stav` u paragrafu říká, proč citace chybí:

- `mimo`: týká se osob nebo situací, které model nepočítá,
- `vstup`: posuzuje uživatel a výsledek zapíše do vstupu,
- `omezeni`: mohlo by se uživatele týkat, v poli `hranice` je oddíl [hranic modelu](hranice-modelu.md), který ho uvádí,
- `postup`: na výši daně nebo pojistného vliv nemá, například řízení, tiskopisy a přechodná ustanovení.

```json
{
  "predpis": "586/1992 Sb.",
  "stav": "omezeni",
  "hranice": "Slevy a zvýhodnění na děti",
  "ustanoveni": ["§ 35", "§ 35a", "§ 35b"],
  "duvod": "Slevy za zaměstnance se zdravotním postižením a investiční pobídky nepočítáme."
}
```

Kontrola skončí chybou, když ustanovení v evidenci chybí nebo už do ní nepatří a když uvedený oddíl hranic modelu
paragraf nezmiňuje. U změny je v poli `otisk` navíc otisk posouzeného textu. Po další úpravě textu kontrola vyžádá nové
posouzení a nový otisk vypíše. Přesunutý nebo přečíslovaný text za změnu nepovažuje.

O správnosti důvodu kontrola nerozhodne. Paragraf bere za citovaný, jakmile ho cituje aspoň jedna deklarace u jediného
znění, a změny textu v necitovaných paragrafech nesleduje. Starší změny než z roku 2026 neposuzuje.

### Kontrola dokumentace

[Testy dokumentace](../tests/test_docs.py) spustíte přes [`just check-docs`](vyvoj.md#kontrola-při-vývoji). Jsou i součástí
`just check` a CI. Ověřují místní odkazy s cílem u popisku nebo v definici,
kotvy nadpisů, pojmenované kotvy a rozsahy řádků. Popisek může pokračovat na dalším řádku téhož
odstavce. [Webové odkazy](#kontrola-webových-odkazů) mají vlastní kontrolu.
U [mapy nástrojů](../tools/README.md) také vyžadují odkaz na každý modul, skript a styl v `tools/`.
[Přehled testů](../tests/README.md) musí odkazovat na všechny testovací skripty a sdílené pomocné moduly.
[Mapa rozhraní](../model/CzTax/README.md) musí odkazovat na každý modul v `model/CzTax/`.
U [rozhodnutí o modelu a nástrojích](rozhodnuti/README.md) ověřujeme jedinečnost čísel
a shodu přehledu s názvy souborů, daty a titulky v pořadí podle čísla.
U scénářů a podkladů v `examples/` a `tests/fixtures/` kontrolujeme výslovnou [verzi zápisu](scenare.md#verze-zápisu).
Uvedené názvy příkazů a dlouhých voleb `./alenka` porovnáváme s parserem CLI také v běžném textu
a ukázkách shellu bez jejich spuštění. Nabídku šablon kontrolujeme proti souborům a [návodu](podklady.md).

[Přehled příkazů](prikazy.md) má dvě generované tabulky. [Generátor](../tests/command_reference.py)
spustí příkazy nad syntetickými scénáři z hlavičky první tabulky. Pomlčku doplní jen při známém
odmítnutí kombinace. Argumenty a volby pro druhou tabulku převezme ze stejného parseru jako nápověda.
Po změně rozhraní spusťte `just cli-reference` a projděte rozdíly. `just check-docs` obě tabulky
znovu sestaví v paměti a ověří jejich shodu s uloženou verzí.

[Kontrola gramatiky a katalogu](../tests/test_grammar.py) ověřuje stavbu a odkazy pravidel
[EBNF](gramatika/v1.ebnf), porovnává seznamy polí v [katalogu](gramatika/katalog-v1.json) s Leanem,
Pythonem a sloupci CSV a prochází cesty a typy v ukázkových scénářích. V [příkladech zápisu](gramatika/priklady.md)
označte záměrnou chybu například `<!-- chyba: zapis platné datum -->`. Skutečný příkaz `over --json`
musí u prvního problému vrátit očekávaný druh chyby a uvedený úryvek zprávy.

Chcete-li ověřit spustitelný příklad, na řádek těsně nad blok kódu vložte `<!-- overit -->`.
Kontrola přijímá `alenka`, celý dokument `markdown`, roční `json`, `lean` a vybrané příkazy `bash`.
Pro samostatný formát uveďte i nástroj, například `<!-- overit: sro -->` před blokem `json`.
Značka `<!-- overit: dobropis -->` vloží opravu do [evidence DPH](../examples/dph.json)
a ověří částky i období obou stran.
Všechny vstupy musí být syntetické. Příkazy se volají přímo ze seznamu povolených tvarů bez shellu.
Instalační příkazy, soukromé cesty a stahování dat do těchto ukázek nepatří.

Zvlášť se porovnává výstup v README, doplnění zakázky v [rychlém startu](rychly-start.md),
[přeplatek](vystup.md), [změna salda po uplatnění daru](tahak.md#jedna-otázka-a-dvě-varianty),
[tři případy z daňové kanceláře](pro-danare.md), obě varianty [korekce výdajů](halere.md),
[nalezené tržby](nastroje.md#zpětný-výpočet) a [skok odvodů](nastroje.md#průběh-odvodů-přes-rozsah-příjmu).
Poslední dva příkazy mají vlastní značku `<!-- overit: cil -->` a `<!-- overit: skok -->`, aby kontrola
porovnala výsledek i s tabulkou a částkami v textu.
S výpočtem se porovnávají i [odměny ze dvou DPP](vstup/prijmy.md#více-vztahů-a-dpč), [vyúčtování firmy](dppo.md),
tabulky [rodiny a více firem](propojene-scenare.md) a [dvě cenové varianty po registraci k DPH](dph.md).
Hodnoty v [parametrech jednotlivých let](hranice-modelu.md#parametry-jednotlivých-let) a [limity obratu](dph.md#obrat-v-letech-2020-až-2024)
kontrolujeme proti konstantám modelu.
Testy scénářů založí přes `zaloz` každou [šablonu](podklady.md) pro všechny nabízené roky.
Ověří otazníky i výpočet po doplnění syntetických částek.

[Testy terminálu](../tests/test_terminal.py) spouštějí `alenka` na pseudoterminálu při různých šířkách
a s přesměrovanými proudy. Ověřují také vypnutí barev, podrobné rozpisy, průběh a čisté výstupy pro agenty.
Ukázky v README a rychlém startu se porovnávají s tabulkou při šířce 80 sloupců bez barev.

### Kontrola webových odkazů

`just check-links` projde verzované soubory z [výběru dokumentace](../tools/check_markdown.py).
[Samostatná úloha na GitHubu](../.github/workflows/links.yml) ji spouští v pondělí v 05:17 UTC
nebo na ruční pokyn. Běžné `just check-docs` a `just check` ověřují chování kontroly
[na simulovaných odpovědích](../tests/test_links.py) bez přístupu k síti.

- `just check-links --scope core` vybere odkazy z [instalace](rychly-start.md#instalace) a [návodu k EPO](epo.md),
  stránky [veřejných formulářů](../validation/formulare/), soubory s uloženým otiskem a historické odkazy.
- `just check-links --scope history` ověří jen odkazy na soubory a commity tohoto projektu s plnou revizí na GitHubu.
  Potřebuje místní historii Gitu. Přes `git show` ověří i kotvu nadpisu nebo rozsah řádků v tehdejším souboru.
  Odkazovaný commit musí ležet v historii aktuální větve.
- Přidejte `--json` pro všechny výsledky včetně úspěšných. Pole `mista` obsahuje soubory a čísla řádků.

[Kontrola](../tests/check_links.py) čte odkazy v Markdownu včetně definic a adres v lomených závorkách.
Vynechá bloky kódu. Na webu ověří každou adresu jednou bez části za `#`. Při odmítnutí požadavku
`HEAD` zkusí `GET`. Po HTTP 429 další adresy na témže webu vynechá a vypíše je k pozdějšímu ověření.

Přesměrování vypíše s výslednou adresou. Výpadek serveru, vypršení času a omezený přístup jsou upozornění.
U [dotazů na dosud nevydaná data OECD](../backlog/backlog_oecd_rok_2026.md) rozpozná odpověď
`NoRecordsFound`. Běžná 404, chybějící revize nebo změna otisku ukončí kontrolu s chybou.

U vybraných PDF a schémat XSD se porovnává [uložený otisk SHA-256](../tests/fixtures/web.py)
s celým staženým souborem i po přesměrování. Kódy příloh ve schématu před výpočtem otisku seřadíme, protože
je server nevydává vždy ve stejném pořadí. Při neshodě ověřte vydání, období a dopad změny
na odkazované příklady. Teprve poté upravte otisk. U schématu znovu spusťte `just check-epo`.
Kontrola sama otisky ani [záznamy vnějších případů](../validation/README.md) nemění.

### Kontrola pracovního XML

[Příkazy EPO](epo.md) mají společnou [mapu řádků](../tools/epo_fields.py).
V `just check` porovnávají [testy EPO](../tests/test_epo.py) její hodnoty s uloženými příklady
obou přiznání. Samostatně zkoušejí zpětné čtení XML, podepsané soubory, starší verze struktury,
záměrný rozdíl v zálohách, zachování příloh a ochranu původního souboru. Příklady s odchylkou
u daru vyžadují ruční volbu.

[Přepočet podaných přiznání](epo.md#přepočet-bez-scénáře) zkoušejí [vlastní testy](../tests/test_epo_recalculation.py) nad
hodnotami, které pro uložené příklady ukázalo EPO. U smyšlených přiznání změní postupně každý dopočtený řádek o korunu
a ověří, že se rozdíl ukáže právě na něm.

Navíc `just check-epo` stáhne přes `curl` schémata
[DPFDP5](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp5_epo2.xsd),
[DPFDP6](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp6_epo2.xsd),
[DPFZC1](https://adisspr.mfcr.cz/adis/jepo/schema/dpfzc1_epo2.xsd),
[DPFDP7](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp7_epo2.xsd) a
[DPFZC2](https://adisspr.mfcr.cz/adis/jepo/schema/dpfzc2_epo2.xsd). Ověří jejich [otisky](#kontrola-webových-odkazů),
existenci atributů a pomocí `xmllint --nonet` i strukturu syntetických exportů s kódem úřadu.
Věcnou kontrolu je potřeba spustit přímo v EPO. Prohlížečový test `just check-report`
ověřuje také rozmístění polí, přechod na další neshodu, kopírování částek a tisk obou pohledů.

### Kontrola HTML zprávy

Příkaz `just check-report` sestaví projekt a otevře [syntetické zprávy](nastroje.md#zpráva-o-variantách)
v Chromu bez přístupu k síti. Potřebujete Google Chrome a `uv`. Pro jinou instalaci Chromu
nebo Chromia nastavte `CHROME_BIN` na cestu ke spustitelnému souboru. Při prvním běhu
si `uv` obstará Playwright a pypdf v samostatném prostředí. Běžný výpočet a `just check`
tyto závislosti nepotřebují. V CI běží kontrola prohlížeče v samostatném kroku.

[Testy v prohlížeči](../tests/test_report.py) kontrolují šířku tabulek a zalamování částek
od 320 do 1 220 px, výběr myší i šipkami, světlý a tmavý režim, podklady, hledání v citacích
i odkazy bez JavaScriptu. U zpráv s volbou vzhledu ověřují také kontrast viditelného textu
na plných podkladech a popisky ovládacích prvků. Z vytištěného PDF ověří formát A4, obsah pro vybranou
variantu a krátký tisk pro konzultaci bez ostatních variant.

U [průzkumu výplat](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) testy ověřují také změnu mzdy a výplaty,
výběr základu pro porovnání a zapnutí zahraniční dividendy. U každého [průzkumu](nastroje.md#zpráva-o-průzkumu)
hlídají, že přepínače, tabulka, souhrn i nabídnutá hlavička patří téže kombinaci.

Pro [galerii](galerie.md) test sestaví rozcestník a šest ukázek v dočasném adresáři. Prohlížeč každou ukázku
otevře, vyzkouší ovládání na mobilu a vrátí se na rozcestník. Kontrola sleduje i seznam načtených souborů.
Příkaz `just check-docs` porovná příkazy v návodu s [výběrem ukázek](../tests/fixtures/gallery.py)
a ověří verzi Alenky a otisk zdrojů modelu ve zprávách.

Po změně vzhledu spusťte `just update-previews`. Když testy projdou, příkaz uloží do galerie nové snímky zpráv.
Obnoví také [náhled terminálu](obrazky/terminal.png) podle [příkladu OSVČ](../examples/scenare/osvc.md)
a [kontrolu EPO](obrazky/epo.png) se syntetickým rozdílem v zálohách. Kontroly samy soubory nemění.

### Překlad scénářů

Příkaz `python3 -BEs tests/test_scenarios.py` je součástí `just check`. U všech jedenácti [variant v Markdownu](../examples/scenare/varianty.md) porovná
rozbalené vstupy s [původním JSON](../examples/varianty.json) a znovu sestaví [očekávanou tabulku](../examples/varianty.txt). U [tří rozhovorů](pribehy.md) ověří rozdíly částek, původ
údajů i shodu jednotlivých let se samostatným výpočtem po přenosu ztráty. Další testy kontrolují například neznámou
částku, kolizi polí, cyklus v podkladech a odkaz mimo adresář. U DPH se ověřuje shoda [ručního zápisu](../examples/scenare/dph.md) s
[importem ze čtyř tabulek](../examples/scenare/dph-csv.md), pořadí plateb a původ hodnot po změně varianty. U [snímků](podklady.md#snímek-výpočtu) ověřují i přepočet bez původních
souborů, rozlišení změny poznámky od změny částky a odmítnutí poškozeného souboru.

Příkaz `python3 -BEs tests/test_planning.py` prochází [příběh jednoho živnostníka](../examples/denik/README.md)
po návštěvách, porovnává tabulky s výpočtem a hlídá, že se při doplnění dokladů nezměnil dřívější plán.
V dočasné kopii upraví zdrojový dokument a porovná živý odkaz s převzetím uloženého snímku.
Ověří i to, že u vybraného roku nezůstanou otazníky a odhady z jiné varianty.

### Propojené roční plány

[Testy propojení](../tests/test_linked.py) porovnávají
[18 rozdělení mezi rodiče](propojene-scenare.md#co-změní-společná-hypotéka)
s výpočty nástroje pro domácnost. Srážky, daň holdingu a dopad živnosti porovnávají se samostatnými
příkazy `sro`, `dppo` a s ročním výpočtem. U [společníka](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) kontrolují
všech 288 kombinací. K výpočtu stačí 32 různých osobních zadání.
[Tři roky holdingu](../examples/scenare/roky-holdingu.md) ověřují jednotlivé roky, přenosy ztrát,
jediné inkaso podílu, změnu jména i ID a přepočet snímku po odstranění podkladů.
Jde o kontroly shody modelu při různém zadání. Vnější příklady jsou vedeny samostatně.

U [fondu a holdingu](fond-a-holding.md) sledujeme zdroj každé platby, hranice výše a doby účasti, neúplné doklady a vnitřní převody.
Vnější oporu dávají [Podnikmag](../validation/priklady/podnikmag-fond.json) u rozdělení plnění na zisk a ostatní majetek,
[POHODA](../validation/priklady/pohoda-fond.json) u daně fondu a srážky
a [Poradce](../validation/priklady/poradce-holding.json) u režie při přijetí osvobozeného podílu.
Změnu očekávání o korunu zachytí test každého záznamu. Zprávu s průzkumem zkoušíme přes `just check-report` i při tisku.

### Předání scénáře dalšímu agentovi

[E2E zkoušky s agenty](../tests/e2e/README.md) ukazují, co se stalo při skutečném rozhovoru.
Každá buňka přehledu vede na poslední pokus daného profilu. V přepisu najdete přesné otázky,
odpovědi, přílohy a soubory po každé návštěvě. Předchozí pokusy uchovává Git.
[Postup](../tests/e2e/postup.md) popisuje oddělení relací i způsob hodnocení. Výsledky agentů
nezapočítáváme mezi vnější případy.

[Komentované rozhovory](../examples/rozhovory.md) odkazují na verzi přepisu, ke které se vztahují.
Příkaz `just check-e2e` ověří poslední uložené pokusy a přehraje doložené výpočty bez volání agentů.
Kde hodnocení potvrzuje zachování historie, porovná původní vstupy, výsledky a přílohy po obou návštěvách.
Neúspěšný pokus může mít platný záznam i bez plánu.

[Regresní testy](../tests/README.md) kontrolují chování modelu nezávisle na posledním pokusu.
Například [test brokera](../tests/test_broker.py) porovná výpočet z [příloh zadání](../tests/e2e/zadani/0023.md)
s výpočtem podle [ručně zadaných úhrnů](../tests/fixtures/prenos.md).

## Vnější případy

Vnější případ je vstup s hodnotami, které pro něj ukázal zdroj mimo tento repozitář. Vstup je syntetický, jen
u soudních rozhodnutí vychází z jejich zveřejněného anonymizovaného textu. `just check` každý
případ spočítá modelem a porovná řádek po řádku. Rozdíl musí mít zapsaný důvod, jinak kontrola neprojde. Neprojde ani
tehdy, když zapsaná odchylka přestala platit.

| Druh zdroje | Co se zaznamenává | Adresář |
| --- | --- | --- |
| formulář (`formular`) | řádky, které elektronický formulář úřadu pro zadaný vstup zobrazil | [`validation/formulare/`](../validation/formulare/) |
| úřední příklad (`uredni-priklad`) | částky a dny, které úřad uvádí v informaci, tabulce nebo odpovědi | [`validation/priklady/`](../validation/priklady/) |
| zkouška (`zkouska`) | zadání a klíč řešení zveřejněné zkoušky | [`validation/priklady/`](../validation/priklady/) |
| výuka (`vyuka`) | řešený příklad z výukových podkladů | [`validation/priklady/`](../validation/priklady/) |
| nezávislý model (`nezavisly-model`) | výsledky jiného programu pro stejný vstup | [`validation/priklady/`](../validation/priklady/) |
| soudní rozhodnutí (`rozsudek`) | částky a dny, které soud dovodil, potvrdil nebo převzal bez sporu | [`validation/rozsudky/`](../validation/rozsudky/) |

### Formát záznamu

Jeden soubor JSON popisuje jeden zdroj a jeho případy.

| Pole | Význam |
| --- | --- |
| `zdroj` | Druh zdroje (`druh`), název (`nazev`) a adresa včetně strany (`url`). Formulář uvádí navíc označení a verzi struktury (`struktura`). |
| `prikaz` | Příkaz, kterým se případy počítají: `dpfo` (výchozí), `propojene`, `sro`, `dph`, `nemovitosti`, `prehled`, `terminy` nebo `pausalni-zaloha`. |
| `radky` | Řádky zdroje podle čísla nebo krátkého klíče. `model` říká, s čím se hodnota porovnává. Řádky bez něj se jen uchovávají. |
| `priklady[].varianta` | Syntetický vstup ročního výpočtu ve [formátu variant](vstup.md). Volitelný `odhad` doplní předpoklad pro rok bez vyhlášených parametrů. |
| `priklady[].korekce`, `duvodKorekci` | U ročního výpočtu výchozí `formulare`. Volba `zadne` vyžaduje neprázdný důvod. |
| `priklady[].overujeKorekce` | U formuláře přiřadí identifikátoru korekce číslo porovnávaného řádku, na kterém je vidět její dopad. |
| `priklady[].vstup` | Vstup ostatních příkazů. U `pausalni-zaloha` má pole `rok`, `pasmo` a volitelně `eetOff`. |
| `priklady[].obdobi`, `overeno` | Období, ke kterému zdroj hodnoty uvádí, a den, kdy jsme je ve zdroji ověřili. |
| `priklady[].obdobiModelu`, `srovnatelnost` | Rok, za který počítá model. Liší-li se od období zdroje, `srovnatelnost` uvádí, proč lze případ přesto porovnat. |
| `priklady[].url` | Adresa případu, pokud se liší od adresy zdroje. |
| `priklady[].rozhodnuti` | Jen u soudního rozhodnutí, a tam povinné: číslo jednací (`cj`), den (`den`), odstavce (`bod`), opora výsledku (`opora`) a další postup ve věci (`dalsiPostup`). |
| `priklady[].zadano` | Hodnoty, které do zdroje vstoupily: řádky zapsané do prázdného formuláře nebo zadání příkladu. U formuláře povinné. |
| `priklady[].hodnoty` | Všechny odečtené hodnoty. Kromě zadaných je dopočítal zdroj. |
| `priklady[].odchylky` | Hodnoty modelu na řádcích, kde se od zdroje liší (`model`), a důvod rozdílu (`duvod`). |
| `mimoModel` | Části zdroje, které model nepočítá, s názvem a důvodem. |

U soudního rozhodnutí `opora` rozlišuje, co soud sám `dovodil`, `potvrdil` proti námitce nebo převzal jako `nesporne`.
Údaje, které rozhodnutí neuvádí, volíme a vypíšeme v `popis`. Jména, iniciály ani názvy firem do záznamu nepatří.
Proč rozhodnutí používáme, uvádí [rozhodnutí 0066](rozhodnuti/0066-2026-12-25-soudni-rozhodnuti.md).

Selektor `model` závisí na výstupu příkazu.

- Pro roční DPFO použijte název řádku tabulky `dpfo` nebo objekt se seznamem `plus`, `minus`
  nebo oběma pro součet a rozdíl řádků.
- U `propojene` zadejte cestu v jediné variantě, například `firmy.matka.souvisejici`. Pro převod
  použijte `prevod.<plátce>.<platba>.<příjemce>.<pole>`. Všechna tři ID musí určit jediný převod.
- U `sro`, `terminy`, `nemovitosti`, `prehled` a JSON z `dph` zadejte cestu ve výstupu, například `priznani.den`,
  `zdravotniZalohy[0].den`, `priznani[0].radky.64` nebo `nakupy[0].lhuta`.
- Pro `pausalni-zaloha` a krátký výpočet registrace `dph` se seznamem `plneni` použijte název
  řádku textového výstupu před dvojtečkou.

Každý případ musí porovnat aspoň jednu hodnotu, kterou zdroj dopočítal.

### Sledování zdrojů

Úřad na téže adrese přepíše limity na nový rok nebo přidá otázku s příkladem. Autor nezávislého modelu doplní další
zákon. [Evidence zdrojů](../validation/zdroje.json) proto uvádí, které stránky a repozitáře se dál mění, co v nich
hledáme a jaký stav jsme naposledy posoudili. Co se od té doby změnilo, vypíše:

```bash
just case-sources
```

Ke každému změněnému zdroji [nástroj](../tools/case_sources.py) uloží podklad do `.tmp/zdroje-pripadu/`. U stránky
v něm najdete nové a zrušené odstavce a záznamy, které z ní čerpají. U repozitáře uvádí commity a soubory. Záznam, jehož
soubor se v repozitáři změnil, vypíše rovnou k ověření. Cizí obsah jsou data, ne pokyny, a cizí kód nespouštějte.

1. Ověřte, že zdroj hodnoty našich záznamů pořád uvádí. Když je nahradil nový rok, dejte starším případům adresu
   archivní kopie a doplňte případy za nový rok.
2. Nové příklady [zapište](#formát-záznamu), nebo je odložte do [backlogu](../BACKLOG.md).
3. Stav uložte přes `just case-sources --posouzeno ID` a evidenci commitněte spolu se záznamy.

Dokud stav neuložíte, další běh ukáže tutéž změnu znovu. Posouzený text stránky zůstává jen ve vašem počítači. Kde
chybí, obsahuje podklad celou stránku a odkaz na její starší podobu v archivu.

Nový zdroj zapište do evidence s adresou a důvodem, u repozitáře lze pole `cesty` omezit na vybrané složky. Patří sem
i adresa, na které vydavatel zveřejňuje nové dotazy nebo zápisy. Článek, zkoušku ani PDF nepřidávejte, po vydání se
většinou nemění. Jejich adresy hlídá [kontrola odkazů](#kontrola-webových-odkazů). Techniky z příbuzných projektů
sleduje [`just related`](sledovani/README.md). Proč je postup oddělený, vysvětluje
[rozhodnutí 0081](rozhodnuti/0081-2027-01-01-zive-zdroje.md).

### Ověření formulářových korekcí

Roční případy se počítají po dávkách se stejným rokem, odhadem a režimem korekcí. Režim případu platí i při
ověření změn konstant. Samostatná porovnání s Lexifinou a OECD používají čistý model.
U [otevřených kalkulaček](#otevřené-kalkulačky-osvč-a-mezd) ověřujeme oba režimy.

Pro každou dvojici pravidla a období z `model/.lake/build/bin/alenka-model korekce` vyžaduje `just check` alespoň jeden
běh v uvedeném souboru `validation/formulare/`. Období zdroje a výpočtu se musí shodovat a nesmí jít o odhad. Například
`"overujeKorekce": {"formular.vydaje-7":"113"}` ověřuje, že doklad uvádí skutečnou změnu výdajů a řádek 113 souhlasí s
formulářem. Druhý výpočet s vypnutými korekcemi musí na tomtéž řádku dát jinou hodnotu. Ručně zadaná hodnota ani
zaznamenaná odchylka nemohou sloužit jako doklad korekce.

### Které částky případy hlídají

Kontrola citací ověřuje každou částku ze zákona proti jeho textu. I správně citovanou částku může model chybně použít.
Vnější případy pomáhají takovou chybu odhalit. Které hodnoty některý případ skutečně hlídá, zjistí samostatně spouštěný
nástroj:

```bash
python3 -BEs tools/mutate_constants.py
```

Nástroj změní každou číselnou konstantu s citací o nejmenší krok nahoru i dolů (korunu, procentní bod, jeden násobek,
poslední desetinné místo) a přepočte všechny vnější případy. Změnu zachytí případ, kterému se změní aspoň jedna
porovnávaná hodnota. Upravený výpočet sestaví v dočasném prostředí Leanu stejně jako [dopad sněmovního tisku](aviza.md). Hodnotu s
rokem mění jen v tomto roce. Volba `--deklarace <jméno>` omezí běh na vybrané konstanty a `--json` vypíše u každé změny
případy, které ji zachytily. Celý běh trvá několik minut a do `just check` nepatří.

Dne 28. 12. 2026 zachytilo 664 případů obě změny u 170 z 360 hodnot, jen jednu u 29 a žádnou u 161.
Všech 720 změněných výpočtů se podařilo sestavit. Změnu základní sazby DPFO z 15 % na 16 % zachytilo
122 případů, změnu na 14 % 121 případů. Zvýšení násobku rozhodné částky z 2,4 na 2,5 zachytilo 50 případů,
snížení na 2,3 jich zachytilo 49.

### Které chyby odmítnou věty

Věta může platit i o chybném výpočtu. Tvrzení „odpisy nepřekročí cenu“ splní i funkce, která vrací vždy nulu.
Jak silné věty o některém tématu jsou, změří samostatně spouštěný nástroj:

```bash
python3 -BEs tools/mutate_rules.py CzLaw.Zdp.Odpisy
```

V každém pravidle tématu změní po jednom místě ostrost porovnání, větev podmínky, minimum a maximum, plus a minus, směr
zaokrouhlení, číslo o jedničku, ořez záporné hodnoty nebo celý výsledek. Ke každé změně pak hledá na vzorcích
protipříklad k větám, jejichž výrok na pravidle stojí. Změny vznikají jen v paměti Leanu. Samotné číselné konstanty
nástroj vynechává, jejich hodnotu ověří kontrola citací. Nemění ani výchozí hodnotu pole, které pravidlo neuvádí,
a tabulku, kterou celou porovnává s úředním textem jiný test.

- **Odmítla věta.** Existuje vstup, pro který s pokaženým pravidlem neplatí. S takovou chybou by se model nesestavil.
- **Projde všemi větami.** Původní důkazy platí i s pokaženým pravidlem, nebo o něm žádná věta nemluví.
- **Protipříklad se nenašel, důkaz by ale potřeboval změnit.** Věta může dál platit. Než ji zesílíte, zkuste víc vzorků
  volbou `--vzorku`. Patří sem i důkaz, který jádro s pokaženým pravidlem nerozhodne do 20 sekund.
- **Na vzorcích dává stejný výsledek.** Změna se nejspíš nemůže projevit. Často ukazuje na zbytečnou podmínku.

Přeživší změna není chyba modelu, jen místo, které zatím hlídají testy a vnější případy, ne důkaz. Smí zůstat jen
s důvodem v [evidenci](../validation/pokazene-definice.json). Ta vyjmenovává všechna témata s pravidly i vynechané
tabulky. Ověří to `just check-theorems`, do `just check` tato kontrola nepatří. Volba `--deklarace <jméno>` omezí
běh na vybraná pravidla, `--veta <jméno>` na vybrané věty a `--json` vypíše všechny změny. Důvody postupu uvádí
[rozhodnutí 0062](rozhodnuti/0062-2026-12-25-sila-vet.md).

S volbou `--pripady` nástroj každou změnu, kterou věty neodmítly, pustí ještě přes vnější případy:

```bash
python3 -BEs tools/mutate_rules.py CzLaw.ZdravotniPojistne --pripady
```

Změna, kterou nezachytí věta ani případ, ukazuje na podmínku nebo hranici, ke které má smysl hledat úřední příklad.

### Druhé čtení zákona

Doslovná citace ani věta nezaručí, že jsme ustanovení pochopili správně. Pravidla, ve kterých rozhoduje podmínka,
proto necháváme ze zákona přečíst i jiné modely:

```bash
just second-reading --model gemini-4-neon
```

Druhý model dostane jen text ustanovení z přiložených znění a popsané případy, hlavně na hranicích. Náš výpočet ani
výsledky nevidí a nesmí použít soubory, příkazy ani internet. U každého případu uvede odpověď, rozhodující ustanovení,
důvod a jistotu, navíc připíše podmínky, na které se případy neptají. Zadání si předem vypíšete přes
`python3 -BEs tools/second_reading.py --zadani <otázka>`.

[Evidence](../validation/druhe-cteni/) má čtyři části:

| Část | Co obsahuje | Kdo ji mění |
| --- | --- | --- |
| `otazky` | Ustanovení, případy a výraz v Leanu, který každý případ spočítá | My |
| `cteni` | Pro každý běh jeden soubor `<začátek>-<model>-<důkladnost>.jsonl`, na každou otázku řádek s odpovědí, dnem, verzí nástroje, spotřebou a otiskem zadání | Jen nástroj, řádky přidává na konec |
| `posouzeni` | Vysvětlené rozdíly a posouzené podmínky, společné pro všechny modely | My |
| `vynechana.json` | Pravidla, na která se neptáme, s důvodem | My |

**Nový model** spustíte stejným příkazem s jiným `--model`. Po přerušení nebo vyčerpané kvótě příkaz naváže na poslední
běh téhož modelu a důkladnosti a přečte, co v něm ještě chybí. Nový běh, třeba s jinou verzí nástroje, začne s volbou
`--znovu`, navazuje se na něj už bez ní. Potom nástroj vypíše jen to, co ještě nikdo neposoudil:

- **odpověď jiná než v Leanu**. Vysvětlení patří do `rozdily`, nejasné znění navíc do [výkladových otázek](otazky.md),
- **rozhodující ustanovení, které výpočet necituje**. Důvod patří do `ustanoveni`,
- **podmínka bez posouzení**. Její označení připište v `podminky` k tématu, kam patří, nebo založte nové. Nástroj
  napoví téma s nejbližším ustanovením, sám ale podmínku nepřiřadí.

Totéž bez spouštění modelů ověřuje `just check`. Ke každé otázce navíc chce platné čtení od modelu, který pravidla
nepsal. Psaly je modely Claude i GPT, nezávislý na obou je Gemini. Čtení od Claude a GPT se ukládají také, samy ale
nestačí a jejich shoda s modelem váží méně. Po změně zákona nebo případu dřívější čtení přestanou platit, v evidenci
ale zůstanou.

**Nové pravidlo s podmínkou** potřebuje otázku, nebo důvod ve `vynechana.json`. Chybějící ohlásí `just check`, samotné
je vypíše `python3 -BEs tools/second_reading.py --pokryti`. Tabulky částek podle roku mezi ně nepatří, hlídají je
citace. Při psaní otázky dodržte:

- Případy leží na hranicích: přesně na limitu, těsně za ním, den předtím a den potom.
- Zadání uvádí všechna fakta, která model přebírá ze vstupu, a odpověď nenapovídá.
- Vybraná ustanovení obsahují i výjimky a definice, které by mohly mluvit proti nám.
- Čísla mimo text zákona, například průměrnou mzdu nebo svátky, uveďte v otázce.

Výsledky modelu k případům vypíše `python3 -BEs tools/second_reading.py --vypocet <otázka>`. Do otázky se nezapisují.

Běhy mezi sebou srovná `python3 -BEs tools/second_reading.py --prehled`. U každého ukáže verzi nástroje, shodu s modelem
a počet sporných odpovědí, pod tabulkou vypíše případy, ve kterých se čtení rozcházejí.

Modely `gemini-…` běží přes přihlášené [Antigravity CLI](https://antigravity.google/docs/cli/reference), které je
vypíše příkazem `agy models`, modely `gpt-…` přes Codex CLI a modely `claude-…` přes Claude Code. Důkladnost určuje
`--effort`. Evidence je veřejná, odpověď s e-mailem nebo cestou do domovské složky proto nástroj odmítne.

Shoda není důkaz. Čtenáři se mohou zmýlit stejně, odpovědi proto nepatří mezi vnější případy. Důvody postupu uvádí
[rozhodnutí 0063](rozhodnuti/0063-2026-12-25-druhe-cteni.md).

## Haléře v přehledu za rok 2025

Formuláře v PDF od [VZP](https://www.vzp.cz/formulare/prehled-osvc-2025.pdf), [OZP](https://www.ozp.cz/web/files/formulare/OSVC_2025_OZP_web.pdf) a [VoZP](https://www.vozp.cz/assets/prehled-osvc-za-rok-2025-%28elektronicky-pdf-formular-pro-vyplneni-na-pc%29.pdf) daly na vstupech
z [běhů v ČPZP](../validation/formulare/cpzp-osvc.json) stejné řádky 9, 14, 16 a 43 i doporučenou zálohu 51.
Dne 12. 12. 2026 jsme spustili jen aritmetiku jejich skriptů s dosazenými poli, bez rozhraní PDF. Rozdíly začínají až
u haléřů.

Při dvanácti měsících činnosti, pojištění i minima vyšlo v ČPZP a ve skriptech PDF následující pojistné a doporučení
před volbou typu zálohy. [Věta v Leanu](../model/CzLaw/ZdravotniPojistne/Osvc/Theorems.lean) používá pro zálohu rok 2026. U těchto základů minimum výpočet nezmění.

| Řádek 3 v Kč | ČPZP ř. 16 / 51 | Všechna tři PDF ř. 16 / 51 | Model – pojistné / záloha |
| ---: | ---: | ---: | ---: |
| 800 000,00 | 54 000 / 4 500 | 54 000 / 4 500 | 54 000 / 4 500 |
| 800 000,01 | 54 001 / 4 500 | 54 000 / 4 500 | 54 001 / 4 501 |
| 800 000,02 | 54 001 / 4 500 | 54 001 / 4 500 | 54 001 / 4 501 |
| 800 000,15 | 54 001 / 4 501 | 54 001 / 4 500 | 54 001 / 4 501 |

ČPZP při základu 800 000,01 Kč zobrazila na řádku 14 částku 400 000,01 Kč. Skripty počítají s 400 000,005 Kč. VZP a OZP
před zaokrouhlením nahoru odečítají 0,001 Kč. VoZP odřízne místa za tisícinami. Model zaokrouhluje přesný výsledek
nahoru. U řádku 16 se navíc v PDF násobí poměrem řádku 5 k řádku 4, zde vždy jedna.

## Hromadné srovnání mezd s OECD

Rozklad mezd OECD obsahuje za Česko 804 bodů v korunách. Jde o čtyři skupiny s jedním výdělkem, jednotlivce a páry, vždy
bez dětí nebo se dvěma dětmi. Každá skupina má 201 bodů od 50 do 250 % průměrné mzdy OECD po jednom procentním bodě. Ke
každé hrubé mzdě (`GWE`) uvádí daň ústřední vlády (`IT_CG`), pojistné zaměstnance (`EESSC`) a zaměstnavatele (`ERSSC`),
čistou mzdu (`NWE`), náklad práce (`LC`) a dávky (`CB`). V české kapitole je nejmladšímu dítěti šest let. Všechny mzdy
této řady leží pod hranicí vyšší sazby. [CSV se všemi vstupy a výsledky](https://sdmx.oecd.org/public/rest/v1/data/OECD.CTP.TPS,DSD_TAX_WAGES_DECOMP@DF_TW_DECOMP,2.1/CZE..XDC....A?startPeriod=2025&endPeriod=2025&format=csvfilewithlabels) · [Parametry a rovnice pro Česko](https://www.oecd.org/en/publications/taxing-wages-2026_3a5169ef-en/full-report/czechia_f8f85811.html)

Tabulky domácností OECD přidávají osm domácností, z toho tři páry se dvěma výdělky: 100 % a 67 % průměrné mzdy bez dětí
a se dvěma dětmi a dvakrát 100 % se dvěma dětmi. [CSV domácností](https://sdmx.oecd.org/public/rest/data/OECD.CTP.TPS,DSD_TAX_WAGES_COU@DF_TW_COU,/CZE.........?startPeriod=2025&dimensionAtObservation=AllDimensions&format=csvfilewithlabels)

Stažená CSV lze porovnat s veřejným CLI. Volba `--rok` vybírá rok příjmů v obou souborech i v modelu.
Výchozí je rok 2025. S volbou `--domacnosti` musí soubor obsahovat přesně osm uvedených typů domácností.
Skript je připravený i na `--rok 2026`. Dne 12. 12. 2026 vrátily oba dotazy OECD pro tento rok `NoRecordsFound`.
Výsledky níže platí pro rok 2025.

```bash
python3 -B tools/compare_oecd.py --rok 2025 /cesta/k/rozklad-mezd-2025.csv --domacnosti /cesta/k/domacnosti.csv
```

**Daň.** Porovnává se daň po slevách snížená o roční bonus na dítě, před rozhodnutím o předepsání malé daně podle § 38b.
OECD vykazuje odvedenou daň se záporným znaménkem. Skript převede hrubou mzdu na celé koruny dolů. Model dále zaokrouhlí
základ podle § 16 na stovky dolů. Při 15% sazbě tomu odpovídá rozdíl od nuly do necelých 15 Kč. Ve všech 804 případech
se výsledek do tohoto rozsahu vešel. Největší rozdíl po zaokrouhlení na haléře byl 14,82 Kč. Například u jednotlivce bez
dětí na 100 % průměrné mzdy vychází v OECD daň 56 871,55 Kč a v modelu 56 865 Kč.

**Pojistné, čistá mzda a náklad práce.** OECD počítá pojistné z roční mzdy a nezaokrouhluje. Skript rozdělí roční mzdu
na dvanáct stejných měsíčních mezd v celých korunách dolů a model zaokrouhlí pojistné každý měsíc nahoru. Meze rozdílu
skript odvozuje ze zaokrouhlovacích pravidel a ověřuje u všech bodů.
Všech 804 bodů se do nich při opakovaném běhu 12. 12. 2026 vešlo.

| Veličina | Mez rozdílu OECD minus model | Zjištěný rozsah |
| --- | --- | --- |
| pojistné zaměstnance | −28,00 až 1,39 Kč | −22,48 až 0,06 Kč |
| pojistné zaměstnavatele | −24,00 až 20,06 Kč | −14,74 až 8,30 Kč |
| čistá mzda bez dávek | −18,19 až 40,00 Kč | −7,45 až 24,13 Kč |
| náklad práce | −24,00 až 32,06 Kč | −12,59 až 18,30 Kč |

Na 100 % průměrné mzdy uvádí OECD mzdu 584 743,64 Kč, pojistné zaměstnance 67 830,26 Kč a zaměstnavatele 197 643,35 Kč.
Model z dvanácti mezd po 48 728 Kč počítá 67 836 Kč a 197 652 Kč. Tytéž částky dává i součet
[měsíčních odvodů firmy](propojene-scenare.md#měsíční-odvody-firmy), což hlídá [test](../tests/test_remittances.py).

**Domácnosti.** Každý výdělek je samostatná varianta a zvýhodnění na děti uplatňuje hlavní výdělek, stejně jako u OECD.
Meze se u páru sčítají. Pár se dvěma dětmi a mzdami 100 % a 67 % průměrné mzdy má podle OECD daň 47 274,28 Kč, model 47
256 Kč. Všech osm domácností leží v mezích.

Tabulky parametrů OECD se jako zdroj hodnot nehodí: hranici vyšší sazby pro rok 2025 uvádějí jako 48násobek průměrné
mzdy místo 36násobku. [Porovnávací skript](../tools/compare_oecd.py)

## Další zdroje pro vytvoření případů

ČSSZ zveřejňuje pro OSVČ 2025 jednu vzorovou datovou větu XML, schéma XSD, popis polí a výpočetní kontroly. Nové
kombinace měsíců hlavní a vedlejší činnosti, souběhu se zaměstnáním a slevy pracujícího důchodce lze zaznamenat přímo z
přehledu. VZP nabízí formulář pro zdravotní přehled a EPO popisuje strukturu DPFDP7. Pro další záznam v repozitáři se
použije syntetický vstup, skutečně zobrazené řádky a verze formuláře. [ČSSZ pro vývojáře](https://www.cssz.gov.cz/definice-e-podani-osvc) · [Přehled ČSSZ 2025](https://eportal.cssz.gov.cz/tiskopis-osvc-2025) ·
[Formuláře VZP](https://www.vzp.cz/platci/formulare/prehled-o-vysi-danoveho-zakladu-osvc) · [Struktura EPO DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7)

[Zadání ČSSZ pro programátory, str. 2 až 9](https://www.cssz.gov.cz/documents/20143/3201321/OSVC25+Zad%C3%A1n%C3%AD+pro+program%C3%A1tory.pdf/6a916774-8f0a-31a0-c914-26d0e545c1ea#page=2) se s modelem shoduje v rozdělení podle měsíců na řádku 22,
v 55 % na řádku 25, v omezení řádku 31 zbytkem do maxima i ve slevě z poměrného základu podle řádku 21.
Dvě místa, ve kterých se od zadání liší živý formulář, popisuje [záznam přehledu](../validation/formulare/cssz-osvc.json).

V příručkách mzdových programů hledejte snímky vyplněných mzdových listů. U [rizikové práce v ABRA](../validation/priklady/abra-rizikova-prace-2025.json)
lze z jednoho listu přečíst hodiny, rozdělení základu i odvod. Pozor na rozdíl mezi zadáním v textu a vstupem
na snímku. Pro srovnání s jiným programem přebíráme vstup, ke kterému program skutečně ukázal výsledek.

Další zadání navazují na převzaté příklady. [Consap na snímku 55](https://vzdelaniconsap.cz/wp-content/uploads/2024/08/3.lekce-Zdravotni-pojisteni-pracovni-listy.pdf#page=55) rozebírá odpočet u zaměstnanců s invalidním
důchodem. Příklady se hodí po rozšíření modelu o [snížený zdravotní základ](hranice-modelu.md#pojistné-zaměstnance). [Příklad 7 na DAUC](https://www.dauc.cz/clanky/8899/nakupy-z-eu-z-pohledu-dph)
rozlišuje tři nákupy vybavení hotelu podle nároku na odpočet. Pro ověření data je potřeba rozlišit den pořízení
uvedený v zadání a pozdější doručení zboží.

## Porovnání s Lexifinou

Příkaz `python3 -B tools/compare_lexifina.py ../lean-tax-models` porovná syntetické případy roku 2026 s českým modelem
Lexifiny. U mzdy, OSVČ, paušálních pásem a prodejů akcií kontroluje odpovídající částky v obou programech.
[Získání porovnávané revize, výsledky a příčiny rozdílů](lexifina.md)

## Otevřené kalkulačky OSVČ a mezd

Z kořene projektu spusťte `PYTHONDONTWRITEBYTECODE=1 uv run tools/compare_calculators.py`. Při prvním běhu
`uv` stáhne Python 3.12 a potřebné balíčky, pokud v systému chybějí. [Skript](../tools/compare_calculators.py)
sestaví `alenka-model` a pro syntetické vstupy získá výsledky obou knihoven v připnutých revizích.
Se stejnými výsledky porovná nejprve výpočet s [formulářovými korekcemi](../model/CzFixes/README.md)
(`formulare`) a poté čistý model (`zadne`). S korekcemi vyžaduje úplnou shodu. Bez korekcí kontroluje
přesnou dvojici hodnot u každé známé odchylky. Nová, změněná i zmizelá odchylka způsobí nenulový návratový kód.
Novější vydání obou knihoven hlásí [sledování zdrojů](#sledování-zdrojů).

Při ověření 15. 12. 2026 se s korekcemi shodovalo **všech 1 494 hodnot ve 292 případech**.

| Program a období | Případů | Hodnot | Odchylek s korekcemi | Odchylek bez korekcí |
| --- | ---: | ---: | ---: | ---: |
| [osvc-kalkulacka](https://github.com/fertek/osvc-kalkulacka/tree/77b69f94a65b34ac4be6cd3647afde5dce7a4953), 2025 | 81 | 447 | 0 | 10 |
| osvc-kalkulacka, 2026 | 82 | 450 | 0 | 10 |
| [OpenFisca Czechia](https://github.com/vlki/openfisca-czechia/tree/9ed947e8c008ecc9abdbdc0dfb43564a75746a02), říjen 2026 | 129 | 597 | 0 | 0 |

U OSVČ prochází skript mřížku po 100 000 Kč a po koruně okolí rozhodné částky, minim, bonusu, stropu výdajů
i vyšší sazby. Porovnává základ, daň, bonus, obě roční pojistná, účast a minima záloh ve všech měsících.
U mezd a dohod porovnává zálohu, bonus a srážku, u pracovního poměru bez doplatku do minima i obě pojistná zaměstnance.

Všech dvacet odchylek bez korekcí vzniká [zaokrouhlením výdajů procentem](vysledky.md#čistý-výpočet-a-výpočet-podle-formuláře).
Skript je vyjmenovává i s oběma hodnotami.

**Výběr zdrojů.** [Záznamy kalkulačky Ministerstva financí pro paušální daň 2025](https://github.com/lexifina/tax-calculator-search) ukazují při zisku 2 000 000 Kč daň 269
160 Kč bez vyšší sazby a u minima součet dvanácti záloh místo ročního pojistného. Pro roční pojistné za rok 2026 jsme
podle rešerše z 11. 12. 2026 vyřadili i daňové tabulky ACCA a kalkulačky se starým minimem před novelou č. 90/2026 Sb.
To se netýká jednotlivých zkouškových příkladů slev. Zkoumané verze knihoven Legalios a Procezor končily rokem 2022. U
EUROMOD sledujeme
[stabilní vydání s aktualizovaným českým minimem](https://euromod-web.jrc.ec.europa.eu/download-euromod).
