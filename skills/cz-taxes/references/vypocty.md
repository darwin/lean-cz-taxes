# Volba nástroje

Cesty v tabulce platí vůči projektu. Použij skutečnou cestu k soukromému dokumentu.
Vždy zkontroluj návratový kód. Při chybě nevycházej ze staršího výstupu.

| Otázka | Vhodný příkaz nebo zdroj |
| --- | --- |
| Co se nakonec použilo a odkud? | `./cz-tax show CESTA.md --json` |
| Kolik zaplatím a proč? | `./cz-tax run CESTA.md --json` s ročním dokladem a `platby` |
| Co se změnilo oproti základu? | `./cz-tax diff CESTA.md --json` a rozhodující řádky obou variant |
| Jaké varianty a nejbližší hranice mám popsat? | `./cz-tax report CESTA.md`, výstup na terminál |
| Kde je nejbližší skok? | `python3 -B tools/reserves.py CESTA.md --json` |
| Co udělá změna tržeb o 1 000 Kč? | `python3 -B tools/sensitivity.py CESTA.md --varianta 1 --pole osvc.zivnost --krok 1000` |
| Kolik potřebuji na cílový tok? | `tools/goal_seek.py` s polem, cílem, horní mezí a krokem podle `doc/vstup.md` |
| Kdy mám zaplatit? | `python3 -B tools/payment_calendar.py CESTA.md --varianta 1 --json` po ověření lhůt |
| Jak se použila dřívější ztráta? | `./cz-tax years CESTA.md --json`, zejména `prenosy`, `vstup` a `poznamky` |
| Potřebuji přenést zadání do jiného programu. | `./cz-tax compile CESTA.md` vrací vstupní JSON, včetně odkazů na základy. |

Pořadí variant u doprovodných nástrojů začíná jedničkou. Některé podporují jen jednu osobu ve variantě
nebo pouze období bez odhadu. Pro `sro`, `dph` a nástroje s jiným schématem čti příslušnou část
`doc/vstup.md`, běžný roční scénář pro ně není platným vstupem.

Pokud jsou sdílené podklady v nadřazeném adresáři, použij u `cz-tax` volbu `--root` s nejmenším
společným adresářem scénářů. Doplňkové nástroje čtou Markdown s výchozím kořenem.
Pokud je zapotřebí soubor JSON, ulož ho mimo repozitář do uživatelova soukromého adresáře.
Před zveřejněním nebo předáním výstupu vždy respektuj rozsah souhlasu uživatele.

U odvozených variant porovnávej částky k přímému základu. Pokud se mění počet osob,
pozor na záměnu částek jedné osoby za celou domácnost. `show` popisuje původ zadání před korekcemi.
U korekce má roční doklad hodnoty `presne` a `podleFormulare`, důvod, období ověření a cestu k záznamu.
Pro otázku k rozdílu obou režimů lze použít stejný roční vstup s `korekce = "zadne"` v samostatném
výpočtu. U položek s `overeno = false` výslovně uveď omezení.
