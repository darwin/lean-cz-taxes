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
| DPFO a korekce | [Obě přiznání a korekce](#formuláře-za-rok-2020) | [Obě přiznání a korekce](#formuláře-za-rok-2021) | [Obě přiznání a korekce](#formuláře-za-rok-2022) | [Oba formuláře a korekce](#formuláře-za-rok-2023) | [Obě přiznání a tři korekce](#formuláře-za-rok-2024) | [EPO včetně příloh](../validation/formulare/dpfdp7-prilohy.json) | [Plné i zkrácené přiznání](#přiznání-fyzických-osob-za-rok-2026) | Korekce neověřené, [čekáme na EPO](../BACKLOG.md#sledovat) |
| Mzdy a dohody | [DPP](../validation/priklady/dpp-2020.json) | [DPČ](../validation/priklady/dpc-2021.json) | [DPP](../validation/priklady/dpp-2022.json) | [DPP](../validation/priklady/dpp-2023.json) a [DPČ](../validation/priklady/dpc-2023.json) | [Výpočty DPP a DPČ včetně rozdílů](../validation/priklady/finance-dohody-2024.json) | [Pojistné z DPP ve zkoušce KDP](../validation/priklady/kdp-zkousky-2025-jaro.json) | [Pracovní poměr a DPČ u jednoho plátce](#mzdy-a-dohody-u-jednoho-plátce) | [Hranice DPP a DPČ a zdravotní minimum](../validation/priklady/zpmv-platby-2027.json) |
| Důchodové pojistné OSVČ | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2020.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2021.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2022.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc-2023.json) a [meze](../validation/priklady/cssz-minima-2024.json) | [Minima a maximum](../validation/priklady/cssz-minima-2024.json) a [přehled ČSSZ](../validation/formulare/cssz-osvc-2024.json) | [Přehled ČSSZ](../validation/formulare/cssz-osvc.json) | Zálohy z oddílu F přehledu za 2025. Na roční přehled čekáme. | [Vybrané hodnoty ČSSZ](../validation/priklady/cssz-udaje-2027.json) |
| Zdravotní pojistné OSVČ | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2020.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2021.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2022.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2023.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc-2024.json) | [Přehled ČPZP](../validation/formulare/cpzp-osvc.json) | Zálohy z přehledu za 2025 | [Vybrané platby ZP MV](../validation/priklady/zpmv-platby-2027.json) |
| Paušální režim | Režim ještě neexistoval. | [Záloha](../validation/priklady/fs-pausalni-zalohy-2021.json) | [Záloha](../validation/priklady/fs-pausalni-zalohy-2022.json) | [Všechna pásma](../validation/priklady/fs-pausalni-zalohy-2023.json) | [Všechna pásma](../validation/priklady/fs-pausalni-zalohy-2024.json) | [Měsíční zálohy](../validation/priklady/fs-pausalni-zalohy.json) | Zálohy podle pásem | Zálohy podle pásem, přirážka čeká na ověření v EPO |
| [DPPO bez úprav základu](#přiznání-sro-a-výplata-podílu) | [II. oddíl EPO](../validation/formulare/dppdp8.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppdp9.json) | [II. oddíl EPO](../validation/formulare/dppd10.json) | Bez porovnání s přiznáním |
| DPH | [Tři sazby](../validation/formulare/dphdp3.json) a [identifikovaná osoba](../validation/priklady/pohoda-dph-sluzby-2020.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Tři sazby](../validation/formulare/dphdp3.json) | [Přechod do ledna](../validation/priklady/fs-dph-platcovstvi-2025.json) a [únorové EPO](../validation/formulare/dphdp3.json) | [Registrace](../validation/priklady/fs-dph-platcovstvi-2025.json) a [lhůta odpočtu](../validation/priklady/fs-dph-odpocet-2025.json) a [souhrnné hlášení](../validation/priklady/dauc-souhrnne-hlaseni-2025.json) | [Tuzemské doklady i služby přes hranice](#dph-z-dokladů) | Bez porovnání s přiznáním |
| Termíny v daném kalendářním roce | [Test zákonných lhůt](../tests/test_cli.py) | [Test zákonných lhůt](../tests/test_cli.py) | [Test zákonných lhůt](../tests/test_cli.py) | Lhůty za toto období jsou ověřené až v roce 2024. | [Oznámení a lednová záloha](../validation/priklady/fs-lhuty-tiskove-zpravy.json) | [Daňový kalendář](../validation/priklady/fs-danovy-kalendar.json) | Daňový kalendář | [Oznámení a lednová záloha](../validation/priklady/fs-lhuty-tiskove-zpravy.json), na [další termíny](../BACKLOG.md#sledovat) čekáme |

[Rok 2027](hranice-modelu.md#rok-2027) má například vlastní limity, některé nové slevy model vynechává.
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
| formulář | 24 | 155 | 1281 | 1112 | 37 | 4 |
| úřední příklad | 20 | 155 | 354 | 303 | 1 | 14 |
| zkouška | 5 | 17 | 66 | 64 | 1 | 8 |
| výuka | 18 | 54 | 245 | 231 | 19 | 6 |
| **celkem** | **67** | **381** | **1946** | **1710** | **58** | **32** |

Z 481 deklarací s oporou pravidla se varianty vnějších případů dotknou 371.
Z 165 druhů řádků tabulky porovnávají případy 108.

<details>
<summary>Jednotlivé zdroje a odkazy na záznamy</summary>

| Zdroj | Druh | Příkaz | Případů | Hodnot | Odchylek | Záznam |
| --- | --- | --- | ---: | ---: | ---: | --- |
| [ČPZP, přehled OSVČ za rok 2020 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2020/) | formulář | `dpfo` | 2 | 14 | 0 | [cpzp-osvc-2020.json](../validation/formulare/cpzp-osvc-2020.json) |
| [ČPZP, přehled OSVČ za rok 2021 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2021/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2021.json](../validation/formulare/cpzp-osvc-2021.json) |
| [ČPZP, přehled OSVČ za rok 2022 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2022/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2022.json](../validation/formulare/cpzp-osvc-2022.json) |
| [ČPZP, přehled OSVČ za rok 2023 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2023/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2023.json](../validation/formulare/cpzp-osvc-2023.json) |
| [ČPZP, přehled OSVČ za rok 2024 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2024/) | formulář | `dpfo` | 2 | 12 | 0 | [cpzp-osvc-2024.json](../validation/formulare/cpzp-osvc-2024.json) |
| [ČPZP, přehled OSVČ za rok 2025 pro neregistrované uživatele](https://portal.cpzp.cz/app/prehled-osvc-pro-neprihlasene/2025/) | formulář | `dpfo` | 8 | 33 | 0 | [cpzp-osvc.json](../validation/formulare/cpzp-osvc.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2020, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2020) | formulář | `dpfo` | 3 | 18 | 0 | [cssz-osvc-2020.json](../validation/formulare/cssz-osvc-2020.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2021, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2021) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2021.json](../validation/formulare/cssz-osvc-2021.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2022, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2022) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2022.json](../validation/formulare/cssz-osvc-2022.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2023, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2023) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2023.json](../validation/formulare/cssz-osvc-2023.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2024, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2024) | formulář | `dpfo` | 3 | 12 | 0 | [cssz-osvc-2024.json](../validation/formulare/cssz-osvc-2024.json) |
| [Přehled o příjmech a výdajích OSVČ za rok 2025, ePortál ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025) | formulář | `dpfo` | 13 | 51 | 0 | [cssz-osvc.json](../validation/formulare/cssz-osvc.json) |
| [Přiznání k dani z příjmů fyzických osob za rok 2020, přílohy č. 1 až 3, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP5) | formulář | `dpfo` | 5 | 46 | 4 | [dpfdp5-prilohy.json](../validation/formulare/dpfdp5-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob za roky 2021, 2022, 2023, přílohy č. 1 až 3, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP6) | formulář | `dpfo` | 10 | 76 | 0 | [dpfdp6-prilohy.json](../validation/formulare/dpfdp6-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob, elektronický formulář „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 1 | 9 | 1 | [dpfdp7-pausal.json](../validation/formulare/dpfdp7-pausal.json) |
| [Přiznání k dani z příjmů fyzických osob, přílohy č. 1 až 4, slevy a stránka Zálohy elektronického formuláře „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 52 | 583 | 13 | [dpfdp7-prilohy.json](../validation/formulare/dpfdp7-prilohy.json) |
| [Přiznání k dani z příjmů fyzických osob, elektronický formulář „Daň z příjmů fyzických osob - od roku 2024 včetně“ na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_DP7) | formulář | `dpfo` | 2 | 16 | 6 | [dpfdp7.json](../validation/formulare/dpfdp7.json) |
| [Přiznání k dani z příjmů fyzických osob za rok 2020, pouze příjmy ze závislé činnosti z tuzemska, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC1) | formulář | `dpfo` | 1 | 14 | 0 | [dpfzc1-2020.json](../validation/formulare/dpfzc1-2020.json) |
| [Přiznání k dani z příjmů fyzických osob za roky 2021, 2022, 2023, pouze příjmy ze závislé činnosti z tuzemska, MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC1) | formulář | `dpfo` | 3 | 33 | 0 | [dpfzc1.json](../validation/formulare/dpfzc1.json) |
| [Přiznání k dani z příjmů fyzických osob pro poplatníky mající pouze příjmy ze závislé činnosti ze zdrojů na území České republiky, elektronický formulář na portálu MOJE daně](https://adisspr.mfcr.cz/pmd/epo/novy/DPF_ZC2) | formulář | `dpfo` | 8 | 76 | 13 | [dpfzc2.json](../validation/formulare/dpfzc2.json) |
| [EPO, přiznání k dani z přidané hodnoty za roky 2020, 2021, 2022, 2023, 2024 a 2026, oddíl C](https://adisspr.mfcr.cz/pmd/epo/novy/DPH_DP3) | formulář | `dph` | 18 | 162 | 0 | [dphdp3.json](../validation/formulare/dphdp3.json) |
| [EPO, daň z příjmů právnických osob za rok 2026, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_D10) | formulář | `sro` | 2 | 12 | 0 | [dppd10.json](../validation/formulare/dppd10.json) |
| [EPO, daň z příjmů právnických osob za rok 2020, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_DP8) | formulář | `sro` | 1 | 6 | 0 | [dppdp8.json](../validation/formulare/dppdp8.json) |
| [EPO, daň z příjmů právnických osob za roky 2021, 2022, 2023, 2024 a 2025, II. oddíl](https://adisspr.mfcr.cz/pmd/epo/novy/DPP_DP9) | formulář | `sro` | 6 | 36 | 0 | [dppdp9.json](../validation/formulare/dppdp9.json) |
| [ACCA, zkouška TX-CZE, prosinec 2025, zpráva zkoušejícího, příklad 2](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_d25.pdf#page=4) | zkouška | `dpfo` | 1 | 4 | 0 | [acca-tx-cze-2025-12.json](../validation/priklady/acca-tx-cze-2025-12.json) |
| [ACCA, Taxation – Czech (TX-CZE), zpráva zkoušejícího za červen 2026, registrace k DPH](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_j26.pdf#page=4) | zkouška | `dph` | 1 | 1 | 0 | [acca-tx-cze-2026-06-dph.json](../validation/priklady/acca-tx-cze-2026-06-dph.json) |
| [ACCA, Taxation – Czech (TX-CZE), zpráva zkoušejícího za červen 2026](https://www.accaglobal.com/content/dam/acca/global/PDF-students/acca/f6/examreports/tx_cze_examiner_report_j26.pdf) | zkouška | `dpfo` | 1 | 1 | 0 | [acca-tx-cze-2026-06.json](../validation/priklady/acca-tx-cze-2026-06.json) |
| [ČSSZ, minima a maxima důchodového pojištění OSVČ pro roky 2023 a 2024, strana 1](https://www.cssz.gov.cz/documents/20143/2571627/OSV%C4%8C23%2BTabulka%2Bminim.pdf/f13fc3a2-ba67-43d3-c3d5-63a8fa96a90a#page=1) | úřední příklad | `dpfo` | 7 | 21 | 0 | [cssz-minima-2024.json](../validation/priklady/cssz-minima-2024.json) |
| [ČSSZ, přehled o příjmech a výdajích OSVČ za rok 2025: lhůty podání](https://www.cssz.gov.cz/web/cz/prehled-o-prijmech-a-vydajich) | úřední příklad | `terminy` | 3 | 3 | 0 | [cssz-prehled-lhuty-2025.json](../validation/priklady/cssz-prehled-lhuty-2025.json) |
| [ČSSZ, rozhodné částky pro účast OSVČ na důchodovém pojištění při vedlejší činnosti v roce 2025](https://www.cssz.gov.cz/documents/20143/3201321/OSVC25%2BRozhodn%C3%A9%2B%C4%8D%C3%A1stky.pdf/7cc1a387-fad8-bec3-520e-8a4a788f61ac) | úřední příklad | `dpfo` | 36 | 108 | 0 | [cssz-rozhodne-castky-2025.json](../validation/priklady/cssz-rozhodne-castky-2025.json) |
| [ČSSZ, údaje důchodového a nemocenského pojištění pro rok 2027 (zveřejněno 9. 12. 2026)](https://www.cssz.gov.cz/web/cz/uvod/-/asset_publisher/GQ48v1KeNe0J/content/id/3375422) | úřední příklad | `dpfo` | 9 | 21 | 0 | [cssz-udaje-2027.json](../validation/priklady/cssz-udaje-2027.json) |
| [DAUČ, Kdy se podává souhrnné hlášení (12. 3. 2025), příklady 3 a 4 na služby pro firmy z EU](https://www.dauc.cz/clanky/14889/kdy-se-podava-souhrnne-hlaseni) | výuka | `dph` | 2 | 6 | 0 | [dauc-souhrnne-hlaseni-2025.json](../validation/priklady/dauc-souhrnne-hlaseni-2025.json) |
| [Portál POHODA, DPČ s doplatkem do minima, výpočet v roce 2021](https://firmy.pohoda.cz/dane-ucetnictvi-mzdy/mzdy-a-prace/dohody-o-provedeni-prace-a-pracovni-cinnosti-v-roc/) | výuka | `dpfo` | 1 | 4 | 0 | [dpc-2021.json](../validation/priklady/dpc-2021.json) |
| [E15, zdanění dohody o pracovní činnosti v roce 2023, příklady přivýdělku, důchodce a podnikatelky](https://www.e15.cz/finexpert/danove-priznani/zdaneni-dohody-o-pracovni-cinnosti-v-roce-2023-v-prikladech-1394030) | výuka | `dpfo` | 3 | 8 | 0 | [dpc-2023.json](../validation/priklady/dpc-2023.json) |
| [Portál POHODA, dohody konané mimo pracovní poměr, příklady 1 a 2](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/mzdy-a-prace/dohody-konane-mimo-pracovni-pomer/) | výuka | `dpfo` | 4 | 14 | 0 | [dpp-2020.json](../validation/priklady/dpp-2020.json) |
| [E15, dohoda o provedení práce v roce 2022, přivýdělek a student](https://www.e15.cz/finexpert/vydelavame/dohoda-o-provedeni-prace-v-roce-2022-jak-se-pocitaji-dane-odvody-pojisteni-a-co-vypoved-1386667) | výuka | `dpfo` | 2 | 8 | 0 | [dpp-2022.json](../validation/priklady/dpp-2022.json) |
| [iPoradce, dohoda o provedení práce v roce 2023, příklad se studentem při odměně 10 001 Kč](https://www.i-poradce.cz/dokument/dohoda-o-provedeni-prace/162134) | výuka | `dpfo` | 1 | 4 | 0 | [dpp-2023.json](../validation/priklady/dpp-2023.json) |
| [Ekonomikon, společnost s ručením omezeným v roce 2026, rozdělení zisku a zdanění](https://ekonomikon.cz/byznys/druhy-obch-spolecnosti/sro/#k8) | výuka | `sro` | 1 | 5 | 0 | [ekonomikon-sro-2026.json](../validation/priklady/ekonomikon-sro-2026.json) |
| [Finance.cz, zdanění práce na dohodu v roce 2024, tabulky DPP v prvním pololetí a DPČ](https://www.finance.cz/clanky/545142-jake-je-zdaneni-prace-na-dohodu-v-roce-2023/) | výuka | `dpfo` | 8 | 32 | 8 | [finance-dohody-2024.json](../validation/priklady/finance-dohody-2024.json) |
| [Finanční správa, daňový kalendář pro roky 2025 a 2026](https://financnisprava.gov.cz/cs/danovy-kalendar) | úřední příklad | `terminy` | 12 | 44 | 0 | [fs-danovy-kalendar.json](../validation/priklady/fs-danovy-kalendar.json) |
| [Finanční správa, databáze dotazů veřejnosti k dani z příjmů fyzických osob](https://app.fs.gov.cz/dotazy-verejnosti/) | úřední příklad | `dpfo` | 6 | 7 | 0 | [fs-dotazy-verejnosti.json](../validation/priklady/fs-dotazy-verejnosti.json) |
| [Generální finanční ředitelství, změny v nároku na odpočet DPH, příklad 2 na straně 3](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/94497_Novela_2025_Informace_zmeny_naroku_odpocet_dane.pdf#page=3) | úřední příklad | `dph` | 1 | 3 | 0 | [fs-dph-odpocet-2025.json](../validation/priklady/fs-dph-odpocet-2025.json) |
| [Generální finanční ředitelství, informace ke změnám v plátcovství DPH od 1. 1. 2025 (č. j. 11977/25/7100-30118-203500)](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/11977_25_Informace_ke_zmenam_v_platcovstv2025.pdf#page=3) | úřední příklad | `dph` | 6 | 8 | 0 | [fs-dph-platcovstvi-2025.json](../validation/priklady/fs-dph-platcovstvi-2025.json) |
| [Finanční správa, lhůty přiznání za roky 2023 až 2025 a k oznámením o paušálním režimu pro roky 2024 až 2027](https://financnisprava.gov.cz/cs/financni-sprava/media-a-verejnost/tiskove-zpravy-gfr/tiskove-zpravy-2026/pausalni-dan-2027-nove-zalohy-a-moznost-eet-off) | úřední příklad | `terminy` | 12 | 14 | 1 | [fs-lhuty-tiskove-zpravy.json](../validation/priklady/fs-lhuty-tiskove-zpravy.json) |
| [Finanční správa, dotazy a odpovědi k paušální dani](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/dotazy-a-odpovedi/dotazy-a-odpovedi-k-pausalni-dani) | úřední příklad | `dpfo` | 13 | 19 | 0 | [fs-pausalni-dan-dotazy.json](../validation/priklady/fs-pausalni-dan-dotazy.json) |
| [Finanční správa, měsíční paušální záloha v roce 2021](https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/MP_k_poseckani_pausalnich_zaloh_c.j._71624_21.pdf#page=1) | úřední příklad | `pausalni-zaloha` | 1 | 4 | 0 | [fs-pausalni-zalohy-2021.json](../validation/priklady/fs-pausalni-zalohy-2021.json) |
| [Finanční správa, měsíční paušální záloha v roce 2022](https://financnisprava.gov.cz/cs/financni-sprava/novinky/novinky-2021/zmena-castky-pausalni-dane-a-pausalnich) | úřední příklad | `pausalni-zaloha` | 1 | 4 | 0 | [fs-pausalni-zalohy-2022.json](../validation/priklady/fs-pausalni-zalohy-2022.json) |
| [Finanční správa, měsíční zálohy podle pásma paušálního režimu v roce 2023](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/informace-stanoviska-a-sdeleni/2022/informace-fo-zmeny-v-zakone-o-danich-z-prijmu-2023) | úřední příklad | `pausalni-zaloha` | 3 | 12 | 0 | [fs-pausalni-zalohy-2023.json](../validation/priklady/fs-pausalni-zalohy-2023.json) |
| [Finanční správa, měsíční zálohy podle pásma paušálního režimu v roce 2024](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-zakladnim-zmenam-v) | úřední příklad | `pausalni-zaloha` | 3 | 12 | 0 | [fs-pausalni-zalohy-2024.json](../validation/priklady/fs-pausalni-zalohy-2024.json) |
| [Finanční správa, informace k institutu paušální daně pro rok 2025, 2026 a 2027, měsíční zálohy podle pásma](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pausalni-dan/informace-k-institutu-pausalni-dane-pro-rok) | úřední příklad | `pausalni-zaloha` | 10 | 40 | 0 | [fs-pausalni-zalohy.json](../validation/priklady/fs-pausalni-zalohy.json) |
| [Finanční správa, příklady měsíční zálohy na daň ze mzdy a souběhu pracovněprávních vztahů u jednoho zaměstnavatele](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/zamestnanci-zamestnavatele/obecne-informace) | úřední příklad | `dpfo` | 9 | 10 | 0 | [fs-zalohy-ze-mzdy.json](../validation/priklady/fs-zalohy-ze-mzdy.json) |
| [Generální finanční ředitelství, informace ke změně výše limitu úhrnné částky úroků z úvěrů na bydlení](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/Informace-ke-zmene-vyse-limitu-uhrnne-castky-uroku.pdf) | úřední příklad | `dpfo` | 5 | 5 | 0 | [gfr-uroky-z-uveru.json](../validation/priklady/gfr-uroky-z-uveru.json) |
| [Komora daňových poradců ČR, kvalifikační zkoušky jaro 2025, příklad k dani z příjmů fyzických osob (pan Veselý), klíč řešení](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/b617836-fd8c-47f4-935b-9cccf2c8431) | zkouška | `dpfo` | 5 | 20 | 0 | [kdp-zkousky-2025-jaro.json](../validation/priklady/kdp-zkousky-2025-jaro.json) |
| [Komora daňových poradců ČR, kvalifikační zkoušky podzim 2025, příklad k dani z příjmů fyzických osob, klíč řešení](https://zkousky-archive.kdpcr.cz/cs/sdilej-aktivitu/1490edc-e722-4cdc-8834-44b70a7eb81) | zkouška | `dpfo` | 9 | 40 | 1 | [kdp-zkousky-2025-podzim.json](../validation/priklady/kdp-zkousky-2025-podzim.json) |
| [Koordinační výbor GFŘ a KDP, zápis z 29. 4. 2026, příspěvek 625/30.04.25 k osvobození příjmů z úplatného převodu kryptoaktiv](https://financnisprava.gov.cz/assets/cs/prilohy/d-prispevky-kv-kdp/Zapis_KV_KDP_04_26.pdf#page=40) | úřední příklad | `dpfo` | 2 | 2 | 0 | [kv-kdp-2026-04-kryptoaktiva.json](../validation/priklady/kv-kdp-2026-04-kryptoaktiva.json) |
| [Podvojné účetnictví v praxi, oddíly 10.3 a 10.4, výplata celého zisku majiteli](https://pfinvize.cz/edu/ucetnictvi#:~:text=Z%201%20000%20000%20K%C4%8D%20zisku) | výuka | `sro` | 1 | 5 | 0 | [pfinvize-zisk.json](../validation/priklady/pfinvize-zisk.json) |
| [Podnikmag, Svěřenský fond pro podnikatele, modelová čísla pro plnění dceři](https://www.podnikmag.cz/sverensky-fond-podnikatel/#:~:text=Modelov%C3%A1%20%C4%8D%C3%ADsla) | výuka | `propojene` | 1 | 2 | 0 | [podnikmag-fond.json](../validation/priklady/podnikmag-fond.json) |
| [Portál POHODA, přijetí služeb ze zahraničí z pohledu DPH (22. 5. 2020), příklad neplátce s reklamou od irské společnosti](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dph/prijeti-sluzeb-ze-zahranici-z-pohledu-dph/) | výuka | `dph` | 1 | 4 | 0 | [pohoda-dph-sluzby-2020.json](../validation/priklady/pohoda-dph-sluzby-2020.json) |
| [Portál POHODA, Svěřenský fond v účetnictví a daních, výplata obmyšlenému](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/ucetnictvi/sverenecky-fond-v-ucetnictvi-a-danich/#:~:text=Vybran%C3%A9%20%C3%BA%C4%8Detn%C3%AD%20z%C3%A1pisy) | výuka | `propojene` | 1 | 5 | 0 | [pohoda-fond.json](../validation/priklady/pohoda-fond.json) |
| [Portál POHODA, povinné odvody SP a ZP podnikatele FO v příkladech, tabulky 1 až 3](https://portal.pohoda.cz/pro-podnikatele/jak-zacit-podnikat/povinne-odvody-sp-a-zp-podnikatele-fo-v-prikladech/) | výuka | `dpfo` | 6 | 36 | 0 | [pohoda-osvc-2025.json](../validation/priklady/pohoda-osvc-2025.json) |
| [Portál POHODA, srážková daň z podílu na zisku pro fyzické osoby, příklad společníka A](https://portal.pohoda.cz/dane-ucetnictvi-mzdy/dan-z-prijmu/srazkova-dan-z-podilu-na-zisku-pro-fyzicke-osoby/) | výuka | `sro` | 1 | 2 | 1 | [pohoda-srazka-podil.json](../validation/priklady/pohoda-srazka-podil.json) |
| [Poradce, Podíl na zisku, příklad Neuznané náklady závisí na výši podílu na zisku](https://www.i-poradce.cz/dokument/podil-na-zisku/165702#:~:text=Neuznan%C3%A9%20n%C3%A1klady) | výuka | `propojene` | 1 | 2 | 0 | [poradce-holding.json](../validation/priklady/poradce-holding.json) |
| [Veterinární univerzita Brno, cvičení k sociálnímu a zdravotnímu pojištění 2026, řešený příklad OSVČ](https://cit.vfu.cz/ekonomika/cviceni/4%20SOCA%20ZDRA%202026%20_studenti%20s%20vysledky.pdf#page=41) | výuka | `dpfo` | 2 | 9 | 1 | [vetuni-pojistne-osvc-2025.json](../validation/priklady/vetuni-pojistne-osvc-2025.json) |
| [Veterinární univerzita Brno, Ekonomika, cvičení 2: daň z příjmů, měsíční mzdy pro rok 2026 s výsledky](https://cit.vfu.cz/ekonomika/cviceni/2%20CVICENI%20DAN%20z%20PRIJMU%20_s%20vysledky.pdf) | výuka | `dpfo` | 14 | 53 | 8 | [vfu-mesicni-mzdy-2026.json](../validation/priklady/vfu-mesicni-mzdy-2026.json) |
| [Veterinární univerzita Brno, Ekonomika, cvičení 3: roční zúčtování za rok 2025 s výsledky](https://cit.vfu.cz/ekonomika/cviceni/3%20CVICENI%20ROCNI%20ZUCTOVANI%20_s%20vysledky.pdf) | výuka | `dpfo` | 4 | 46 | 1 | [vfu-rocni-zuctovani-2025.json](../validation/priklady/vfu-rocni-zuctovani-2025.json) |
| [Zdravotní pojišťovny VZP, ČPZP a ZP MV: termíny přehledu OSVČ a splatnost záloh](https://www.vzp.cz/platci/informace/osvc/prehled-o-vysi-danoveho-zakladu-osvc-a-doplatek-pojistneho/aktualni-terminy-pro-podani-prehledu) | úřední příklad | `terminy` | 10 | 10 | 0 | [zp-prehled-a-zalohy.json](../validation/priklady/zp-prehled-a-zalohy.json) |
| [Zdravotní pojišťovna ministerstva vnitra ČR, souhrn změn v platbách pojistného od 1. 1. 2027](https://www.zpmvcr.cz/o-nas/aktuality/souhrn-zmen-v-platbach-pojistneho-od-112027) | úřední příklad | `dpfo` | 6 | 7 | 0 | [zpmv-platby-2027.json](../validation/priklady/zpmv-platby-2027.json) |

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

`./berne sestav` ověří jádrem Leanu všechny věty modelu. Jejich přehled s konkrétními částkami uvádí
[Co model počítá a dokazuje](vysledky.md).

Při každém sestavení [kontrola axiomů](../model/CzTax/Proofs.lean) projde všechny deklarace knihoven
včetně soukromých pomocných kroků. Povoluje jen tři standardní axiomy Leanu `propext`, `Quot.sound`
a `Classical.choice`. Nedokončený důkaz přes `sorry`, vlastní axiom nebo `native_decide`, které spoléhá
na překladač, sestavení zastaví a vypíše dotčené deklarace.

`model/.lake/build/bin/berne-model vety` vypíše katalog z téhož sestavení. [Kontrola v Leanu](../tests/Proofs.lean)
ověří existenci každé věty, shodu vazeb s jejím výrokem a na záporných vzorcích i kontrolu axiomů.
[Testy dokladu](../tests/test_proofs.py) navíc porovnají veřejné deklarace ve zdrojích, druhy a umístění vět,
zachování důkazů ve snímku a [rozsah důkazů po korekcích](vystup.md#věty-k-použitým-pravidlům).

### Citace

Příkaz `just check` ověří každý úryvek z modulů `Quotes.lean` proti příslušnému uzlu znění v `sources/esbirka/` a vypíše
počet citací, pokrytých deklarací a číselných hodnot. Úryvek nesmí končit uprostřed slova. U předpisů vedených v
manifestu po obdobích musí citovaná podoba ustanovení v roce citace opravdu platit a konec její účinnosti musí doložit
další znění nebo den uvedený přímo v textu. U novel mimo tento seznam kontrola ověří jen úryvek. Každá citace nese druh:
opora pravidla, podmínka přenesená na vstup, nebo ustanovení mimo model. Počítající deklarace musí mít aspoň jednu oporu
a výpis uvádí počty podle druhu. Ke každé číselné konstantě patří alespoň jeden úryvek s jedinou číselnou hodnotou.
Kontrola ji rozpozná jako částku v Kč, procento, násobek, díl (dvanáctinu) nebo desetinné číslo. Číslo musí být celé i v
původním ustanovení včetně znaménka a všech skupin tisíců. Například samotný konec částky 1 600 000 Kč nedokládá částku
600 000 Kč. Stejná kontrola platí pro historická znění. Průměrná mzda a hranice sazby a bonusu se z takto ověřených
konstant počítají.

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
[odkaz na zrušený strop v § 35c odst. 7](otazky.md#7-osiřelý-odkaz-v--35c-odst-7) dál
[vlastní kontrolu](../tools/findings.py): odstavec 3, na který míří, existuje, jen už neobsahuje maximum.

### Kontrola dokumentace

`just check-docs` zkontroluje [formát Markdownu](vyvoj.md#kontrola-markdownu), sestaví projekt
a spustí [testy dokumentace](../tests/test_docs.py).
Stejná kontrola je součástí `just check` i CI. Ověřuje místní odkazy s cílem u popisku nebo v definici,
kotvy nadpisů, pojmenované kotvy a rozsahy řádků. Popisek může pokračovat na dalším řádku téhož
odstavce. [Webové odkazy](#kontrola-webových-odkazů) mají vlastní kontrolu.
U [mapy nástrojů](../tools/README.md) také vyžaduje odkaz na každý modul, skript a styl v `tools/`.
[Přehled testů](../tests/README.md) musí odkazovat na všechny testovací skripty a sdílené pomocné moduly.
[Mapa rozhraní](../model/CzTax/README.md) musí odkazovat na každý modul v `model/CzTax/`.
U [rozhodnutí o modelu a nástrojích](rozhodnuti/README.md) ověřujeme jedinečnost čísel
a shodu přehledu s názvy souborů, daty a titulky v pořadí podle čísla.
U scénářů a podkladů v `examples/` a `tests/fixtures/` kontrolujeme výslovnou [verzi zápisu](scenare.md#verze-zápisu).
Uvedené názvy příkazů a dlouhých voleb `./berne` porovnáváme s parserem CLI také v běžném textu
a ukázkách shellu bez jejich spuštění. Nabídku šablon kontrolujeme proti souborům a [návodu](podklady.md).
[Revize dokumentace z 19. 12. 2026](revize-2026-12-19.md) uvádí konkrétní zjištění i meze kontrol.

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
Kontrola přijímá `berne`, celý dokument `markdown`, roční `json`, `lean` a vybrané příkazy `bash`.
Pro samostatný formát uveďte i nástroj, například `<!-- overit: sro -->` před blokem `json`.
Značka `<!-- overit: dobropis -->` vloží opravu do [evidence DPH](../examples/dph.json)
a ověří částky i období obou stran.
Všechny vstupy musí být syntetické. Příkazy se volají přímo ze seznamu povolených tvarů bez shellu.
Instalační příkazy, soukromé cesty a stahování dat do těchto ukázek nepatří.

Zvlášť se porovnává výstup v README, doplnění zakázky v [rychlém startu](rychly-start.md),
[přeplatek](vystup.md), [změna salda po uplatnění daru](tahak.md#jedna-otázka-a-dvě-varianty),
obě varianty [korekce výdajů](halere.md),
[nalezené tržby](nastroje.md#zpětný-výpočet) a [skok odvodů](nastroje.md#průběh-odvodů-přes-rozsah-příjmu).
Poslední dva příkazy mají vlastní značku `<!-- overit: cil -->` a `<!-- overit: skok -->`, aby kontrola
porovnala výsledek i s tabulkou a částkami v textu.
S výpočtem se porovnávají i [odměny ze dvou DPP](rozvoj.md), [vyúčtování firmy](dppo.md)
a [dvě cenové varianty po registraci k DPH](dph.md).
Testy scénářů založí přes `zaloz` každou [šablonu](podklady.md) pro všechny nabízené roky.
Ověří otazníky i výpočet po doplnění syntetických částek.

[Testy terminálu](../tests/test_terminal.py) spouštějí `berne` na pseudoterminálu při různých šířkách
a s přesměrovanými proudy. Ověřují také vypnutí barev, podrobné rozpisy, průběh a čisté výstupy pro agenty.
Ukázky v README a rychlém startu se porovnávají s tabulkou při šířce 80 sloupců bez barev.

### Kontrola webových odkazů

`just check-links` projde verzované soubory z [výběru dokumentace](../tools/check_markdown.py).
[Samostatná úloha na GitHubu](../.github/workflows/links.yml) ji spouští v pondělí v 05:17 UTC
nebo na ruční pokyn. Běžné `just check-docs` a `just check` ověřují chování kontroly
[na simulovaných odpovědích](../tests/test_links.py) bez přístupu k síti.

- `just check-links --scope core` vybere odkazy z [instalace](rychly-start.md#instalace) a [návodu k EPO](epo.md),
  stránky [veřejných formulářů](../validation/formulare/), soubory s uloženým otiskem a historické odkazy.
- `just check-links --scope history` ověří jen odkazy na soubory tohoto projektu s plnou revizí na GitHubu.
  Potřebuje místní historii Gitu. Přes `git show` ověří i kotvu nadpisu nebo rozsah řádků v tehdejším souboru.
- Přidejte `--json` pro všechny výsledky včetně úspěšných. Pole `mista` obsahuje soubory a čísla řádků.

[Kontrola](../tests/check_links.py) čte odkazy v Markdownu včetně definic a adres v lomených závorkách.
Vynechá bloky kódu. Na webu ověří každou adresu jednou bez části za `#`. Při odmítnutí požadavku
`HEAD` zkusí `GET`. Po HTTP 429 další adresy na témže webu vynechá a vypíše je k pozdějšímu ověření.

Přesměrování vypíše s výslednou adresou. Výpadek serveru, vypršení času a omezený přístup jsou upozornění.
U [dotazů na dosud nevydaná data OECD](../backlog/backlog_oecd_rok_2026.md) rozpozná odpověď
`NoRecordsFound`. Běžná 404, chybějící revize nebo změna otisku ukončí kontrolu s chybou.

U vybraných PDF a schémat XSD se porovnává [uložený otisk SHA-256](../tests/fixtures/web.py)
s celým staženým souborem i po přesměrování. Při neshodě ověřte vydání, období a dopad změny
na odkazované příklady. Teprve poté upravte otisk. U schématu znovu spusťte `just check-epo`.
Kontrola sama otisky ani [záznamy vnějších případů](../validation/README.md) nemění.

### Kontrola pracovního XML

[Příkazy EPO](epo.md) mají společnou [mapu řádků](../tools/epo_fields.py).
V `just check` porovnávají [testy EPO](../tests/test_epo.py) její hodnoty s uloženými příklady
obou přiznání. Samostatně zkoušejí zpětné čtení XML, záměrný rozdíl v zálohách, zachování
příloh a ochranu původního souboru. Příklady s odchylkou u daru vyžadují ruční volbu.

Navíc `just check-epo` stáhne přes `curl` schémata
[DPFDP5](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp5_epo2.xsd),
[DPFDP6](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp6_epo2.xsd),
[DPFZC1](https://adisspr.mfcr.cz/adis/jepo/schema/dpfzc1_epo2.xsd),
[DPFDP7](https://adisspr.mfcr.cz/adis/jepo/schema/dpfdp7_epo2.xsd) a
[DPFZC2](https://adisspr.mfcr.cz/adis/jepo/schema/dpfzc2_epo2.xsd). Ověří jejich SHA-256,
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
výběr základu pro porovnání a zapnutí zahraniční dividendy.

Po změně vzhledu spusťte `just update-previews`. Po úspěšných testech přepíše
[náhled zprávy](obrazky/zprava.png) a [náhled terminálu](obrazky/terminal.png)
podle [příkladu OSVČ](../examples/scenare/osvc.md). Obnoví také [náhled kontroly EPO](obrazky/epo.png)
se syntetickým rozdílem v zálohách a ostatní obrázky [galerie](galerie.md). Samotná kontrola obrázky nemění.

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
s výpočty nástroje pro domácnost. U [společníka](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) kontrolují
všech 288 kombinací. K výpočtu stačí 32 různých osobních zadání.
[Tři roky holdingu](../examples/scenare/roky-holdingu.md) ověřují jednotlivé roky, přenosy ztrát,
jediné inkaso podílu, změnu jména i ID a přepočet snímku po odstranění podkladů.
Jde o kontroly shody modelu při různém zadání. Vnější příklady jsou vedeny samostatně.

U [fondu a holdingu](fond-a-holding.md) sledujeme zdroj každé platby, hranice výše a doby účasti, neúplné doklady a vnitřní převody.
[Podnikmag](../validation/priklady/podnikmag-fond.json) dokládá rozdělení 300 000 Kč na zisk a ostatní majetek. Výši srážky v Kč neuvádí. [Portál POHODA](../validation/priklady/pohoda-fond.json) rozepisuje
daň fondu a z výplaty 30 000 Kč uvádí srážku 4 500 Kč a čistou částku 25 500 Kč. [Poradce](../validation/priklady/poradce-holding.json) dokládá úpravu režie o 50 000 Kč
při přijetí osvobozeného milionu. Změnu očekávání o korunu zachytí test každého záznamu. Zprávu s průzkumem zkoušíme přes `just check-report` i při tisku.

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

Vnější případ je syntetický vstup s hodnotami, které pro něj ukázal zdroj mimo tento repozitář. `just check` každý
případ spočítá modelem a porovná řádek po řádku. Rozdíl musí mít zapsaný důvod, jinak kontrola neprojde. Neprojde ani
tehdy, když zapsaná odchylka přestala platit.

| Druh zdroje | Co se zaznamenává | Adresář |
| --- | --- | --- |
| formulář (`formular`) | řádky, které elektronický formulář úřadu pro zadaný vstup zobrazil | [`validation/formulare/`](../validation/formulare/) |
| úřední příklad (`uredni-priklad`) | částky a dny, které úřad uvádí v informaci, tabulce nebo odpovědi | [`validation/priklady/`](../validation/priklady/) |
| zkouška (`zkouska`) | zadání a klíč řešení zveřejněné zkoušky | [`validation/priklady/`](../validation/priklady/) |
| výuka (`vyuka`) | řešený příklad z výukových podkladů | [`validation/priklady/`](../validation/priklady/) |
| nezávislý model (`nezavisly-model`) | výsledky jiného programu pro stejný vstup | [`validation/priklady/`](../validation/priklady/) |

### Formát záznamu

Jeden soubor JSON popisuje jeden zdroj a jeho případy.

| Pole | Význam |
| --- | --- |
| `zdroj` | Druh zdroje (`druh`), název (`nazev`) a adresa včetně strany (`url`). Formulář uvádí navíc označení a verzi struktury (`struktura`). |
| `prikaz` | Příkaz, kterým se případy počítají: `dpfo` (výchozí), `propojene`, `sro`, `dph`, `terminy` nebo `pausalni-zaloha`. |
| `radky` | Řádky zdroje podle čísla nebo krátkého klíče. `model` říká, s čím se hodnota porovnává. Řádky bez něj se jen uchovávají. |
| `priklady[].varianta` | Syntetický vstup ročního výpočtu ve [formátu variant](vstup.md). Volitelný `odhad` doplní předpoklad pro rok bez vyhlášených parametrů. |
| `priklady[].korekce`, `duvodKorekci` | U ročního výpočtu výchozí `formulare`. Volba `zadne` vyžaduje neprázdný důvod. |
| `priklady[].overujeKorekce` | U formuláře přiřadí identifikátoru korekce číslo porovnávaného řádku, na kterém je vidět její dopad. |
| `priklady[].vstup` | Vstup ostatních příkazů. U `pausalni-zaloha` má pole `rok`, `pasmo` a volitelně `eetOff`. |
| `priklady[].obdobi`, `overeno` | Období, ke kterému zdroj hodnoty uvádí, a den, kdy jsme je ve zdroji ověřili. |
| `priklady[].obdobiModelu`, `srovnatelnost` | Rok, za který počítá model. Liší-li se od období zdroje, `srovnatelnost` uvádí, proč lze případ přesto porovnat. |
| `priklady[].url` | Adresa případu, pokud se liší od adresy zdroje. |
| `priklady[].zadano` | Hodnoty, které do zdroje vstoupily: řádky zapsané do prázdného formuláře nebo zadání příkladu. U formuláře povinné. |
| `priklady[].hodnoty` | Všechny odečtené hodnoty. Kromě zadaných je dopočítal zdroj. |
| `priklady[].odchylky` | Hodnoty modelu na řádcích, kde se od zdroje liší (`model`), a důvod rozdílu (`duvod`). |
| `mimoModel` | Části zdroje, které model nepočítá, s názvem a důvodem. |

Selektor `model` závisí na výstupu příkazu.

- Pro roční DPFO použijte název řádku tabulky `dpfo` nebo objekt se seznamem `plus`, `minus`
  nebo oběma pro součet a rozdíl řádků.
- U `propojene` zadejte cestu v jediné variantě, například `firmy.matka.souvisejici`. Pro převod
  použijte `prevod.<plátce>.<platba>.<příjemce>.<pole>`. Všechna tři ID musí určit jediný převod.
- U `sro`, `terminy` a JSON z `dph` zadejte cestu ve výstupu, například `priznani.den`,
  `zdravotniZalohy[0].den`, `priznani[0].radky.64` nebo `nakupy[0].lhuta`.
- Pro `pausalni-zaloha` a krátký výpočet registrace `dph` se seznamem `plneni` použijte název
  řádku textového výstupu před dvojtečkou.

Každý případ musí porovnat aspoň jednu hodnotu, kterou zdroj dopočítal.

### Ověření formulářových korekcí

Roční případy se počítají po dávkách se stejným rokem, odhadem a režimem korekcí. Režim případu platí i při
ověření změn konstant. Samostatná porovnání s Lexifinou a OECD používají čistý model.
U [otevřených kalkulaček](#otevřené-kalkulačky-osvč-a-mezd) ověřujeme oba režimy.

Pro každou dvojici pravidla a období z `model/.lake/build/bin/berne-model korekce` vyžaduje `just check` alespoň jeden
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
případy, které ji zachytily. Celý běh trvá desítky sekund a do `just check` nepatří.

Dne 15. 12. 2026 zachytilo 251 případů obě změny u 59 ze 124 hodnot, jen jednu u 10 a žádnou u 55.
Všech 248 změněných výpočtů se podařilo sestavit. Změnu základní sazby DPFO z 15 % na 16 % zachytilo
85 případů, stejně jako změnu na 14 %. Zvýšení násobku rozhodné částky z 2,4 na 2,5 zachytilo 39 případů,
snížení na 2,3 jich zachytilo 40.

[První dva případy DPFDP7 za rok 2025](../validation/formulare/dpfdp7.json) zachycují dar nad 30% stropem při mzdě 300 142 Kč. Formulář strop nepočítá a
řádek 46 přijme v celých Kč tak, jak ho poplatník zapíše. S 90 043 Kč vyjde daň stejně jako v modelu, s 90 042 Kč o 15
Kč vyšší ([otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2)).

## Mzdy a dohody u jednoho plátce

[Příklady 2 a 3 z odpovědi č. 504](../validation/priklady/fs-zalohy-ze-mzdy.json) ověřují
společné zdanění pracovního poměru a DPČ bez prohlášení. Z 5 000 Kč vychází záloha 750 Kč,
z 3 000 Kč srážka 450 Kč. [Klíč jarní zkoušky 2025](../validation/priklady/kdp-zkousky-2025-jaro.json)
v tabulkách 11 a 12 uvádí pojistné zaměstnance i zaměstnavatele ze dvou DPP za 6 000 a 8 000 Kč.
[ZP MV](../validation/priklady/zpmv-platby-2027.json) dokládá rozhodné příjmy dohod pro rok 2027.

## DPH z dokladů

Dne 21. 12. 2026 jsme v přiznání za únor 2024 zadali prodej za 10 000 Kč a nákup za 4 000 Kč bez daně
v základní sazbě. [EPO](../validation/formulare/dphdp3.json) potvrdilo odpočet 840 Kč a vlastní daň 1 260 Kč.
[Příklady GFŘ](../validation/priklady/fs-dph-platcovstvi-2025.json) ověřují prosincové překročení, urychlení
plátcovství v lednu a nový součet obratu od začátku roku 2025.

Dne 15. 12. 2026 jsme v [EPO DPHDP3](../validation/formulare/dphdp3.json) za rok 2026 ověřili
pět přiznání. V každém jsme do řádků 1 a 40 zadali základ a daň. Formulář po přepočtu
dopočítal řádky 46 a 62 až 65. Všech 25 vypočtených hodnot souhlasí.
Výběr sazby a přiřazení dokladů k období ověřují [samostatné testy](../tests/test_vat.py).

| Případ | Vlastní daň | Nadměrný odpočet |
| --- | ---: | ---: |
| Měsíc s prodejem za 10 000 Kč a nákupem za 4 000 Kč bez daně | 1 260 Kč | 0 Kč |
| Stejné částky v opačném pořadí | 0 Kč | 1 260 Kč |
| Prodej a nákup ve stejné výši | 0 Kč | 0 Kč |
| [První období od 15. února](../examples/dph.json) | 1 260 Kč | 0 Kč |
| První čtvrtletí se zálohou | 630 Kč | 0 Kč |

Dne 22. 12. 2026 jsme do přiznání za květen 2026 zadali základy a daně [služeb ze zahraničí](dph.md#služby-ze-zahraničí). EPO přijalo řádek 5 u typu
Identifikovaná osoba a dopočítalo vlastní daň 2 100 Kč. Plátci se stejnou službou na řádcích 5 a 43 vyšla nula. Třetí
přiznání spojuje dodavatele z EU i ze třetí země v obou sazbách. [Příklad Pohody](../validation/priklady/pohoda-dph-sluzby-2020.json) z května 2020 dokládá den vzniku
identifikované osoby, řádek 5 a lhůtu do 25. června. Rozdíl mezi platbou předem v letech 2024 a 2025, měsíc s oběma
rolemi a odmítnuté případy hlídají [samostatné testy](../tests/test_vat.py).

Týž den jsme zadali také [služby do zahraničí](dph.md#služby-do-zahraničí), opravy a službu k české nemovitosti od neusazené firmy. Hodnoty na
řádcích 21 a 26 výslednou daň v EPO nezměnily. Se zápornými částkami na řádku 5 nebo 12 dopočítal formulář daň k vrácení
210 Kč na řádku 65, a to i u typu Identifikovaná osoba. Řádek 21 přijal u plátce i u identifikované osoby. Souhrnné
hlášení v EPO přijalo kód 3, zápornou hodnotu i kód Řecka `EL`, jiné hodnoty než součty ale samo nepočítá, a do
porovnání proto nevstupuje. Formuláře jsme neodeslali. [Dva příklady DAUČ](../validation/priklady/dauc-souhrnne-hlaseni-2025.json) dokládají řádek 21 i kód plnění 3 u služby
pro německou a polskou firmu.

## Přiznání s.r.o. a výplata podílu

V [DPPDP9 za rok 2025](../validation/formulare/dppdp9.json) i [DPPD10 za rok 2026](../validation/formulare/dppd10.json) jsme 12. 12. 2026 zadali do řádku 10 pouze výsledek hospodaření. Řádky s
uvedeným základem a daní dopočítal formulář. Poslední dva sloupce tabulky pocházejí z příkazu `sro`. Toto porovnání se
týká výpočtu daně ze zisku bez úprav. [Odpisy, ztráty a vyúčtování](dppo.md) příkazu `dppo` mají [samostatné testy](../tests/test_business.py).

| Zisk v Kč | Ř. 270 | Ř. 290, 330 a 340 | Srážka | Čistá výplata |
| ---: | ---: | ---: | ---: | ---: |
| 999 999 | 999 000 | 209 790 | 118 531 | 671 678 |
| 1 000 000 | 1 000 000 | 210 000 | 118 500 | 671 500 |

Milionový vstup včetně čisté výplaty dokládá [příklad Ekonomikonu](../validation/priklady/ekonomikon-sro-2026.json). U [společníka A na portálu POHODA](../validation/priklady/pohoda-srazka-podil.json) se liší základ
srážky o 70 haléřů. Srážka je shodně 5 209 Kč. Rozdíl mezi zaokrouhlením samotné daně a obou kroků kontroluje test s
výplatou 6,99 Kč.

## Formuláře za rok 2020

- [DPFDP5](../validation/formulare/dpfdp5-prilohy.json) a [DPFZC1](../validation/formulare/dpfzc1-2020.json)
  dokládají základ zaměstnance včetně pojistného a solidární zvýšení. U zápočtu EPO ukazuje částky na haléře.
  Při zaměstnání 2 100 000 Kč počítá model po korekci podílu na 10,98 % přesně 53 308,38312 Kč.
  V záznamu zůstává i zobrazených 53 308,38 Kč. Vyšší přesnost modelu je uvedena v odchylkách.
- Při příjmu 209 007 Kč a výdajích 60 % zvýší EPO základ na 83 603 Kč.
  [ČSSZ](../validation/formulare/cssz-osvc-2020.json) vypočte roční pojistné 12 208 Kč,
  snížení 6 108 Kč a výsledných 6 100 Kč. [Přehled ČPZP](../validation/formulare/cpzp-osvc-2020.json)
  ověřuje zdravotní pojistné a zápočet záloh.
- [DPP](../validation/priklady/dpp-2020.json) zachycuje obě strany hranice účasti.
  [DPPDP8](../validation/formulare/dppdp8.json) dokládá výpočet daně firmy.
  [DPHDP3](../validation/formulare/dphdp3.json) zachycuje plnění ve třech sazbách.

## Formuláře za rok 2021

- [DPFDP6](../validation/formulare/dpfdp6-prilohy.json) a [DPFZC1](../validation/formulare/dpfzc1.json)
  pro mzdu 2 100 000 Kč po odpočtech a slevách ukázaly daň 263 447 Kč. Přílohy dokládají výdaje
  při příjmech ze živnosti a z nájmu i krácení zápočtu zahraniční daně.
- Při tržbách 212 644 Kč a 60% výdajích vyšlo v EPO 85 058 Kč. Pro celoroční vedlejší činnost ukázal
  [přehled ČSSZ](../validation/formulare/cssz-osvc-2021.json) 12 422 Kč pojistného.
  [ČPZP](../validation/formulare/cpzp-osvc-2021.json) dokládá oba případy kolem minima.
  [DPH](../validation/formulare/dphdp3.json) a [DPPO](../validation/formulare/dppdp9.json)
  mají samostatné záznamy za rok 2021.

## Formuláře za rok 2022

- [Plné přiznání](../validation/formulare/dpfdp6-prilohy.json) a [zkrácené přiznání](../validation/formulare/dpfzc1.json)
  při mzdě 2 100 000 Kč po odpočtech a slevách ukázaly daň 246 122 Kč. Přílohy dokládají také nájem,
  výdaje živnostníka a zápočet daně z Německa.
- Z tržeb 233 467 Kč po výdajích vyšel v EPO základ 93 387 Kč. [Přehled ČSSZ](../validation/formulare/cssz-osvc-2022.json)
  ukázal pro vedlejší činnost 13 638 Kč a o korunu pod hranicí nulu. [Přehled ČPZP](../validation/formulare/cpzp-osvc-2022.json)
  obsahuje základ pod minimem i nad ním. Další dvojici tvoří [DPH](../validation/formulare/dphdp3.json)
  se dvěma sníženými sazbami a [DPPO](../validation/formulare/dppdp9.json) se sazbou 19 %.

## Formuláře za rok 2023

Dne 21. 12. 2026 jsme zadali syntetické hodnoty do dobových formulářů bez odeslání.

- [Plné přiznání](../validation/formulare/dpfdp6-prilohy.json) při tržbách 241 942 Kč a výdajích 60 %
  ukázalo základ 96 777 Kč. [Přehled ČSSZ](../validation/formulare/cssz-osvc-2023.json) pro celoroční
  vedlejší činnost z něj vypočetl 14 132 Kč pojistného. Při základu o korunu nižším pojistné nevyšlo.
  [ČPZP](../validation/formulare/cpzp-osvc-2023.json) dokládá výpočet zdravotního pojistného.
- Příloha 2 vykázala z nájmu 300 005 Kč základ 210 003 Kč. V příloze 3 vyšel limit zápočtu 49 995 Kč.
  Plné i [zkrácené přiznání](../validation/formulare/dpfzc1.json) po odpočtech a slevách včetně studenta
  a školkovného vyčíslilo daň 239 596 Kč a přeplatek 10 404 Kč.
- [Přiznání firmy](../validation/formulare/dppdp9.json) potvrdilo daň 190 000 Kč.
  [Přiznání DPH](../validation/formulare/dphdp3.json) spojuje obě snížené sazby na stejném řádku.

## Formuláře za rok 2024

Dne 21. 12. 2026 jsme do formulářů zadali syntetické údaje bez osobních dat. Nic jsme neodeslali.
U [plného přiznání DPFDP7, vzor 29](../validation/formulare/dpfdp7-prilohy.json) dokládají tři případy
všechny [korekce podle EPO](hranice-modelu.md#korekce-podle-formulářů).

- U živnosti s příjmem 263 799 Kč a sazbou výdajů 60 % ukázala příloha č. 1 na řádku 102 výdaje
  158 279 Kč a na řádku 113 základ 105 520 Kč. [Přehled ČSSZ](../validation/formulare/cssz-osvc-2024.json)
  pro celoroční vedlejší činnost z něj spočítal pojistné 16 949 Kč. Při základu o korunu nižším vyšla nula.
- U nájmu 300 005 Kč s 30% výdaji doplnila příloha č. 2 na řádek 202 částku 90 002 Kč. V souběhu
  se živností vyšla po slevě na poplatníka daň 16 485 Kč.
- Ze zahraničního příjmu 333 333 Kč při celkovém základu 1 000 000 Kč vychází podíl 33,3333 %.
  Příloha č. 3 pracovala s 33,33 % a ze zaplacených 60 000 Kč uznala 49 995 Kč.

[Zkrácené přiznání DPFZC2](../validation/formulare/dpfzc2.json) při mzdě 1 800 000 Kč, daru 20 000 Kč
a zálohách 250 000 Kč ukázalo doplatek 1 936 Kč. [Přehled ČPZP](../validation/formulare/cpzp-osvc-2024.json)
ověřil pojistné při minimálním i skutečném vyměřovacím základu. V [přiznání firmy](../validation/formulare/dppdp9.json)
vyšla ze zisku 1 000 123 Kč bez dalších úprav daň 210 000 Kč. U [DPH](#dph-z-dokladů) jsme ověřili únor.

U [osmi výpočtů dohod na Finance.cz](../validation/priklady/finance-dohody-2024.json) porovnáváme sociální
a zdravotní pojistné, daň po slevě a čistou odměnu. Rozdíly jsou u zaokrouhlení zdravotního pojistného
a srážkové daně. V některých sloupcích se také čistá odměna liší od rozdílu hrubé odměny a uvedených odvodů.
Záznam zachovává původní částky i vysvětlení rozdílů.

## Přiznání fyzických osob za rok 2026

Dne 12. 12. 2026 jsme přepočítali 29 [plných přiznání DPFDP7](../validation/formulare/dpfdp7-prilohy.json)
a pět [zjednodušených DPFZC2](../validation/formulare/dpfzc2.json) v EPO 52.2.1.13292. Zveřejněné popisy
struktur uváděly jen období 2024 a 2025. Formulář po přenosu údajů zobrazil období od 1. 1. do 31. 12. 2026
a kontrola roku upozornila na možnost podání až od 1. 1. 2027. Všechny vstupy byly syntetické, bez osobních
údajů a bez odeslání přiznání.

- Zopakovali jsme dvacet plných a dvě zjednodušená přiznání za rok 2025 se změněným obdobím.
  Všechny dříve zaznamenané částky se shodly. Plné přiznání jsme načetli ze souboru XML, otevřeli ve formuláři
  a přepočítali. U více činností je třeba vyplnit i kódy činností, jinak v našem běhu chyběly výdaje dalších řádků.
  Zjednodušené přiznání jsme vyplnili v polích formuláře a spustili přepočet.
- U mzdy 600 000 Kč jsme přidali do oddílu B přílohy č. 1 příjmy 293 801 Kč a 293 802 Kč a sazbu 60 %. V obou případech
  formulář doplnil výdaje 176 281 Kč. Základ 117 520 Kč, resp. 117 521 Kč na řádku 113 se přenesl do řádku 37.
  [Výpočet pojistného v modelu](../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean) ještě čeká na ověření proti přehledu ČSSZ za rok 2026.
- Přepočet potvrdil také výdaje z nájmu 120 002 Kč při příjmu 400 005 Kč a oba směry zaokrouhlení
  koeficientu na řádku 324 na 33,33 % a 66,67 %. Každá ze tří korekcí má doklad za rok 2025 i 2026.
- Šest běhů se stejnou mzdou a darem dokládá [rozdíl ručně zadaných odpočtů](otazky.md#strop-darů-v-přiznání-za-roky-2025-a-2026). U všech šesti se odpočet liší od přesného
  stropu, v dalších řádcích se rozdíl může projevit opakovaně. Čtyři běhy s příležitostným příjmem ověřují
  [zálohy po zápočtu a vyloučení § 10](otazky.md#12-poslední-známá-daňová-povinnost-pro-zálohy--38a).

## Testovací data pro období 2025

Pro kontrolu na korunu používáme řádky českých formulářů, řešené příklady a zveřejněné hranice účasti na pojištění. OECD
poskytuje 804 mzdových scénářů s očekávanou daní pro čtyři typy domácností. Rozhodující je rok příjmů. Například
publikace *Taxing Wages 2026* uvádí české výpočty za rok 2025. [Česká kapitola OECD](https://www.oecd.org/en/publications/taxing-wages-2026_3a5169ef-en/full-report/czechia_f8f85811.html)

Dne 9. 12. 2026 jsme porovnali model s živými formuláři za **období 2025**. Finanční správa už vydala přiznání za rok
2026 a jeho pokyny. PDF tiskopis 25 5405 vzor 30 řádky nedopočítává. Zveřejněný popis struktury DPFDP7 tehdy uváděl
pouze roky 2024 a 2025. Nejnovější dostupný roční přehled ePortálu ČSSZ byl za rok 2025. U záznamů formulářů proto
porovnáváme stejný rok příjmů a zachováváme hodnoty, které formulář při ověření ukázal. [Tiskopisy FS pro rok 2026](https://financnisprava.gov.cz/cs/dane/danove-tiskopisy?rok=2026),
[struktura EPO](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7), [přehled ČSSZ](https://eportal.cssz.gov.cz/tiskopis-osvc-2025)

- Dvě zadání téže mzdy a daru ukazují, co způsobí posun řádku 46 o korunu. Třetí případ ověřuje i § 8 a vyúčtování
  paušálních záloh. Při dani 675 Kč a zaplacené daňové části 1 200 Kč ukázalo EPO na řádku 91 částku −525 Kč.
  [Příklady darů](../validation/formulare/dpfdp7.json), [příklad vypořádání](../validation/formulare/dpfdp7-pausal.json)
- [Přehled ČPZP](../validation/formulare/cpzp-osvc.json) dopočítal v pěti bězích pojistné a přeplatek nebo doplatek. Při základu 200 000 Kč kleslo pojistné z 37
  712 Kč na 21 999 Kč při sedmi měsících s minimem a na 13 500 Kč bez minima. Řádek 43 má proti tabulce modelu opačné
  znaménko. Tři případy oddílu 6 ověřují výslednou zálohu pro rok 2026. Volbu minima 3 306 Kč, výpočtu nebo nuly provádí
  uživatel.
- Na stejných vstupech dávají výpočetní skripty v PDF [VZP](https://www.vzp.cz/formulare/prehled-osvc-2025.pdf), [OZP](https://www.ozp.cz/web/files/formulare/OSVC_2025_OZP_web.pdf) a [VoZP](https://www.vozp.cz/assets/prehled-osvc-za-rok-2025-%28elektronicky-pdf-formular-pro-vyplneni-na-pc%29.pdf) stejné řádky 9, 14, 16, 43 a doporučení 51
  jako ČPZP. Dne 12. 12. 2026 jsme spustili aritmetiku skriptů s dosazenými poli. Tato kontrola nezahrnuje uživatelské
  rozhraní PDF.

### Haléře v přehledu za rok 2025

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

### Přehled ČSSZ a přílohy přiznání

- Prvních pět běhů přehledu ČSSZ zachycuje celoroční hlavní i vedlejší činnost. Při základu 373 953 Kč ukázal formulář
  vyměřovací základ 205 675 Kč a pojistné 60 058 Kč, shodně s modelem. Další příklady zachycují obě strany hranice
  účasti pro každý rok. Rozhodná částka je 111 736 Kč pro rok 2025 a 117 521 Kč pro rok 2026. Při výpočtu za rok 2025
  souhlasí všechny porovnávané řádky ČSSZ. [Řádky přehledu](../validation/formulare/cssz-osvc.json), [ČSSZ – povinná účast](https://www.cssz.gov.cz/duchodove-pojisteni-osvc-povinna-ucast)
- Dalších šest [běhů ČSSZ](../validation/formulare/cssz-osvc.json) ověřuje rozdělení roku, vyloučené měsíce, souběh se zaměstnáním, slevu a přehled po
  překročení pásma. Oddíl F je u dvou z nich samostatným případem roku 2026. Vstupem zálohy je základ předchozího roku.
  U vedlejší činnosti má řádek 22 devět měsíců, pro zálohu se použije všech dvanáct z řádku 21. Záloha činí 1 574 Kč. U
  přechodu mezi činnostmi je záloha na hlavní činnost 8 030 Kč.
- [Zadání ČSSZ pro programátory, str. 2 až 9](https://www.cssz.gov.cz/documents/20143/3201321/OSVC25+Zad%C3%A1n%C3%AD+pro+program%C3%A1tory.pdf/6a916774-8f0a-31a0-c914-26d0e545c1ea#page=2) odpovídá modelu v rozdělení podle měsíců řádku 22, použití 55 % na řádku
  25, omezení řádku 31 zbytkem do maxima s dolní mezí nula a ve slevě z poměrného základu podle řádku 21. U vedlejší
  činnosti na str. 5 vztahuje popis řádku 27 rozhodnou částku k řádku 25. Formulář i model posuzují daňový základ, jak
  ukazuje vznik účasti při 111 736 Kč. Maximum 2 234 726 Kč na str. 8 u řádku 28 je překlep. Pro řádek 31 platí 2 234
  736 Kč. U běžné hlavní činnosti platila minimální záloha 5 720 Kč jen do června 2026.
- [Šest řešení portálu POHODA](../validation/priklady/pohoda-osvc-2025.json) porovnává oba vyměřovací základy, obě pojistná a součet. Při narození dítěte 13. července
  a základu 200 000 Kč vychází důchodové pojistné 44 609 Kč a zdravotní 21 999 Kč. V těchto případech nemá vliv, že
  článek popisuje zaokrouhlení až po sečtení obou základů, zatímco model zaokrouhluje každou část zvlášť.
- Dne 12. 12. 2026 přibylo dvacet běhů plného přiznání s přílohami č. 1 až 4 a dva běhy zjednodušeného přiznání
  zaměstnance DPFZC2. Pokrývají výdaje procentem z příjmů u jedné i tří činností včetně stropu, úpravy podle § 23 odst.
  8, ztrátu běžného roku i ztrátu z minulých let, nájem, druhy příjmů § 10 se ztrátou jednoho z nich, slevy na manžela,
  invaliditu a ZTP/P, děti po měsících s bonusem, odpočty, prostý zápočet, samostatný základ a zálohy podle § 38a.
  Formulář dopočítává výdaje procentem, slevy a zvýhodnění z měsíců, koeficient zápočtu i všechny součtové řádky.
  Zadávají se příjmy, sazby, měsíce, řádky 107 a 108 spolupráce a řádek 406 přílohy č. 4. Budoucí zálohy uvádí stránka
  Zálohy textem. S výchozími korekcemi souhlasí všech dvacet běhů plného přiznání s přílohami na všech porovnávaných
  řádcích. Sedm z nich dokládá zaokrouhlení výdajů podle § 7 a § 9, přesnost koeficientu nebo zálohy po zápočtu. U darů
  v dřívějších záznamech zůstávají odchylky. [Přílohy a zálohy](../validation/formulare/dpfdp7-prilohy.json), [zjednodušené přiznání](../validation/formulare/dpfzc2.json), [otázka 9](otazky.md#9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2),
  [hranice u zápočtu](hranice-modelu.md)

### Řešené a úřední příklady

Zdroje jsme znovu otevřeli 11. 12. 2026 a zapsali do [`validation/priklady/`](../validation/priklady/).

- **Tabulka ČSSZ.** Pro 1 až 12 měsíců vedlejší činnosti uvádí ČSSZ přesné rozhodné částky. U každé porovnáváme základ o
  korunu nižší, přesně na hranici a o korunu vyšší. Za celý rok je hranicí 111 736 Kč, za jediný měsíc 9 304 Kč.
- **Veterinární univerzita Brno.** OSVČ s příjmy 860 000 Kč a skutečnými výdaji 250 000 Kč má po základní slevě daň 60
  660 Kč, zdravotní pojistné 41 175 Kč a důchodové pojistné 97 966 Kč. Při zaplacených zdravotních zálohách 31 524 Kč
  činí doplatek 9 651 Kč. Novou zálohu na důchodové pojistné cvičení počítá jako dvanáctinu ročního pojistného, 8 164
  Kč. Model ji počítá z měsíčního vyměřovacího základu a vychází 8 165 Kč.
- **ACCA, zkouška TX-CZE z prosince 2025.** Při roční mzdě 1 200 000 Kč, manželovi bez příjmů a prvním dítěti s průkazem
  ZTP/P, které v listopadu dovršilo čtyři roky, dosáhnou slevy a zvýhodnění dohromady 61 248 Kč.
- **Zkoušky daňových poradců 2025.** Komora daňových poradců zveřejnila zadání a klíč jarního a podzimního příkladu k
  dani z příjmů fyzických osob. Z jarního porovnáváme slevu na manželku za pět měsíců 10 350 Kč, zvýhodnění na děti 15
  204 a 13 020 Kč, zařazení dvou dohod v úhrnu 14 000 Kč do přiznání a pojistné z odměny 15 000 Kč. Z podzimního tři
  základy daně osoby spravující pozůstalost, daň 325 915,84 Kč ze základu 2 000 000 Kč před vynětím a zápočet daně z
  podílu na zisku. U odměny se shoduje zdravotní základ 20 800 Kč, pojistné zaměstnance 1 458 Kč včetně doplatku a
  pojistné zaměstnavatele 1 350 Kč. Jarní splátka za podíl ověřuje osvobození 40 mil. Kč, zdanitelný příjem 18 mil. Kč a
  výdaje 15 mil. Kč. Podzimní kombinace podílu, akcií a kryptoměny ověřuje 60% podíl ke zdanění i omezení ztráty z
  akcií. Vynětí s výhradou progrese, osvobození důchodů a lhůty přiznání po úmrtí zůstávají mimo model.
- **Koordinační výbor GFŘ a KDP.** Lednový příjem z kryptoaktiv 50 000 Kč podléhá zdanění. Dubnových 80 000 Kč splní
  hodnotový test, i když oba příjmy dohromady přesáhly 100 000 Kč. V prvním příkladu činí dubnový příjem 30 000 Kč.
- **Úřady k roku 2027.** ČSSZ zveřejnila 9. 12. 2026 maximální vyměřovací základ 2 479 824 Kč, rozhodnou částku vedlejší
  činnosti 123 991 Kč, roční minima 216 996, 68 196 a 154 992 Kč, minimální zálohy 5 281, 1 660 a 3 772 Kč a rozhodný
  příjem z dohody o provedení práce 12 500 Kč. ZP MV uvádí minimální měsíční základ 25 831,50 Kč, zálohu 3 488 Kč a
  pojistné osoby bez zdanitelných příjmů 3 362 Kč. U zaměstnance porovnáváme se ZP MV také součet zdravotního pojistného
  obou stran před zvýšením minimální mzdy (3 024 Kč) a po něm (3 362 Kč). U vedlejší činnosti a u dohody porovnáváme
  částku o korunu pod hranicí a přesně na ní.
- **Finanční správa.** Měsíční paušální zálohy všech tří pásem za roky 2023 až 2027 včetně rozpadu na daň a obě pojistná
  a první pásmo roku 2027 s přirážkou 1 400 Kč. Pro DPH jsou zveřejněny konkrétní dny překročení obratu a vzniku
  plátcovství včetně dobrovolné volby dřívějšího dne.
- **Úřední příklady Finanční správy.** Pět kombinací starého a nového úvěru z informace GFŘ k odpočtu úroků, odpovědi k
  paušální dani (přípustná pásma podle skladby příjmů, oznámení nižšího a vyššího pásma po skončení roku, limit 50 000
  Kč pro příjmy podle § 8 až 10, dohoda se srážkovou daní) a šest odpovědí z databáze dotazů veřejnosti: mzda bez
  prohlášení zdaněná srážkou, sleva na manžela 5 × 2 070 Kč, důchodce s nájmem 30 000 Kč bez povinnosti podat přiznání,
  dohoda u druhého plátce, dohoda studentky pod rozhodnou částkou a osvobozený prodej zděděného pozemku. Databázi jsme
  prošli celou (187 odpovědí k dani z příjmů fyzických osob), odpovědi bez číselného závěru a ty, které model nepočítá,
  jsou v záznamu jako části mimo model.
- **Měsíční mzdy.** Finanční správa uvádí zálohu ze mezd 45 810 a 165 615 Kč pro rok 2026 a ze mzdy 180 000 Kč pro rok
  2025 a v odpovědi č. 504 souběh pracovního poměru s dohodou u jednoho plátce. Zpráva zkoušejícího ACCA z června 2026
  dává měsíční slevy 5 697 Kč. Cvičení Veterinární univerzity Brno má čtrnáct mezd a dohod pro rok 2026 s čistou mzdou a
  čtyři roční zúčtování za rok 2025. Tři mzdy se liší o korunu, protože cvičení zaokrouhluje obě pojistná najednou, a u
  mzdy 160 000 Kč zaokrouhlí zálohu 25 047,92 Kč dolů. Cvičení jsme četli v prohlížeči 12. 12. 2026.
- **Termíny úřadů.** Příkaz `terminy` porovnáváme s daňovým kalendářem Finanční správy pro roky 2025 a 2026 (přiznání a
  úhrada daně za rok 2025, zálohy na daň od června 2026 a všech 24 paušálních záloh), s tiskovými zprávami k lhůtám
  přiznání a k oznámení o paušálním režimu pro roky 2024 až 2027, s lhůtami přehledu ČSSZ za rok 2025 a s termíny VZP,
  ČPZP a ZP MV pro přehled a zálohy. Texty událostí kalendáře jsou z jeho exportu uloženého ve Wayback Machine, živý
  přehled 11. 12. 2026 uváděl ve stejných dnech jen druh daně. Rok 2027 kalendář neobsahoval.
  U [první paušální zálohy za leden 2024](../validation/priklady/fs-lhuty-tiskove-zpravy.json) uvádí
  tisková zpráva 20. ledna. Tento den připadl na sobotu. Model posouvá splatnost na pondělí 22. ledna.

Samostatně lze spustit srovnání s 804 mzdovými scénáři OECD.

### Hromadné srovnání mezd s OECD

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
Model z dvanácti mezd po 48 728 Kč počítá 67 836 Kč a 197 652 Kč.

**Domácnosti.** Každý výdělek je samostatná varianta a zvýhodnění na děti uplatňuje hlavní výdělek, stejně jako u OECD.
Meze se u páru sčítají. Pár se dvěma dětmi a mzdami 100 % a 67 % průměrné mzdy má podle OECD daň 47 274,28 Kč, model 47
256 Kč. Všech osm domácností leží v mezích.

Tabulky parametrů OECD se jako zdroj hodnot nehodí: hranici vyšší sazby pro rok 2025 uvádějí jako 48násobek průměrné
mzdy místo 36násobku. [Porovnávací skript](../tools/compare_oecd.py)

### Další zdroje pro vytvoření případů

ČSSZ zveřejňuje pro OSVČ 2025 jednu vzorovou datovou větu XML, schéma XSD, popis polí a výpočetní kontroly. Nové
kombinace měsíců hlavní a vedlejší činnosti, souběhu se zaměstnáním a slevy pracujícího důchodce lze zaznamenat přímo z
přehledu. VZP nabízí formulář pro zdravotní přehled a EPO popisuje strukturu DPFDP7. Pro další záznam v repozitáři se
použije syntetický vstup, skutečně zobrazené řádky a verze formuláře. [ČSSZ pro vývojáře](https://www.cssz.gov.cz/definice-e-podani-osvc) · [Přehled ČSSZ 2025](https://eportal.cssz.gov.cz/tiskopis-osvc-2025) ·
[Formuláře VZP](https://www.vzp.cz/platci/formulare/prehled-o-vysi-danoveho-zakladu-osvc) · [Struktura EPO DPFDP7](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/epo2_info/popis_struktury_detail.faces?zkratka=DPFDP7)

## Porovnání s Lexifinou

Příkaz `python3 -B tools/compare_lexifina.py ../lean-tax-models` porovná syntetické případy roku 2026 s českým modelem
Lexifiny. U mzdy, OSVČ, paušálních pásem a prodejů akcií kontroluje odpovídající částky v obou programech.
[Získání porovnávané revize, výsledky a příčiny rozdílů](lexifina.md)

## Otevřené kalkulačky OSVČ a mezd

Z kořene projektu spusťte `PYTHONDONTWRITEBYTECODE=1 uv run tools/compare_calculators.py`. Při prvním běhu
`uv` stáhne Python 3.12 a potřebné balíčky, pokud v systému chybějí. [Skript](../tools/compare_calculators.py)
sestaví `berne-model` a pro syntetické vstupy získá výsledky obou knihoven v připnutých revizích.
Se stejnými výsledky porovná nejprve výpočet s [formulářovými korekcemi](../model/CzFixes/README.md)
(`formulare`) a poté čistý model (`zadne`). S korekcemi vyžaduje úplnou shodu. Bez korekcí kontroluje
přesnou dvojici hodnot u každé známé odchylky. Nová, změněná i zmizelá odchylka způsobí nenulový návratový kód.

Při ověření 15. 12. 2026 se s korekcemi shodovalo **všech 1 494 hodnot ve 292 případech**.

| Program a období | Případů | Hodnot | Odchylek s korekcemi | Odchylek bez korekcí |
| --- | ---: | ---: | ---: | ---: |
| [osvc-kalkulacka](https://github.com/fertek/osvc-kalkulacka/tree/77b69f94a65b34ac4be6cd3647afde5dce7a4953), 2025 | 81 | 447 | 0 | 10 |
| osvc-kalkulacka, 2026 | 82 | 450 | 0 | 10 |
| [OpenFisca Czechia](https://github.com/vlki/openfisca-czechia/tree/9ed947e8c008ecc9abdbdc0dfb43564a75746a02), říjen 2026 | 129 | 597 | 0 | 0 |

**OSVČ.** Přímé zadání zisku ověřuje obě roční pojistná a účast při hlavní a vedlejší činnosti po celý rok.
Vedle mřížky po 100 000 Kč prochází skript po koruně okolí rozhodné částky i míst, kde nejprve roste základ
nad minimum a potom samotná platba. Shodují se i minima záloh ve všech dvanácti měsících, včetně poklesu
důchodové zálohy z 5 720 Kč v červnu na 5 005 Kč v červenci 2026. U živnosti se 60% výdaji test navíc
sleduje základ § 7, daň před slevami a po nich a bonus na jedno dítě. Vstupy zahrnují hranice příjmu pro
bonus, stropu výdajů, vyšší sazby i první stovky, u které se vyšší sazba projeví.

V každém roce se [korekce `formular.vydaje-7`](../model/CzFixes/Formulare/Zdp/Dpfo.lean) uplatnila v šesti případech. Stejně jako [osvc-kalkulacka](https://github.com/fertek/osvc-kalkulacka/blob/77b69f94a65b34ac4be6cd3647afde5dce7a4953/osvc_kalkulacka/core.py) zaokrouhlí
procentní výdaje na celé koruny ještě před výpočtem základu § 7. Čistý model zachovává haléře. Z jeho 20 odchylek za oba
roky připadá 12 na základ § 7, čtyři na daň, dvě na účast a dvě na pojistné.

| Roční tržba | Základ § 7 bez korekcí | Základ § 7 s korekcí | Dopad korekce |
| --- | ---: | ---: | --- |
| 1 999 999 Kč v obou letech | 799 999,60 Kč | 800 000 Kč | Daň po slevě 89 145 → 89 160 Kč |
| 279 339 Kč při vedlejší činnosti v roce 2025 | 111 735,60 Kč | 111 736 Kč | Důchodové pojistné 0 → 17 948 Kč |
| 293 802 Kč při vedlejší činnosti v roce 2026 | 117 520,80 Kč | 117 521 Kč | Důchodové pojistné 0 → 18 877 Kč |

Při tržbě 293 801 Kč vychází v obou programech nulové důchodové pojistné. [Lexifina](lexifina.md#kde-se-výsledky-rozcházejí) už tady vrací 18 877 Kč.
[EPO za rok 2026](#přiznání-fyzických-osob-za-rok-2026) potvrdilo oba dílčí základy. Na přehled ČSSZ se čeká.

**Mzdy a dohody.** Každá domácnost má jediný říjnový příjem, bez prohlášení, s prohlášením nebo s prohlášením
a jedním dítětem. OpenFisca vykazuje bonus také jako zápornou zálohu, proto zvlášť porovnáváme nezápornou
zálohu, bonus a srážku. U pracovního poměru bez doplatku do zdravotního minima ověřujeme také obě pojistná
zaměstnance. Při podepsaném prohlášení bez dítěte dává mzda 50 000 Kč zálohu 4 930 Kč a mzda 200 000 Kč
zálohu 31 678 Kč. U DPP ověřujeme i účast kolem 12 000 Kč. U DPČ kolem 4 500 Kč v tomto srovnání ověřujeme jen daňové
řádky prostřednictvím `mzdyPoMesicich`. Další trojice vstupů pokrývají nástup a konec bonusu i vyšší sazbu.

**Výběr zdrojů.** [Záznamy kalkulačky Ministerstva financí pro paušální daň 2025](https://github.com/lexifina/tax-calculator-search) ukazují při zisku 2 000 000 Kč daň 269
160 Kč bez vyšší sazby a u minima součet dvanácti záloh místo ročního pojistného. Pro roční pojistné za rok 2026 jsme
podle rešerše z 11. 12. 2026 vyřadili i daňové tabulky ACCA a kalkulačky se starým minimem před novelou č. 90/2026 Sb.
To se netýká jednotlivých zkouškových příkladů slev. Zkoumané verze knihoven Legalios a Procezor končily rokem 2022. U
EUROMOD sledujeme
[stabilní vydání s aktualizovaným českým minimem](https://euromod-web.jrc.ec.europa.eu/download-euromod).
