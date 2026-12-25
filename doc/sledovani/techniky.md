# Techniky z příbuzných projektů

[Sledování projektů](README.md) · [Příbuzné projekty](../pribuzne-projekty.md) · [Backlog](../../BACKLOG.md)

| Číslo | Technika | Odkud | Stav | Poznámka |
| --- | --- | --- | --- | --- |
| T01 | Certifikát konkrétního výpočtu, který ověří jádro | [us-ca-tax-trinkle](https://github.com/Trinkle23897/lean-us-ca-tax) | [převzato](https://github.com/darwin/lean-cz-taxes/commit/11098541c2647a3b419cf3f46baee0dcadf697a4) | [`berne dukaz`](../vystup.md#důkaz-výpočtu) pro roční varianty. Propojené plány a řady let zbývají. |
| T02 | Slepé druhé čtení pravidla modelem jiného dodavatele | [egypt-essamgouda97](https://github.com/essamgouda97/lean-egyptian-law), [croatia-nn-ingest-nibzard](https://github.com/nibzard/nn-ingest) | navrženo | Hledá chybně přečtený zákon, začít deseti nehlídanými pravidly. |
| T03 | Evidence ustanovení, která nikdo neposoudil | [el-salvador-tax-jnmarti](https://github.com/jnmarti/lean-tax-sv), [lexifina-tax-models](https://github.com/lexifina/lean-tax-models), [indonesia](https://github.com/thoriqakbar0/hukum-id-lean) | [převzato](https://github.com/darwin/lean-cz-taxes/commit/dc030d23f16737fa342e5e6eac83602c75c04201) | Necitované paragrafy a změny od roku 2026 hlídá `tools/check_provisions.py`. |
| T04 | Které věty by návrh zákona porušil | [india-leangst](https://github.com/allthingssecurity/leangst) | navrženo | Rozšíření `tools/Proposal.lean` o věty. |
| T05 | Úplný seznam poklesů čistého příjmu | [ireland-seanc818](https://github.com/SeanC818/lean-irish-law), [uk-tax-household](https://github.com/devitltduk/uk-tax-lean), [cameroon-payroll](https://github.com/slj1618/lean_law) | [převzato](https://github.com/darwin/lean-cz-taxes/commit/984c639ee69bd11d4ea2e602f16dbe633596fc63) | [Všechny poklesy pro jedno dítě](../vysledky.md#věty-o-změně-příjmu) a mez pro jakékoli děti. Zbývá OSVČ. |
| T06 | Porovnání dvou variant pro každou korunu z několika bodů | [germany-sy-d-arithmetic](https://github.com/Sy-D/lean-german-law) | navrženo | Důkaz místo hledání na mřížce v `tools/scan.py`. |
| T07 | Přesná podmínka, kdy se výklady liší | [croatia-nn-ingest-nibzard](https://github.com/nibzard/nn-ingest) | navrženo | Začít otázkami 21 a 23. |
| T08 | Mutace podmínek a zaokrouhlení | [philippines-nirc-certificate-aaronher](https://github.com/aaronher1030-glitch/Lean-Formalization-Tax-code-of-the-Philippines), [canada-evengrey-tax](https://github.com/evengrey/canadian-tax-lean) | navrženo | Volitelný režim `tools/mutate_constants.py`. |
| T09 | Horní mez přírůstku celkových odvodů | [netherlands-nl-tax-evgastap](https://github.com/Evgastap/nl-tax-lean), [india-dhaal](https://github.com/sayyadirfanali/dhaal) | navrženo | Vyšší zisk z hlavní činnosti se vyplatí. |
| T10 | Řádky formuláře jako samostatný výpočet | [canada-evengrey-tax](https://github.com/evengrey/canadian-tax-lean) | navrženo | Začít přehledem pro zdravotní pojišťovnu. |
| T11 | Posunutá lhůta je nejbližší pracovní den | [japan-conao3-lean-ritsuryo](https://github.com/conao3/lean-ritsuryo) | navrženo | Zesílí `last_day_is_working`. |
| T12 | Příklad, který splní předpoklady věty | [ustax-2024](https://github.com/arniber21/ustax) | navrženo | Jen u vět s mnoha předpoklady. |
| T13 | Koho novela zasáhne | [lawdiff-hhr2449](https://github.com/hhr2449/LawDiff) | navrženo | Zesílí `amendment_saving_2026`. |
| T14 | Vyhlášená hodnota odvozená z pravidla o valorizaci | [argentina-tax](https://github.com/augusto-rehfeldt/ar-law-proofs) | navrženo | Koeficient podle § 11f zákona č. 338/1992 Sb., zaokrouhlení minimální mzdy už odhad dodržuje. |
| T15 | Každá definice má citaci nebo důvod | [netherlands-nl-tax-evgastap](https://github.com/Evgastap/nl-tax-lean) | navrženo | Hlídat definice, které v komentáři odkazují na paragraf. |
| T16 | Celý náklad firmy na mzdy se rovná součtu plateb | [france-cotisations](https://github.com/s5gw2wc849-lang/cotisations-sociales-et-patronales) | navrženo | Dnes věty po institucích a test. |
| T17 | Dvojice příkladů, které se liší jedinou podmínkou | [germany-normvm](https://github.com/KhalilouKarl/normvm) | navrženo | Začít obdobím podle § 99a zákona o DPH. |
| T18 | Nezávislá kontrola sestavených důkazů v CI | [ustax-2024](https://github.com/arniber21/ustax) | navrženo | `lake check` v samostatné úloze. |
| T19 | Podmínka na parametry místo výčtu let | [uk-tax-household](https://github.com/devitltduk/uk-tax-lean) | navrženo | Změnila by rozhodnutí 0003. |
| T20 | Slepá druhá specifikace s důkazem shody | [romania-coerent-coerent-ro](https://github.com/coerent-ro/coerent-lean) | navrženo | Dražší obdoba T02. |
| T21 | Otisky citovaných odstavců | [romania-coerent-coerent-ro](https://github.com/coerent-ro/coerent-lean), [us-tax-craneq](https://github.com/craneq-io/engine) | nepřebíráme | Doslovné citace a uložená znění ukážou i to, co se změnilo. |
| T22 | Náhodné testy proti vlastnímu přepisu | [france-impots](https://github.com/benfavre/impots-lean) | nepřebíráme | Stejný autor udělá v obou verzích stejnou chybu. |
| T23 | Trojhodnotový výsledek v celém modelu | [us-tax-craneq](https://github.com/craneq-io/engine) | nepřebíráme | Neznámý údaj už umí scénáře a odhady roku. |
| T24 | Dvojí zápis každé konstanty s důkazem rovnosti | [japan-tax](https://github.com/Unjuno/japan-tax-law-lean) | nepřebíráme | Hodnotu ověřuje citace. |
| T25 | Kontrola cizího výpočtu certifikátem | [philippines-nirc-certificate-aaronher](https://github.com/aaronher1030-glitch/Lean-Formalization-Tax-code-of-the-Philippines) | nepřebíráme | Pro cizí programy stačí vnější případy. |
| T26 | Přehrávání novel a text zákona v jádře | [india-leangst](https://github.com/allthingssecurity/leangst), [india-leanita](https://github.com/allthingssecurity/leanita) | nepřebíráme | Úplná znění bereme z e-Sbírky, citace hlídá `check_quotes.py`. |
| T27 | Hledání odkazů na zrušená ustanovení | [korea-formalizelaw-kr](https://github.com/hermesheekon-ctrl/FormalizeLaw-KR), [spain-leyprobada](https://github.com/mejiasd3v/spanish-law-lean) | nepřebíráme | Málo potvrzených nálezů, odkazy bez cíle už hlídáme. |
| T28 | Obecná knihovna progresivních škál | [india-dhaal](https://github.com/sayyadirfanali/dhaal), [argentina-tax](https://github.com/augusto-rehfeldt/ar-law-proofs) | nepřebíráme | Se dvěma sazbami by nic nového nedokázala. |
| T29 | Kontrola, že audit důkazů vidí každý modul | [netherlands-nl-tax-evgastap](https://github.com/Evgastap/nl-tax-lean) | [převzato](https://github.com/darwin/lean-cz-taxes/commit/bded82aaf1d08719f6771b836d63851e305889ab) | Dosah kontroly axiomů hlídá `tests/test_proofs.py`. |
| T30 | Soudní rozhodnutí s částkami jako vnější případ | [netherlands-nl-tax-evgastap](https://github.com/Evgastap/nl-tax-lean) | navrženo | Začít rozsudky, na které už odkazuje dokumentace. |
| T31 | Odmítnou věty pokaženou definici? | [japan-conao3-lean-ritsuryo](https://github.com/conao3/lean-ritsuryo), [us-tax-351](https://github.com/nlaanait/us-tax-lean) | [převzato](https://github.com/darwin/lean-cz-taxes/commit/b66bc6326fd306a1c550bd8697f5610a5a2c5277) | Doplňuje T08, který měří vnější případy. [Věty](../overeni.md#které-chyby-odmítnou-věty) jsou zatím hotové u odpisů. |
| T32 | Přehrání případů s přeházeným pořadím vstupu | [us-tax-351](https://github.com/nlaanait/us-tax-lean) | navrženo | Seznam míst, kde na pořadí záleží, a důvod u každého. |
| T33 | Které odmítnutí vstupu vyvolá aspoň jeden test | [us-tax-351](https://github.com/nlaanait/us-tax-lean) | navrženo | Začít `model/CzTax/Company.lean`. |
| T34 | Automatické hledání nejvýhodnějšího sledu kroků | [us-tax-351](https://github.com/nlaanait/us-tax-lean) | nepřebíráme | Výsledek stojí na úplnosti pravidel, varianty u nás volí uživatel. |
