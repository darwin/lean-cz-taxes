# Úplné hranice mezi živností a firmou

[Backlog](../BACKLOG.md) · Technická vylepšení · `backlog_tech_hranice_forem`

[Srovnání OSVČ a s. r. o.](../doc/plany.md#osvč-nebo-sro) s volbou `--hranice-do` hledá příjmy, od kterých vychází lépe
druhá forma. Funkce `boundaries` v [`tools/legal_form.py`](../tools/legal_form.py) prochází příjmy po 50 000 Kč
a v každém úseku najde nejvýš jednu změnu. Výstup proto označuje jako přibližný.

Věta [`legal_form_2026`](../model/CzLaw/Zdp/Dppo/LegalForm.lean) pro zisk bez mzdy pokryla každou korunu z několika bodů.
Stačí jí, že odvody obou forem se ziskem neklesají. Stejně může postupovat i nástroj.

- Předpokladem je [rychlejší hledání mzdy](backlog_tech_hledani_mzdy.md). Bez něj trvá jeden bod příliš dlouho.
- Porovnávat odvody, ne čisté částky. Čistá částka se zvýšením zisku může i klesnout
  (věta [`more_profit_pays`](../doc/vysledky.md#věty-o-změně-příjmu)).
- Dokázat, že odvody firmy se ziskem neklesají ani při nejlepší mzdě, nebo najít protipříklad.
- Vypsat všechny změny v zadaném rozsahu a příznak `priblizne` ponechat jen u cest, kde důkaz neplatí.
