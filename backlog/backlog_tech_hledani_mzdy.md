# Rychlejší hledání nejvýhodnější mzdy

[Backlog](../BACKLOG.md) · Technická vylepšení · `backlog_tech_hledani_mzdy`

[Hledání mzdy](../doc/plany.md#hledání-mzdy) v příkazu `sro` zkouší všechny mzdy od minimální po nejvyšší z rozpočtu.
Funkce `bestWage` v [modelu DPPO](../model/CzLaw/Zdp/Dppo/Model.lean) pro každou z nich znovu počítá mzdu měsíc
po měsíci, daň firmy i roční daň společníka. Doba roste se ziskem a u milionových zisků jde o desítky sekund.
Čeká na ni i [srovnání OSVČ a s. r. o.](../doc/plany.md#osvč-nebo-sro) a zdržuje [testy příkazů](../tests/test_cli.py).

- Shodné měsíce počítat jednou. Liší se jen ty, ve kterých mzda dosáhne ročního stropu sociálního pojištění.
  Hodnoty nezávislé na mzdě připravit před průchodem.
- Vynechat úseky, jejichž horní odhad čisté částky nepřekoná dosud nejlepší výsledek. Odhad doložit větou v Leanu.
  Půlení intervalu nestačí, protože zaokrouhlování základů a pojistného vytváří místní maxima.
- Zachovat výsledek úplného průchodu, tedy první mzdu s nejvyšší čistou částkou. Porovnat je pro všechna podporovaná
  období, i s dětmi, ztrátou, omezenou výplatou podílu, kratším rokem a bez jiného zdravotního pojištění.
- Potom posoudit, zda je ještě potřeba krok nad 1 Kč, limit 500 000 mezd a řidší síť při hledání hranic mezi formami.
  Podle výsledku upravit návod i [hranice modelu](../doc/hranice-modelu.md).
- Změřit dobu před úpravou a po ní na stejném počítači a zapsat ji do těla commitu.
