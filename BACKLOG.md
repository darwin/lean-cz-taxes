# Backlog

V oddílu **Připraveno** jsou úkoly seřazené od nejvyšší priority. U každé položky v oddílu **Sledovat** je uvedeno, na co čeká.

## Připraveno

1. [Jednotný záznam vnějších případů a přehled pokrytí](backlog/backlog_zaznamy_vnejsich_pripadu.md)
1. [Příklady ze zkoušek daňových poradců za rok 2025](backlog/backlog_zkousky_kdp_2025.md)
1. [Parametry roku 2027 proti přehledům úřadů](backlog/backlog_parametry_2027_urady.md)
1. [Měsíční mzdy, zálohy a pojistné proti zveřejněným příkladům](backlog/backlog_mesicni_mzdy_priklady.md)
1. [Přílohy a slevy elektronického přiznání za rok 2025](backlog/backlog_epo_prilohy_2025.md)
1. [Přehled ČSSZ za rok 2025: změna činnosti, souběh, sleva a zálohy](backlog/backlog_cssz_prehled_kombinace.md)
1. [Přehled OSVČ pro zdravotní pojišťovnu za rok 2025](backlog/backlog_zdravotni_prehled_formular.md)
1. [Úřední příklady k úrokům, pásmům, slevám a povinnosti podat přiznání](backlog/backlog_uredni_priklady_fs.md)
1. [Srovnání s OECD: pojistné zaměstnance, zaměstnavatele a dva výdělky](backlog/backlog_oecd_pojistne_a_pary.md)
1. [Které částky ze zákona hlídají vnější data](backlog/backlog_mutace_konstant.md)
1. [Srovnání s otevřenými kalkulačkami OSVČ a mezd](backlog/backlog_nezavisle_kalkulacky.md)
1. [Daň společnosti a srážka z podílu proti formuláři a příkladům](backlog/backlog_dppo_formular.md)
1. [Lhůty a splatnosti proti termínům úřadů](backlog/backlog_lhuty_podle_uradu.md)

## Sledovat

- [Řádky elektronických formulářů přímo za rok 2026](backlog/backlog_formulare_2026.md) — každý formulář ověřit, jakmile ho EPO nebo ČSSZ zpřístupní pro rok 2026.
- [Srovnání s OECD za rok příjmů 2026](backlog/backlog_oecd_rok_2026.md) — čeká na vydání *Taxing Wages 2027*.
- [Termíny roku 2027 podle daňového kalendáře Finanční správy](backlog/backlog_kalendar_fs_2027.md) — čeká, až Finanční správa kalendář na rok 2027 naplní.
- [Hrubé srovnání s modelem EUROMOD](backlog/backlog_euromod_cz_2026.md) — čeká na stabilní vydání se systémem `CZ_2026` a minimem po novele č. 90/2026 Sb.

## Správa položek

Každá položka má stálé ID `backlog_<slug>`. Soubor `backlog/<id>.md` popisuje výchozí stav, rozsah, způsob ověření a zdroje.

Po dokončení odstraň odkaz i soubor v jednom commitu. Každé ID přiděl jen jednou. Historii položky dohledáš příkazem `git log -S '<id>' -- BACKLOG.md`.
